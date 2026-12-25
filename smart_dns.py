"""Smart mode: a small local DNS forwarder with a different upstream DNS per site."""
import base64, ipaddress, json, os, re, socket, socketserver, subprocess, sys, threading

try:
    import winreg
except ImportError:          # non-Windows
    winreg = None

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                             QPushButton, QScrollArea, QVBoxLayout, QWidget)

POPULAR = ["Iranian/Shecan", "Iranian/Electro", "Iranian/403", "Iranian/Radar",
           "Foreign/Cloudflare", "Foreign/Google"]

TASK = "IranDNSSwitcherSmartRestore"


# ------------------------------------------------------------------ DNS proxy
def question(data):
    """(domain, record type, end of question) of a DNS query."""
    pos, labels = 12, []
    while data[pos]:
        labels.append(data[pos + 1:pos + 1 + data[pos]].decode("ascii", "replace"))
        pos += data[pos] + 1
    return ".".join(labels).lower(), int.from_bytes(data[pos + 1:pos + 3], "big"), pos + 5


def reply(query, end, rcode=0):
    return query[:2] + bytes([0x81, 0x80 | rcode]) + b"\x00\x01" + bytes(6) + query[12:end]


def match_rule(domain, rules):
    parts = domain.split(".")
    for i in range(len(parts)):
        servers = rules.get(".".join(parts[i:]))
        if servers:
            return servers
    return None


def recv_exact(sock, size):
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise OSError("connection closed")
        data += chunk
    return data


def ask(query, server, tcp, port=53, timeout=2.0):
    family = socket.AF_INET6 if ":" in server else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM if tcp else socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        s.connect((server, port))
        if tcp:
            s.sendall(len(query).to_bytes(2, "big") + query)
            return recv_exact(s, int.from_bytes(recv_exact(s, 2), "big"))
        s.send(query)
        while True:
            data = s.recv(65535)
            if data[:2] == query[:2]:
                return data


class Proxy:
    def __init__(self, default, rules, port=53, upstream_port=53):
        self.default, self.rules = default, rules       # may be replaced while running
        self.port, self.upstream_port, self.servers = port, upstream_port, []

    def answer(self, query, tcp):
        domain, rtype, end = question(query)
        servers = match_rule(domain, self.rules)
        # AAAA / HTTPS records would let the browser go around the rule's DNS
        if servers and rtype in (28, 65):
            return reply(query, end)
        for server in servers or self.default:
            try:
                return ask(query, server, tcp, self.upstream_port)
            except OSError:
                pass
        return reply(query, end, rcode=2)

    def start(self):
        proxy = self

        class Udp(socketserver.BaseRequestHandler):
            def handle(self):
                data, sock = self.request
                try:
                    sock.sendto(proxy.answer(data, False), self.client_address)
                except (OSError, IndexError):
                    pass

        class Tcp(socketserver.BaseRequestHandler):
            def handle(self):
                try:
                    self.request.settimeout(5)
                    data = recv_exact(self.request, int.from_bytes(recv_exact(self.request, 2), "big"))
                    out = proxy.answer(data, True)
                    self.request.sendall(len(out).to_bytes(2, "big") + out)
                except (OSError, IndexError):
                    pass

        try:
            for host, family in (("127.0.0.1", socket.AF_INET), ("::1", socket.AF_INET6)):
                for base, handler in ((socketserver.ThreadingUDPServer, Udp),
                                      (socketserver.ThreadingTCPServer, Tcp)):
                    cls = type("Server", (base,), {"address_family": family, "daemon_threads": True})
                    try:
                        server = cls((host, self.port), handler)
                    except OSError:
                        if family == socket.AF_INET:
                            raise
                        continue      # no IPv6 on this PC
                    self.servers.append(server)
                    threading.Thread(target=server.serve_forever, daemon=True).start()
        except OSError:
            self.stop()
            raise

    def stop(self):
        for server in self.servers:
            server.shutdown()
            server.server_close()
        self.servers = []


# ------------------------------------------------- Windows settings and safety
def restore_script(state):
    """Self-contained PowerShell that puts the old DNS back. Input is validated."""
    guid = state["guid"]
    if not re.fullmatch(r"\{[0-9A-Fa-f-]{36}\}", guid):
        raise ValueError("bad adapter id")
    ips = [str(ipaddress.ip_address(ip)) for ip in state["dns"]]
    static = ""
    if ips:
        static = ("Set-DnsClientServerAddress -InterfaceIndex $i -ServerAddresses @(%s);"
                  % ",".join(f"'{ip}'" for ip in ips))
    return ("$ErrorActionPreference='Stop';$a=Get-NetAdapter -IncludeHidden | Where-Object {$_.InterfaceGuid -eq '%s'};"
            "if($a){$i=$a.ifIndex;"
            "if((Get-DnsClientServerAddress -InterfaceIndex $i).ServerAddresses -contains '127.0.0.1'){"
            "Set-DnsClientServerAddress -InterfaceIndex $i -ResetServerAddresses;%s};"
            "Unregister-ScheduledTask -TaskName '%s' -Confirm:$false -ErrorAction SilentlyContinue}"
            "else{throw 'adapter not found'}" % (guid, static, TASK))


def encoded(script):
    return base64.b64encode(script.encode("utf-16-le")).decode("ascii")


def dhcp_dns(guid):
    """DNS that the current network hands out. Windows keeps it even while a static DNS is set."""
    path = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces" + "\\" + guid
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            value = winreg.QueryValueEx(key, "DhcpNameServer")[0]
        addresses = [ipaddress.ip_address(ip) for ip in re.split(r"[,\s]+", value) if ip]
    except (AttributeError, OSError, ValueError, TypeError):
        return []
    return [str(a) for a in addresses if not (a.is_loopback or a.is_unspecified)]


def flush_dns():
    subprocess.run(["ipconfig", "/flushdns"], capture_output=True,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


class SmartMode:
    def __init__(self, folder, powershell, write_json, log):
        self.config_file = os.path.join(folder, "smart_dns.json")
        self.backup_file = os.path.join(folder, "smart_backup.json")
        self.ps, self.write_json, self.log = powershell, write_json, log
        self.proxy = self.watchdog = None
        self.system = []        # the DNS the PC used before smart mode
        self.lock = threading.Lock()
        self.unfollow = threading.Event()     # stops watching the network's DNS

    @property
    def active(self):
        return self.proxy is not None

    def load(self):
        try:
            with open(self.config_file, encoding="utf-8") as f:
                data = json.load(f)
            return {"default": str(data["default"]), "rules": dict(data["rules"])}
        except (OSError, ValueError, KeyError, TypeError):
            return {"default": "", "rules": {}}

    def save(self, config):
        self.write_json(self.config_file, config, indent=2)

    def recover(self):
        """Restores DNS left over from a crash or power cut."""
        if not os.path.exists(self.backup_file):
            return
        with open(self.backup_file, encoding="utf-8") as f:
            state = json.load(f)
        self.ps(restore_script(state), timeout=40)
        os.remove(self.backup_file)
        self.log("Smart mode: previous DNS settings restored.")

    def enable(self, adapter, default, rules):
        with self.lock:
            if self.active:
                return
            self.recover()
            name = adapter.replace("'", "''")
            lines = self.ps(
                f"$a=Get-NetAdapter -Name ([WildcardPattern]::Escape('{name}'));$a.InterfaceGuid;"
                "(Get-DnsClientServerAddress -InterfaceIndex $a.ifIndex -AddressFamily IPv4).ServerAddresses|"
                "ForEach-Object {'SYS:'+$_};"
                "foreach($k in 'Tcpip','Tcpip6'){"
                "$p=\"HKLM:\\SYSTEM\\CurrentControlSet\\Services\\$k\\Parameters\\Interfaces\\$($a.InterfaceGuid)\";"
                "(Get-ItemProperty $p -ErrorAction SilentlyContinue).NameServer}", timeout=30)
            system = [line[4:] for line in lines if line.startswith("SYS:") and line != "SYS:127.0.0.1"]
            lines = [line for line in lines if not line.startswith("SYS:")]
            if default is None and not system:
                raise RuntimeError("No DNS found on this connection. Choose a general DNS.")
            proxy = Proxy(default or system, rules)
            proxy.start()
            try:
                # make sure the general DNS really answers before touching Windows
                test = b"\x12\x34\x01\x00\x00\x01" + bytes(6) + b"\x06google\x03com\x00\x00\x01\x00\x01"
                if ask(test, "127.0.0.1", False, proxy.port, timeout=5)[3] & 0x0F:
                    raise RuntimeError("The general DNS did not answer. Choose another one.")
                old = [ip for ip in re.split(r"[,\s]+", " ".join(lines[1:])) if ip and ip not in ("127.0.0.1", "::1")]
                state = {"guid": lines[0], "dns": old}
                restore = restore_script(state)
                self.write_json(self.backup_file, state)     # saved BEFORE any change
                args = "-NoProfile -NonInteractive -WindowStyle Hidden -EncodedCommand "
                # runs at boot / logon if the PC loses power while smart mode is on
                self.ps(
                    f"$x=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '{args}{encoded(restore)}';"
                    "$t=@((New-ScheduledTaskTrigger -AtStartup),(New-ScheduledTaskTrigger -AtLogOn));"
                    "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries;"
                    f"Register-ScheduledTask -TaskName '{TASK}' -Action $x -Trigger $t -Settings $s "
                    "-User 'SYSTEM' -RunLevel Highest -Force | Out-Null", timeout=30)
                # runs the moment this program dies, for any reason
                waiter = f"Wait-Process -Id {os.getpid()} -ErrorAction SilentlyContinue;" + restore
                self.watchdog = subprocess.Popen(
                    ["powershell"] + args.split() + [encoded(waiter)],
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                self.ps(
                    f"$i=(Get-NetAdapter -Name ([WildcardPattern]::Escape('{name}'))).ifIndex;"
                    "Set-DnsClientServerAddress -InterfaceIndex $i -ServerAddresses @('127.0.0.1','::1');"
                    "Clear-DnsClientCache", timeout=30)
                self.proxy, self.system = proxy, system
                if not old:           # DNS came from DHCP, so it differs from network to network
                    self.unfollow = threading.Event()
                    threading.Thread(target=self._follow_network, args=(lines[0], self.unfollow),
                                     daemon=True).start()
                self.log(f"Smart mode is on for '{adapter}'.")
            except Exception:
                try:
                    self.recover()
                    self._stop_watchdog()
                finally:
                    proxy.stop()
                raise

    def _follow_network(self, guid, stop, interval=3):
        while not stop.wait(interval):
            try:
                self.refresh_system(guid, stop)
            except Exception as e:
                self.log(f"Smart mode: could not follow the network change: {e}")

    def refresh_system(self, guid, stop):
        """Switches to the DNS of the network the PC is on now."""
        system = dhcp_dns(guid)
        with self.lock:
            # nothing offered (disconnected) keeps the last servers
            if stop.is_set() or not self.active or not system or system == self.system:
                return
            following = self.proxy.default is self.system     # not a general DNS the user chose
            self.system = system
            if following:
                self.proxy.default = system
        flush_dns()
        self.log(f"Smart mode: network DNS is now {', '.join(system)}")

    def _stop_watchdog(self):
        if self.watchdog:
            self.watchdog.kill()
            self.watchdog = None

    def disable(self):
        """Restores Windows first; the proxy keeps serving if that fails."""
        with self.lock:
            self.recover()
            if self.active:
                self.unfollow.set()
                self._stop_watchdog()
                self.proxy.stop()
                self.proxy = None


# --------------------------------------------------------------------- window
def dns_choices(app):
    """'Category/name' -> IPv4 addresses, for every usable DNS in the app."""
    choices = {}
    for category, servers in app.dns_servers.items():
        for name, ips in servers.items():
            good = []
            for ip in ips[:2]:
                try:
                    address = ipaddress.ip_address(ip)
                    if address.version == 4 and not (address.is_unspecified or address.is_loopback):
                        good.append(str(address))
                except ValueError:
                    pass
            if good:
                choices[f"{category}/{name}"] = good
    return choices


def clean_domain(text):
    host = text.strip().lower().split("://")[-1].split("/")[0].split(":")[0].strip(".")
    host = host[4:] if host.startswith("www.") else host
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        return ""
    return host if re.fullmatch(r"([a-z0-9_-]+\.)+[a-z0-9-]{2,}", host) else ""


def resolved_config(config, choices):
    """(general DNS or None for the PC's own, rules)"""
    rules = {d: choices[c] for d, c in config["rules"].items() if c in choices}
    return choices.get(config["default"]), rules


def apply_live(smart, config, choices):
    """Hands changed rules to the running proxy."""
    if not smart.active:
        return
    default, smart.proxy.rules = resolved_config(config, choices)
    smart.proxy.default = default or smart.system
    threading.Thread(target=flush_dns, daemon=True).start()


def dns_changed(app, old_key, new_key):
    """Keeps the rules right after a DNS was edited, renamed (new_key) or deleted (None).

    Returns the sites whose rule was removed.
    """
    smart = app.smart
    config = smart.load()
    used = [d for d, key in config["rules"].items() if key == old_key]
    if used or config["default"] == old_key:
        for domain in used:
            if new_key:
                config["rules"][domain] = new_key
            else:
                del config["rules"][domain]
        if config["default"] == old_key:
            config["default"] = new_key or ""
        try:
            smart.save(config)
        except OSError as e:
            smart.log(f"Could not save smart DNS rules: {e}")
    apply_live(smart, config, dns_choices(app))
    return [] if new_key else sorted(used)


def short_name(key):
    return key.split("/", 1)[-1]


def label(text, style=None):
    widget = QLabel(text)
    widget.setWordWrap(True)
    if style:
        widget.setObjectName(style)
    return widget


def card(parent_layout, stretch=0):
    frame = QFrame()
    frame.setObjectName("Card")
    box = QVBoxLayout(frame)
    box.setContentsMargins(16, 14, 16, 14)
    box.setSpacing(10)
    parent_layout.addWidget(frame, stretch)
    return box


class DnsPicker(QPushButton):
    """A button that opens a searchable DNS list."""

    def __init__(self, options, selected, hint, on_change=None):
        super().__init__()
        self.options, self.hint, self.on_change = options, hint, on_change     # key -> (name, addresses)
        self.setMinimumSize(190, 36)
        self.clicked.connect(self.open)
        self.select(selected if selected in options else next(iter(options), None))

    def select(self, key):
        self.key = key
        self.setText(self.options.get(key, ("—", ""))[0] + "  ▾")

    def currentData(self):
        return self.key

    def open(self):
        popup = QFrame(self, Qt.WindowType.Popup)
        popup.setObjectName("Card")
        box = QVBoxLayout(popup)
        search = QLineEdit()
        search.setPlaceholderText(self.hint)
        items = QListWidget()
        items.setStyleSheet("QListWidget { background: transparent; border: none; }"
                            "QListWidget::item { padding: 8px; border-radius: 8px; }"
                            "QListWidget::item:hover, QListWidget::item:selected { background: rgba(110,110,245,0.35); }")
        for key, (name, addresses) in self.options.items():
            item = QListWidgetItem(f"{name}    {addresses}")
            item.setData(Qt.ItemDataRole.UserRole, key)
            items.addItem(item)
        box.addWidget(search)
        box.addWidget(items)

        def pick(item):
            popup.close()
            self.select(item.data(Qt.ItemDataRole.UserRole))
            if self.on_change:
                self.on_change()

        def visible():
            return [items.item(i) for i in range(items.count()) if not items.item(i).isHidden()]

        def narrow(text):
            for i in range(items.count()):
                items.item(i).setHidden(text.strip().lower() not in items.item(i).text().lower())

        search.textChanged.connect(narrow)
        search.returnPressed.connect(lambda: visible() and pick(visible()[0]))
        items.itemClicked.connect(pick)
        popup.resize(320, 340)
        popup.move(self.mapToGlobal(QPoint(0, self.height() + 4)))
        popup.show()
        search.setFocus()
        self.popup = popup


class SmartPage:
    """The Smart DNS page inside the main window."""

    def __init__(self, app):
        self.app, self.smart = app, app.smart
        self.ui = sys.modules[type(app).__module__]      # the app's own page and button styles
        self.choices = dns_choices(app)
        self.config = self.smart.load()
        t = app.tr
        self.page = self.ui.AppPage(app)
        box = QVBoxLayout(self.page.body)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(12)
        box.addWidget(label(t("Smart DNS"), "H1"))
        box.addWidget(label(t("Give special sites their own DNS. Everything else uses one general DNS."), "Muted"))

        top = QHBoxLayout()
        card(box).addLayout(top)
        self.status = label("", "H2")
        self.toggle = self.ui.make_button("", "primary")
        self.toggle.setMinimumSize(130, 40)
        self.toggle.clicked.connect(self.switch)
        top.addWidget(self.status, 1)
        top.addWidget(self.toggle)

        sites = card(box, 1)
        sites.addWidget(label(t("Special sites"), "H2"))
        row = QHBoxLayout()
        self.domain = QLineEdit()
        self.domain.setPlaceholderText(t("Site address, e.g. spotify.com"))
        self.domain.returnPressed.connect(self.add)
        self.dns = DnsPicker(self.options(), "Iranian/Shecan", t("Search name or address"))
        add = self.ui.make_button(t("Add"), "soft")
        add.clicked.connect(self.add)
        row.addWidget(self.domain, 1)
        row.addWidget(self.dns)
        row.addWidget(add)
        sites.addLayout(row)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        holder = QWidget()
        self.rows = QVBoxLayout(holder)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(holder)
        sites.addWidget(scroll, 1)

        general = QHBoxLayout()
        card(box).addLayout(general)
        general.addWidget(label(t("General DNS (all other sites)")), 1)
        self.default = DnsPicker(self.options(system=True), self.config["default"] or "system",
                                 t("Search name or address"), self.default_changed)
        general.addWidget(self.default)
        for picker in (self.dns, self.default):
            picker.setCursor(Qt.CursorShape.PointingHandCursor)
            picker.setStyleSheet(
                "QPushButton { background: %(input_bg)s; border: 1px solid %(border_strong)s;"
                " border-radius: 10px; padding: 0 14px; }"
                "QPushButton:hover { border: 1px solid #6e6ef5; }" % self.ui.PAL)
        for widget in (self.domain, self.dns, add, self.default):
            widget.setFixedHeight(42)
        box.addWidget(label(t("Turn off 'Secure DNS' in your browser. A VPN may ignore these rules."), "Faint"))
        self.refresh()

    def options(self, system=False):
        """Favorites first, then popular ones, then the rest."""
        favorites = [k for k in self.app.favorites if k in self.choices]
        options = {"system": (self.app.tr("Default (no change)"), "")} if system else {}
        for key in favorites + [k for k in POPULAR if k in self.choices] + list(self.choices):
            options[key] = (("★ " if key in favorites else "") + short_name(key), self.choices[key][0])
        return options

    def show(self, nav):
        self.page.show(nav)

    def refresh(self, error=""):
        try:
            t = self.app.tr
            while self.rows.count():
                old = self.rows.takeAt(0).widget()
                old.hide()
                old.deleteLater()
            for domain, key in sorted(self.config["rules"].items()):
                frame = QFrame()
                frame.setObjectName("Card")
                row = QHBoxLayout(frame)
                row.setContentsMargins(12, 6, 8, 6)
                row.addWidget(label(domain), 1)
                inactive = "" if key in self.choices else "  ⚠ " + t("not active")
                row.addWidget(label(short_name(key) + inactive, "Muted"))
                remove = self.ui.make_button("✕", "soft")
                remove.clicked.connect(lambda _, d=domain: self.remove(d))
                row.addWidget(remove)
                self.rows.addWidget(frame)
            if not self.config["rules"]:
                self.rows.addWidget(label(t("No special sites yet. Add one above."), "Faint"))
            self.toggle.setEnabled(bool(self.choices))
            self.toggle.setText(t("Turn off" if self.smart.active else "Turn on"))
            self.status.setText(error or ("● " if self.smart.active else "○ ")
                                + t("Smart mode is on" if self.smart.active else "Smart mode is off"))
        except RuntimeError:        # the page was closed meanwhile
            pass

    def resolved(self):
        return resolved_config(dict(self.config, default=self.default.currentData()), self.choices)

    def default_changed(self):
        self.config["default"] = self.default.currentData()
        self.changed()

    def changed(self):
        try:
            self.smart.save(self.config)
        except OSError as e:
            self.smart.log(f"Could not save smart DNS rules: {e}")
        apply_live(self.smart, dict(self.config, default=self.default.currentData()), self.choices)

    def add(self):
        domain = clean_domain(self.domain.text())
        if not domain:
            self.refresh(self.app.tr("Enter a site address like spotify.com"))
        elif self.dns.currentData():
            self.config["rules"][domain] = self.dns.currentData()
            self.domain.clear()
            self.changed()
            self.refresh()

    def remove(self, domain):
        self.config["rules"].pop(domain, None)
        self.changed()
        self.refresh()

    def switch(self):
        app, smart = self.app, self.smart
        if app._busy:
            return
        turn_on = not smart.active
        if turn_on and not app.is_admin():
            self.refresh(app.tr("Run the program as administrator first."))
            return
        if turn_on:
            default, rules = self.resolved()
        app._busy = True
        self.toggle.setEnabled(False)
        self.status.setText("...")

        def work():
            error = ""
            try:
                if turn_on:
                    adapter = app.get_network_interface()
                    if not adapter:
                        return
                    smart.enable(adapter, default, rules)
                else:
                    smart.disable()
            except Exception as e:
                error = str(e)
                smart.log(f"Smart mode error: {e}")
            finally:
                app._busy = False
                app.ui(self.refresh, error)

        threading.Thread(target=work, daemon=True).start()
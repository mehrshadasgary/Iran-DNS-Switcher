"""In-app update: show what is new, download, verify, replace the exe and restart."""
import hashlib, os, platform, re, subprocess, sys, threading

import requests
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QTextBrowser, QVBoxLayout

ASSET = "Iran_DNS_Switcher.exe"
# a cancelled download may still be waiting on the network: never let two write the same file
_DOWNLOAD_LOCK = threading.Lock()


class Cancelled(Exception):
    pass


def clean_notes(body):
    """GitHub notes may wrap the text in HTML tags, which hides it in the Qt view."""
    return re.sub(r"</?[a-zA-Z][^>]*>", "", body or "").replace("\r\n", "\n").strip()


def pick_asset(release, repo):
    """The exe of this release, only if it can be verified."""
    found = [
        asset for asset in release.get("assets", [])
        if re.fullmatch(r"iran[ ._-]?dns[ ._-]?switcher(?!.*win(dows)?[ ._-]?7).*\.exe", asset.get("name", ""), re.IGNORECASE)
        and str(asset.get("digest", "")).startswith("sha256:")
        and asset.get("browser_download_url", "").startswith(f"https://github.com/{repo}/releases/download/")
    ]
    found.sort(key=lambda asset: asset["name"] != ASSET)      # the usual name wins
    return found[0] if found else None


def can_self_update():
    # not from .py source, and not on Windows 7/8 (that has its own build)
    return bool(getattr(sys, "frozen", False)) and platform.release() not in ("7", "8", "8.1")


def download(asset, target, progress):
    digest, done, total = hashlib.sha256(), 0, asset["size"]
    try:
        with requests.get(asset["browser_download_url"], stream=True, timeout=30) as response:
            response.raise_for_status()
            with open(target, "wb") as f:
                for chunk in response.iter_content(256 * 1024):
                    f.write(chunk)
                    digest.update(chunk)
                    done += len(chunk)
                    progress(min(100, done * 100 // total))
        if done != total or "sha256:" + digest.hexdigest() != asset["digest"].lower():
            raise RuntimeError("The downloaded file is damaged. Please try again.")
    except BaseException:
        if os.path.exists(target):
            os.remove(target)
        raise


def install(new_file, exe):
    """A running exe can be renamed on Windows. Any failure puts the old one back."""
    old = exe + ".old"
    os.replace(exe, old)
    try:
        os.replace(new_file, exe)
        subprocess.Popen([exe, "--updated"], close_fds=True,
                         env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"))
    except OSError:
        os.replace(old, exe)
        raise


def cleanup():
    if getattr(sys, "frozen", False):
        for suffix in (".old", ".new"):
            try:
                os.remove(sys.executable + suffix)
            except OSError:
                pass      # still in use: removed next time


class UpdatePage:
    def __init__(self, app, release):
        self.app, self.release = app, release
        self.asset = pick_asset(release, app.github_repo)
        self.busy = False
        self.cancelled = threading.Event()
        ui = sys.modules[type(app).__module__]
        t = app.tr
        self.page = ui.AppPage(app)
        box = QVBoxLayout(self.page.body)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(12)

        head = QFrame()
        head.setObjectName("Card")
        row = QHBoxLayout(head)
        row.setContentsMargins(18, 16, 18, 16)
        titles = QVBoxLayout()
        title = QLabel(t("A new version is ready"))
        title.setObjectName("H1")
        size = f"   •   {self.asset['size'] / 1048576:.1f} MB" if self.asset else ""
        versions = QLabel(f"\u200e{app.current_version}  →  {release.get('tag_name')}{size}")
        versions.setObjectName("Muted")
        titles.addWidget(title)
        titles.addWidget(versions)
        row.addLayout(titles, 1)
        box.addWidget(head)

        what = QLabel(t("What's new"))
        what.setObjectName("H2")
        box.addWidget(what)
        notes = QTextBrowser()
        notes.setOpenExternalLinks(True)
        notes.setStyleSheet("QTextBrowser { background: %(card)s; border: 1px solid %(border)s;"
                            " border-radius: 12px; padding: 10px; }" % ui.PAL)
        text = clean_notes(release.get("body")) or t("No release notes.")
        if re.search("[\u0600-\u06ff]", text):
            notes.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            option = notes.document().defaultTextOption()
            option.setTextDirection(Qt.LayoutDirection.RightToLeft)
            notes.document().setDefaultTextOption(option)
        notes.setMarkdown(text)
        box.addWidget(notes, 1)

        self.status = QLabel()
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        self.bar = QProgressBar()
        self.bar.setFixedHeight(10)
        self.bar.setTextVisible(False)
        self.bar.hide()
        box.addWidget(self.bar)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        later = ui.make_button(t("Later"), "soft")
        later.clicked.connect(self.page.close)
        direct = self.asset and can_self_update()
        self.update = ui.make_button(t("Update now" if direct else "Open download page"), "primary")
        self.update.setMinimumWidth(170)
        self.update.clicked.connect(self.start if direct else lambda: app.open_link(release.get("html_url")))
        for button in (later, self.update):
            button.setFixedHeight(42)
            buttons.addWidget(button)
        box.addLayout(buttons)
        # "Later", "Back" or opening another page all end up here
        self.page.finished.connect(self.cancel)

    def cancel(self):
        self.cancelled.set()
        self.busy = False

    def show(self):
        self.page.show()

    def on_ui(self, job, *args):
        def run():
            try:
                job(*args)
            except RuntimeError:      # the page was closed; the download goes on
                pass
        self.app.ui(run)

    def progress(self, percent):
        self.bar.setValue(percent)
        self.status.setText(self.app.tr("Downloading… {percent}%").format(percent=percent))

    def failed(self, error):
        self.update.setEnabled(True)
        self.update.setText(self.app.tr("Try again"))
        self.bar.hide()
        self.status.setText(error)

    def start(self):
        if self.busy:
            return
        self.busy = True
        self.update.setEnabled(False)
        self.bar.show()
        self.progress(0)
        threading.Thread(target=self.work, daemon=True).start()

    def work(self):
        exe, last = sys.executable, [-1]

        def report(percent):
            if self.cancelled.is_set():
                raise Cancelled      # download() removes the partial file
            if percent != last[0]:
                last[0] = percent
                self.on_ui(self.progress, percent)

        try:
            with _DOWNLOAD_LOCK:
                report(0)
                download(self.asset, exe + ".new", report)
            self.app.ui(self.finish, exe)
        except Cancelled:
            self.app.log("Update cancelled.")
        except Exception as e:
            if self.cancelled.is_set():
                return
            self.busy = False
            self.app.log(f"Update failed: {e}")
            self.on_ui(self.failed, str(e))

    def finish(self, exe):
        if self.cancelled.is_set():      # closed after the download had already ended
            return
        try:
            if self.app._busy:
                raise RuntimeError(self.app.tr("A DNS change is running. Try again in a moment."))
            install(exe + ".new", exe)
        except Exception as e:
            self.busy = False
            self.app.log(f"Update failed: {e}")
            self.failed(str(e))
            return
        self.app._quit_app()
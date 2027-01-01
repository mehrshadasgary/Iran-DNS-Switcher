# Iran DNS Switcher  v2.8

# --- Imports ---
import sys
import os
import re
import json
import ipaddress
import certifi
import ssl
import socket
import copy
import ctypes
import threading
import subprocess
import tempfile
import time
import webbrowser
import weakref
import urllib.parse
import concurrent.futures
from datetime import datetime

import requests

try:
    import winreg
except ImportError:          # non-Windows (the app itself is Windows-only)
    winreg = None

import smart_dns
import updater
from PyQt6.QtCore import (
    Qt, QObject, QTimer, QSize, QPoint, QRectF, QByteArray, QPropertyAnimation,
    QEasingCurve, QParallelAnimationGroup, pyqtSignal, pyqtProperty
)
from PyQt6.QtGui import (
    QIcon, QPixmap, QPainter, QColor, QFont, QPen, QBrush, QLinearGradient,
    QAction, QActionGroup, QTextCharFormat, QTextCursor, QGuiApplication
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QDialog, QFrame, QLabel, QPushButton,
    QAbstractButton, QButtonGroup, QLineEdit, QComboBox, QPlainTextEdit, QTextBrowser,
    QScrollArea, QStackedWidget, QProgressBar, QMenu, QFileDialog, QSystemTrayIcon,
    QVBoxLayout, QHBoxLayout, QGridLayout, QSizePolicy, QGraphicsOpacityEffect
)
from PyQt6.QtSvg import QSvgRenderer

APP_TITLE = "Iran DNS Switcher"

# =============================================================================
#  TRANSLATIONS  (original dictionary, unchanged)
# =============================================================================
TRANSLATIONS = {
    "Persian": {
        "Fast & Easy DNS Configuration for Iran": "تنظیم سریع و آسان دی ان اس برای ایران",
        "Ready to change DNS": "آماده برای تغییر دی ان اس",
        "Show Current DNS": "نمایش دی ان اس فعلی",
        "Ping Current DNS": "پینگ دی ان اس فعلی",
        "Ping All DNS": "پینگ تمام دی ان اس ها",
        "Add Custom DNS": "افزودن دی ان اس دلخواه",
        "Select DNS Provider:": "انتخاب ارائه‌دهنده دی ان اس:",
        "Iranian": "ایرانی",
        "Foreign": "خارجی",
        "Custom": "دلخواه",
        "Default DNS": "دی ان اس پیش‌فرض",
        "Network": "شبکه",
        "URL Scanner": "اسکنر آدرس (URL)",
        "Settings": "تنظیمات",
        "Log": "لاگ (گزارش)",
        "Update DNS List": "بروزرسانی لیست",
        "Help": "راهنما",
        "Help / FAQ": "راهنما / سوالات متداول",
        "1. URL Scanner:": "۱. اسکنر آدرس:",
        "Enter a blocked website URL. The scanner tests all DNS servers and finds the ones that bypass the block.": "آدرس سایت تحریم شده را وارد کنید. اسکنر تمام دی ان اس ها را تست کرده و موردی که تحریم را دور می‌زند پیدا می‌کند.",
        "2. DoH (DNS over HTTPS):": "۲. پروتکل DoH:",
        "Encrypts your DNS requests. This increases privacy and helps bypass deep packet inspection (DPI). Recommended for Windows 11+.": "درخواست‌های دی ان اس شما را رمزنگاری می‌کند. این کار امنیت را افزایش داده و به دور زدن فیلترینگ پیشرفته (DPI) کمک می‌کند. (پیشنهاد برای ویندوز ۱۱+)",
        "3. IPv6 Anti-Leak:": "۳. جلوگیری از نشت IPv6:",
        "If enabled without custom IPv6 servers, it blocks IPv6 traffic to prevent your real ISP DNS from leaking.": "اگر فعال باشد و آی‌پی نسخه ۶ وارد نکرده باشید، ترافیک IPv6 را مسدود می‌کند تا از نشت دی ان اس اصلی اینترنت شما جلوگیری شود.",
        "4. Network Selection:": "۴. انتخاب شبکه:",
        "If 'Auto-detect' fails (e.g., due to active VPNs), manually select your Wi-Fi or Ethernet adapter using the 'Network Adapter' button on the main page.": "اگر تشخیص خودکار به دلیل روشن بودن VPN و... کار نکرد، کارت شبکه خود (وای‌فای یا لن) را به صورت دستی از دکمه 'کارت شبکه' در صفحه اصلی انتخاب کنید.",
        "Always Run as Administrator": "همیشه با دسترسی ادمین اجرا شود",
        "Ask for administrator rights every time the app starts": "هر بار اجرای برنامه، دسترسی ادمین درخواست می‌شود",
        "Run on Windows Startup": "اجرا هنگام روشن شدن ویندوز",
        "Minimize to System Tray": "کوچک کردن در System Tray",
        "Enable IPv6 Support": "فعال‌سازی پشتیبانی IPv6",
        "Enable DoH (Windows 11+)": "فعال‌سازی DoH (ویندوز ۱۱ به بالا)",
        "Theme": "پوسته",
        "Dark": "تاریک",
        "Light": "روشن",
        "Language": "زبان",
        "English": "انگلیسی (English)",
        "Persian": "فارسی",
        "Contact Me": "ارتباط با من",
        "Developed by Mehrshad Asgary": "توسعه یافته توسط مهرشاد عسگری",
        "Auto-detect (Default)": " خودکار (پیش‌فرض)",
        "No interfaces found": "هیچ شبکه‌ای یافت نشد",
        "No DNS servers in '{category}' category.": "هیچ دی ان اس در دسته '{category}' یافت نشد.",
        "Application Log": "لاگ برنامه",
        "Copy to Clipboard": "کپی در کلیپ‌بورد",
        "Close": "بستن",
        "Copied": "کپی شد",
        "Log content has been copied to the clipboard.": "محتوای لاگ در کلیپ‌بورد کپی شد.",
        "Checking for updates...": "در حال بررسی بروزرسانی...",
        "New update is available.": "بروزرسانی جدید در دسترس است.",
        "Update Available": "بروزرسانی جدید",
        "A new version ({latest_version}) is available!\n\nYou are currently using version {current_version}.\n\nWould you like to go to the download page?": "یک نسخه جدید ({latest_version}) در دسترس است!\n\nشما در حال استفاده از نسخه {current_version} هستید.\n\nآیا مایلید به صفحه دانلود بروید؟",
        "Application is up to date.": "برنامه بروز است.",
        "This will fetch the latest DNS list from GitHub. Your custom DNS entries will not be affected.\n\nDo you want to continue?": "این کار جدیدترین لیست دی ان اس را از گیت‌هاب دریافت می‌کند. دی ان اس‌های دلخواه شما تغییری نخواهند کرد.\n\nآیا مایل به ادامه هستید؟",
        "Updating DNS list from GitHub...": "در حال بروزرسانی لیست دی ان اس از گیت‌هاب...",
        "Update Error": "خطا در بروزرسانی",
        "The fetched DNS list from GitHub is empty or has an invalid format.": "لیست دی ان اس دریافت شده از گیت‌هاب خالی است یا فرمت نامعتبری دارد.",
        "A network error occurred while fetching the DNS list:\n\n{e}": "خطای شبکه هنگام دریافت لیست دی ان اس:\n\n{e}",
        "An unexpected error occurred:\n\n{e}": "خطای غیرمنتظره‌ای رخ داد:\n\n{e}",
        "✓ DNS list updated successfully!": "✓ لیست دی ان اس با موفقیت بروز شد!",
        "Update Complete": "بروزرسانی تکمیل شد",
        "The DNS list has been successfully updated from GitHub.": "لیست دی ان اس با موفقیت از گیت‌هاب بروزرسانی شد.",
        "Delete '{name}'": "حذف '{name}'",
        "Pinging all DNS servers...": "در حال پینگ تمام دی ان اس ها...",
        "Pinging {name}...": "در حال پینگ {name}...",
        "All DNS Ping Results": "نتایج پینگ تمام دی ان اس ها",
        "Ping Results (Sorted by Latency):": "نتایج پینگ (مرتب شده بر اساس سرعت):",
        "DNS Name": "نام دی ان اس",
        "Primary IP": "آی‌پی اصلی",
        "Latency": "تاخیر",
        "Connect to Fastest: {name}": "اتصال به سریع‌ترین: {name}",
        "Ping test complete. Results are ready.": "تست پینگ کامل شد. نتایج آماده است.",
        "Error": "خطا",
        "An error occurred. Could not find the details for '{name}' to apply the settings.": "خطایی رخ داد. اطلاعات '{name}' برای اعمال تنظیمات یافت نشد.",
        "Pinging current DNS...": "در حال پینگ دی ان اس فعلی...",
        "Ping Failed": "پینگ ناموفق",
        "Could not determine the current DNS server to ping.": "دی ان اس فعلی برای گرفتن پینگ شناسایی نشد.",
        "Ping failed: No current DNS found.": "خطا در پینگ: دی ان اس فعلی یافت نشد.",
        "Current DNS Ping": "پینگ دی ان اس فعلی",
        "Ping result for {ip}:\n\n{display}": "نتیجه پینگ برای {ip}:\n\n{display}",
        "Ping for {ip}: {display}": "پینگ برای {ip}: {display}",
        "Failed to open link:\n{e}": "باز کردن لینک ناموفق بود:\n{e}",
        "Failed to run as administrator": "اجرا به عنوان ادمین ناموفق بود",
        "Network Error": "خطای شبکه",
        "Could not determine the default route interface. Please check your internet connection.": "کارت شبکه پیش‌فرض شناسایی نشد. لطفاً اتصال اینترنت خود را بررسی کنید.",
        "Network Interface Error": "خطای کارت شبکه",
        "Manage Custom DNS": "مدیریت دی ان اس دلخواه",
        "Enter Custom DNS Servers:": "سرورهای دی ان اس دلخواه خود را وارد کنید:",
        "Custom DNS Name (e.g., My DNS)": "نام دی ان اس (مثال: My DNS)",
        "Primary IPv4 (e.g., 8.8.8.8)": "IPv4 اصلی (مثال: 8.8.8.8)",
        "Secondary IPv4 (Optional)": "IPv4 دوم (اختیاری)",
        "Primary IPv6 (Optional)": "IPv6 اصلی (اختیاری)",
        "Secondary IPv6 (Optional)": "IPv6 دوم (اختیاری)",
        "Save DNS": "ذخیره دی ان اس",
        "IPv6 addresses (optional)": "آدرس‌های IPv6 (اختیاری)",
        "Backup & Restore:": "پشتیبان‌گیری و بازیابی:",
        "Export JSON": "خروجی JSON",
        "Import JSON": "ورودی JSON",
        "Export": "خروجی",
        "No custom DNS servers found to export.": "هیچ دی ان اس دلخواهی برای گرفتن خروجی یافت نشد.",
        "Export Custom DNS": "گرفتن خروجی از دی ان اس",
        "Export Successful": "خروجی موفقیت‌آمیز",
        "Custom DNS successfully exported to:\n{path}": "دی ان اس‌های دلخواه با موفقیت استخراج شدند به:\n{path}",
        "Export Failed": "خطا در خروجی",
        "Failed to export custom DNS:\n{e}": "خطا در گرفتن خروجی دی ان اس:\n{e}",
        "Import Custom DNS": "وارد کردن دی ان اس",
        "Import Successful": "ورود موفقیت‌آمیز",
        "Successfully imported {count} new DNS entries.": "تعداد {count} دی ان اس جدید با موفقیت اضافه شد.",
        "Import Info": "اطلاعات ورود",
        "No new DNS entries were found. All entries in the file already exist.": "دی ان اس جدیدی یافت نشد. همه موارد از قبل وجود دارند.",
        "Import Failed": "خطا در ورود",
        "Failed to import custom DNS. Ensure it's a valid JSON file.\nError: {e}": "خطا در وارد کردن دی ان اس. مطمئن شوید فایل JSON معتبر است.\nخطا: {e}",
        "Input Error": "خطای ورودی",
        "Primary IP (IPv4 or IPv6) cannot be empty.": "وارد کردن حداقل یک آی‌پی اصلی (IPv4 یا IPv6) الزامی است.",
        "Primary IPv4 field cannot be empty.": "فیلد IPv4 اصلی نمی‌تواند خالی باشد.",
        "Invalid IP": "آی‌پی نامعتبر",
        "The primary IPv4 address '{ip}' is not valid.": "آدرس IPv4 اصلی '{ip}' معتبر نیست.",
        "The secondary IPv4 address '{ip}' is not valid.": "آدرس IPv4 دوم '{ip}' معتبر نیست.",
        "The primary IPv6 address '{ip}' is not valid.": "آدرس IPv6 اصلی '{ip}' معتبر نیست.",
        "The secondary IPv6 address '{ip}' is not valid.": "آدرس IPv6 دوم '{ip}' معتبر نیست.",
        "DNS Exists": "دی ان اس موجود است",
        "A DNS with the name '{name}' already exists in Custom DNS.": "یک دی ان اس با نام '{name}' در لیست دلخواه از قبل وجود دارد.",
        "Success": "موفقیت",
        "DNS '{name}' has been added to the list.": "دی ان اس '{name}' با موفقیت به لیست اضافه شد.",
        "Confirm Deletion": "تایید حذف",
        "Are you sure you want to delete '{name}'?": "آیا مطمئن هستید که می‌خواهید '{name}' را حذف کنید؟",
        "Administrator Access Required": "نیاز به دسترسی ادمین (Administrator)",
        "This application needs administrator privileges to change DNS settings.\n\nWould you like to restart as administrator?": "این برنامه برای تغییر تنظیمات دی ان اس نیاز به دسترسی ادمین دارد.\n\nآیا مایلید برنامه را به عنوان ادمین مجددا راه‌اندازی کنید؟",
        "✗ Error: No active network interface found": "✗ خطا: کارت شبکه فعالی یافت نشد",
        "Changing to {name} for '{interface}'...": "در حال تغییر به {name} برای '{interface}'...",
        "✓ DNS for '{interface}' set to Default (DHCP)": "✓ دی ان اس '{interface}' به پیش‌فرض تغییر کرد",
        "DNS successfully set to Default (DHCP) for interface '{interface}'": "دی ان اس با موفقیت برای کارت شبکه '{interface}' به حالت پیش‌فرض (DHCP) تنظیم شد",
        "✓ DNS for '{interface}' changed to {name}": "✓ دی ان اس '{interface}' به {name} تغییر یافت",
        "DNS successfully changed to {name} for interface '{interface}'\n\nIPv4: {ip}": "دی ان اس با موفقیت به {name} برای کارت شبکه '{interface}' تغییر یافت\n\nIPv4: {ip}",
        "\n(IPv6 Blocked to prevent DNS Leak)": "\n(برای جلوگیری از نشت، IPv6 مسدود شد)",
        "\n\n🔒 DoH Enforced (Encrypted Connection)": "\n\n🔒 اتصال DoH فعال است (اتصال رمزنگاری شده)",
        "✗ Unexpected error during DNS change": "✗ خطای غیرمنتظره هنگام تغییر دی ان اس",
        "An unexpected error occurred during DNS change:\n{e}": "خطای غیرمنتظره در حین تغییر دی ان اس رخ داد:\n{e}",
        "Current DNS Servers for '{interface}':\n\n": "دی ان اس های فعلی برای '{interface}':\n\n",
        "IPv4 Servers:\n": "سرورهای IPv4:\n",
        "  • {label}: {ip}{doh}\n": "  • {label}: {ip}{doh}\n",
        "IPv6 Servers:\n": "سرورهای IPv6:\n",
        "DNS servers configured automatically through DHCP or no static DNS specified.\n\n": "سرورهای دی ان اس روی حالت خودکار (DHCP) هستند یا دی ان اس ثابتی ثبت نشده است.\n\n",
        "🔒 DoH Status: Active (Encrypted HTTPS connection)\n": "🔒 وضعیت DoH: فعال (اتصال رمزنگاری شده HTTPS)\n",
        "DNS name: {name}\n\n": "نام دی ان اس: {name}\n\n",
        "Unknown (not in the list)": "ناشناس (در لیست نیست)",
        "Current DNS Status": "وضعیت فعلی دی ان اس",
        "Failed to get DNS information:\n{e}": "خطا در دریافت اطلاعات دی ان اس:\n{e}",
        "Confirm Exit": "تایید خروج",
        "Are you sure you want to exit?": "آیا مطمئن هستید که می‌خواهید خارج شوید؟",
        "Registry Error": "خطای ریجستری",
        "Failed to add to startup:\n{e}": "خطا در اضافه کردن به استارتاپ:\n{e}",
        "Failed to remove from startup:\n{e}": "خطا در حذف از استارتاپ:\n{e}",
        "Sanction Bypass Scanner": "اسکنر دور زدن تحریم‌ها",
        "Find Working DNS for Restricted Websites": "یافتن دی ان اس فعال برای سایت‌های تحریم شده",
        "Iranian DNS": "دی ان اس ایرانی",
        "Foreign DNS": "دی ان اس خارجی",
        "Custom DNS": "دی ان اس دلخواه",
        "Website or IP (e.g., spotify.com or 1.1.1.1)": "آدرس سایت یا آی‌پی (مثلاً spotify.com یا 1.1.1.1)",
        "Stop": "توقف",
        "Scan": "اسکن",
        "Waiting for scan...": "منتظر اسکن...",
        "Connect to Selected": "اتصال به انتخاب شده",
        "Please enter a valid URL.": "لطفاً یک آدرس سایت معتبر وارد کنید.",
        "Selection Error": "خطای انتخاب",
        "Please select at least one DNS category to scan.": "لطفاً حداقل یک دسته دی ان اس را برای اسکن انتخاب کنید.",
        "Scanning...": "در حال اسکن...",
        "Target Domain": "دامنه هدف",
        "⚠️ Scan stopped by user.\n": "⚠️ اسکن توسط کاربر متوقف شد.\n",
        "Testing {name} ... ": "در حال تست {name} ... ",
        "❌ Blocked (Access Denied by Firewall)\n": "❌ مسدود شده (رد دسترسی توسط فایروال)\n",
        "✅ Works ({status})\n": "✅ کار میکند ({status})\n",
        "✅ Works (Internal Redirect)\n": "✅ کار میکند (تغییر مسیر داخلی)\n",
        "⚠️ Redirected without Location header.\n": "⚠️ ریدایرکت بدون هدر Location.\n",
        "❌ Blocked ({status})\n": "❌ مسدود شده ({status})\n",
        "⚠️ Reached, but: {status}\n": "⚠️ سایت در دسترس بود، اما: {status}\n",
        "❌ Failed (Timeout)\n": "❌ ناموفق (تایم‌اوت)\n",
        "❌ Failed (Connection Error)\n": "❌ ناموفق (خطای اتصال)\n",
        "❌ Domain Resolution Failed\n": "❌ خطا در تشخیص دامنه\n",
        "❌ DNS Error\n": "❌ خطای دی ان اس\n",
        "❌ Failed (Too many redirects)\n": "❌ ناموفق (تغییر مسیر بیش از حد)\n",
        "❌ Timeout (DNS did not answer)\n": "❌ تایم‌اوت (دی ان اس جواب نداد)\n",
        "❌ Error: {e}\n": "❌ خطا: {e}\n",
        "❌ Filtered (block page IP: {ip})\n": "❌ فیلتر است (آی‌پی صفحه فیلترینگ: {ip})\n",
        "Ping of working DNS (lowest first):\n": "پینگ دی ان اس‌های موفق (از کمترین):\n",
        "[{ip}, ping: {ping}] ": "[{ip}، پینگ: {ping}] ",
        "Target IP: {ip}\n": "آی‌پی مقصد: {ip}\n",
        "Ping: {ping}\n": "پینگ: {ping}\n",
        "✅ Port {port} is open\n": "✅ پورت {port} باز است\n",
        "❌ Port {port} did not connect\n": "❌ به پورت {port} وصل نشد\n",
        "An IP address needs no DNS": "برای آی‌پی به دی ان اس نیازی نیست",
        "✅ Works (browser check page)\n": "✅ کار می‌کند (صفحه بررسی مرورگر)\n",
        "❌ Failed (Invalid certificate)\n": "❌ ناموفق (گواهی امنیتی نامعتبر)\n",
        "Working DNS: {count} of {total}\n": "دی ان اس موفق: {count} از {total}\n",
        "✗ DNS was not changed": "✗ دی ان اس تغییر نکرد",
        "DNS was not applied. Run as administrator and check the selected network adapter.\n\n{detail}": "دی ان اس اعمال نشد. برنامه را با دسترسی ادمین اجرا کنید و کارت شبکه انتخاب‌شده را بررسی کنید.\n\n{detail}",
        "\n⚠️ IPv6 settings were not applied": "\n⚠️ تنظیمات IPv6 اعمال نشد",
        "\n\n⚠️ DoH could not be enabled": "\n\n⚠️ DoH فعال نشد",
        "Save site": "ذخیره سایت",
        "Saved sites (click to scan, right-click to delete)": "سایت‌های ذخیره‌شده (کلیک برای اسکن، راست‌کلیک برای حذف)",
        "You can save up to {count} sites.": "حداکثر {count} سایت را می‌توانید ذخیره کنید.",
        "Edit '{name}'": "ویرایش '{name}'",
        "Edit Custom DNS:": "ویرایش دی ان اس دلخواه:",
        "DNS '{name}' has been updated.": "دی ان اس '{name}' ویرایش شد.",
        "Scan complete.\n": "اسکن کامل شد.\n",
        "No working DNS found": "دی ان اس فعالی یافت نشد",
        "Primary": "اصلی",
        "Secondary": "دوم",
        "Cut": "برش",
        "Copy": "کپی",
        "Paste": "چسباندن"
    }
}


# Extra strings used by the redesigned interface
TRANSLATIONS["Persian"].update({
    "DNS": "دی ان اس",
    "\n\n⚠️ No DoH address is known for this DNS, so it is not encrypted": "\n\n⚠️ آدرس DoH این دی ان اس مشخص نیست، پس رمزنگاری نمی‌شود",
    "\n\n⚠️ DoH is set for only some of these addresses: {ips}": "\n\n⚠️ DoH فقط برای بعضی از این آدرس‌ها تنظیم شد: {ips}",
    "\n\n🔒 DoH is set, without unencrypted fallback": "\n\n🔒 DoH تنظیم شد (بدون بازگشت به حالت رمزنشده)",
    "🔒 Windows is set to use DoH for the marked servers\n": "🔒 ویندوز برای سرورهای علامت‌دار روی DoH تنظیم شده است\n",
    "It may fall back to unencrypted DNS.\n": "ممکن است به دی ان اس رمزنشده برگردد.\n",
    "not active": "غیرفعال",
    "Smart DNS rules for these sites were removed:\n{sites}": "قانون‌های دی ان اس هوشمند این سایت‌ها حذف شد:\n{sites}",
    "Invalid entries skipped: {count}": "تعداد موارد نامعتبر که نادیده گرفته شد: {count}",
    "A new version is ready": "نسخه‌ی جدید آماده است",
    "What's new": "تازه‌های این نسخه",
    "No release notes.": "توضیحی ثبت نشده است.",
    "Later": "بعداً",
    "Update now": "به‌روزرسانی",
    "Open download page": "رفتن به صفحه‌ی دانلود",
    "Downloading… {percent}%": "در حال دانلود… {percent}٪",
    "Try again": "تلاش دوباره",
    "A DNS change is running. Try again in a moment.": "تغییر DNS در حال انجام است. کمی بعد دوباره تلاش کنید.",
    "General DNS (all other sites)": "دی ان اس عمومی (بقیه‌ی سایت‌ها)",
    "Default (no change)": "پیش‌فرض (بدون تغییر)",
    "Search name or address": "جستجوی نام یا آدرس",
    "Give special sites their own DNS. Everything else uses one general DNS.": "برای سایت‌های خاص DNS جدا بگذارید. بقیه از یک DNS عمومی استفاده می‌کنند.",
    "Special sites": "سایت‌های خاص",
    "Site address, e.g. spotify.com": "آدرس سایت، مثلاً spotify.com",
    "All other sites use": "بقیه‌ی سایت‌ها از این DNS",
    "All DNS servers…": "همه‌ی DNSها…",
    "No special sites yet. Add one above.": "هنوز سایتی اضافه نشده. از بالا اضافه کنید.",
    "Enter a site address like spotify.com": "آدرس سایت را مثل spotify.com وارد کنید",
    "Smart DNS": "دی ان اس هوشمند",
    "Add": "افزودن",
    "Remove": "حذف",
    "Turn on": "روشن کردن",
    "Turn off": "خاموش کردن",
    "Smart mode is on": "حالت هوشمند روشن است",
    "Smart mode is off": "حالت هوشمند خاموش است",
    "Turn off 'Secure DNS' in your browser. A VPN may ignore these rules.": "گزینه Secure DNS مرورگر را خاموش کنید. VPN ممکن است این قانون‌ها را نادیده بگیرد.",
    "Run the program as administrator first.": "ابتدا برنامه را با دسترسی ادمین اجرا کنید.",
    "Turn off Smart DNS first.": "ابتدا دی ان اس هوشمند را خاموش کنید.",
    "Could not detect the network adapter automatically. Choose it with the 'Network Adapter' button.":
        "کارت شبکه خودکار تشخیص داده نشد. آن را از دکمه «کارت شبکه» انتخاب کنید.",
    "Show App": "نمایش برنامه",
    "Exit": "خروج",
    "OK": "تایید",
    "Yes": "بله",
    "No": "خیر",
    "General": "عمومی",
    "Connection": "اتصال",
    "Appearance": "ظاهر برنامه",
    "About": "درباره برنامه",
    "Check for Updates": "بررسی بروزرسانی",
    "Loading...": "در حال بارگذاری...",
    "Network Adapter": "کارت شبکه",
    "Launch automatically when you sign in to Windows": "اجرای خودکار برنامه هنگام ورود به ویندوز",
    "Stay in the system tray; closing or minimizing hides the window there": "آیکون برنامه کنار ساعت می‌ماند و با بستن یا کوچک کردن، پنجره به آنجا می‌رود",
    "Select the categories to scan": "دسته‌هایی که باید اسکن شوند را انتخاب کنید",
    "No custom DNS yet": "هنوز دی ان اس دلخواهی اضافه نشده است",
    "Add your own DNS servers and switch to them with one click.": "دی ان اس‌های خودتان را اضافه کنید و با یک کلیک به آن‌ها متصل شوید.",
    "Fastest": "سریع‌ترین",
    "Click a card to apply that DNS": "برای اعمال هر دی ان اس روی کارت آن کلیک کنید",
    "Use ⋮ on a custom card to edit or delete it": "برای ویرایش یا حذف، دکمه ⋮ روی کارت دلخواه را بزنید",
    "Version": "نسخه",
    "Name": "نام",
    "Back": "بازگشت",
    "Edit DNS:": "ویرایش دی ان اس:",
    "VPN is on: run as administrator to see your real ping.":
        "VPN روشن است: برای دیدن پینگ واقعی برنامه را با دسترسی ادمین اجرا کنید.",
})

# =============================================================================
#  THEME / PALETTES
# =============================================================================
PALETTES = {
    "Dark": dict(
        bg="#0D0F14", sidebar="#11141B", card="#1A1E28", card_hover="#212634",
        input_bg="#10131A", border="#262B38", border_strong="#394056",
        text="#E8EBF2", muted="#98A1B6", faint="#5F687D",
        primary="#6D6FF6", primary_hover="#8284F8", on_primary="#FFFFFF",
        success="#34D399", warning="#FBBF24", error="#F87171",
        cat_Iranian="#F43F5E", cat_Foreign="#A78BFA", cat_Custom="#22D3EE",
        auto="#94A3B8",
    ),
    "Light": dict(
        bg="#F3F4F8", sidebar="#FFFFFF", card="#FFFFFF", card_hover="#F6F7FB",
        input_bg="#F6F7FB", border="#E2E5EE", border_strong="#C8CFDF",
        text="#141824", muted="#5A6479", faint="#98A0B3",
        primary="#4F46E5", primary_hover="#6366F1", on_primary="#FFFFFF",
        success="#059669", warning="#B45309", error="#DC2626",
        cat_Iranian="#E11D48", cat_Foreign="#7C3AED", cat_Custom="#0891B2",
        auto="#64748B",
    ),
}
PAL = dict(PALETTES["Dark"])
THEME_NAME = "Dark"
CATEGORIES = ["Iranian", "Foreign", "Custom"]


def hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def alpha(h, pct):
    r, g, b = hex_rgb(h)
    return f"rgba({r},{g},{b},{pct}%)"


def mix(h1, h2, t):
    a, b = hex_rgb(h1), hex_rgb(h2)
    return QColor(*[int(a[i] + (b[i] - a[i]) * t) for i in range(3)])


def lighten_hex(h, factor=0.15):
    r, g, b = hex_rgb(h)
    return "#{:02x}{:02x}{:02x}".format(*[min(255, int(v + (255 - v) * factor)) for v in (r, g, b)])


def repolish(w):
    w.style().unpolish(w)
    w.style().polish(w)
    w.update()


# =============================================================================
#  VECTOR ICONS  (24x24 stroke icons rendered through QtSvg, DPI aware)
# =============================================================================
ICON_PATHS = {
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.5-4-5.6-4-9s1.4-6.5 4-9z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/>',
    "wifi": '<path d="M2.5 9a15 15 0 0 1 19 0"/><path d="M5.8 12.6a10 10 0 0 1 12.4 0"/><path d="M9.2 16a5 5 0 0 1 5.6 0"/><circle cx="12" cy="19.5" r="1" fill="currentColor"/>',
    "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1.1 1-1.1 1.8"/><circle cx="12" cy="17" r="1" fill="currentColor"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>',
    "refresh": '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "zap": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16v4zM13 7l4 4"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "upload": '<path d="M12 16V4M7 9l5-5 5 5M4 20h16"/>',
    "download": '<path d="M12 4v12M7 11l5 5 5-5M4 20h16"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><circle cx="7" cy="7.5" r="1" fill="currentColor"/><circle cx="7" cy="16.5" r="1" fill="currentColor"/>',
    "play": '<path d="M7 4.5l12 7.5-12 7.5z"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><circle cx="12" cy="7.8" r="1" fill="currentColor"/>',
    "alert": '<path d="M12 3.5L2.5 20h19z"/><path d="M12 10v5"/><circle cx="12" cy="17.6" r="1" fill="currentColor"/>',
    "x-circle": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.8 2.8L16.2 9.5"/>',
    "chevron-down": '<path d="M6 9l6 6 6-6"/>',
    "external": '<path d="M7 17L17 7M9 7h8v8"/>',
    "reset": '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z" fill="currentColor"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "arrow-right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "dot": '<circle cx="12" cy="12" r="4" fill="currentColor"/>',
}
_PIXMAP_CACHE = {}


def make_pixmap(name, color, size=20, stroke=1.9):
    key = (name, color, size, stroke)
    pm = _PIXMAP_CACHE.get(key)
    if pm is not None:
        return pm
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">'
           f'{ICON_PATHS[name].replace("currentColor", color)}</svg>')
    dpr = 2.0
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.fill(Qt.GlobalColor.transparent)
    pm.setDevicePixelRatio(dpr)
    painter = QPainter(pm)
    QSvgRenderer(QByteArray(svg.encode("utf-8"))).render(painter, QRectF(0, 0, size, size))
    painter.end()
    _PIXMAP_CACHE[key] = pm
    return pm


def svg_icon(name, color, size=20):
    return QIcon(make_pixmap(name, color, size))


# Icons that must follow the theme: (weakref(widget), name, colour-key, size)
_ICON_BINDINGS = []


def bind_icon(widget, name, ckey="text", size=18):
    """Sets an icon on a QPushButton / QLabel and re-colours it on theme change."""
    _apply_bound_icon(widget, name, ckey, size)
    _ICON_BINDINGS.append((weakref.ref(widget), name, ckey, size))


def _apply_bound_icon(widget, name, ckey, size):
    color = PAL.get(ckey, ckey)
    if isinstance(widget, QLabel):
        widget.setPixmap(make_pixmap(name, color, size))
    else:
        widget.setIcon(svg_icon(name, color, size))
        widget.setIconSize(QSize(size, size))


def refresh_bound_icons():
    alive = []
    for ref, name, ckey, size in _ICON_BINDINGS:
        w = ref()
        if w is None:
            continue
        try:
            _apply_bound_icon(w, name, ckey, size)
            alive.append((ref, name, ckey, size))
        except RuntimeError:     # C++ object already deleted
            pass
    _ICON_BINDINGS[:] = alive


def make_brand_pixmap(size=64):
    """App logo: gradient rounded square with a globe."""
    dpr = 2.0
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.fill(Qt.GlobalColor.transparent)
    pm.setDevicePixelRatio(dpr)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#F43F5E"))
    grad.setColorAt(1.0, QColor("#7C3AED"))
    p.setBrush(QBrush(grad))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(QRectF(0, 0, size, size), size * 0.27, size * 0.27)
    inner = size * 0.58
    off = (size - inner) / 2
    glyph = make_pixmap("globe", "#FFFFFF", int(inner), 1.8)
    p.drawPixmap(QRectF(off, off, inner, inner), glyph, QRectF(0, 0, glyph.width(), glyph.height()))
    p.end()
    return pm


def make_app_icon():
    icon = QIcon()
    for s in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(make_brand_pixmap(s))
    return icon


# =============================================================================
#  WINDOWS TITLE-BAR THEMING  (dark caption + caption colour on Win 10/11)
# =============================================================================
def apply_titlebar_theme(widget):
    if sys.platform != "win32":
        return
    try:
        hwnd = int(widget.winId())
        dark = ctypes.c_int(1 if THEME_NAME == "Dark" else 0)
        dwm = ctypes.windll.dwmapi
        for attr in (20, 19):   # DWMWA_USE_IMMERSIVE_DARK_MODE (new / old id)
            if dwm.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(dark), ctypes.sizeof(dark)) == 0:
                break
        r, g, b = hex_rgb(PAL["sidebar"])
        caption = ctypes.c_int(r | (g << 8) | (b << 16))
        dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption))   # Win11 caption colour
        r, g, b = hex_rgb(PAL["text"])
        txt = ctypes.c_int(r | (g << 8) | (b << 16))
        dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(txt), ctypes.sizeof(txt))           # Win11 caption text
    except Exception:
        pass


# =============================================================================
#  STYLESHEET
# =============================================================================
_ASSET_DIR = os.path.join(tempfile.gettempdir(), "IranDNSSwitcher_assets")


def _asset(name, color, filename):
    os.makedirs(_ASSET_DIR, exist_ok=True)
    path = os.path.join(_ASSET_DIR, filename)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
           f'{ICON_PATHS[name].replace("currentColor", color)}</svg>')
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
    except OSError:
        pass
    return path.replace("\\", "/")


def build_qss(p, theme):
    chev = _asset("chevron-down", p["muted"], f"chev_{theme}.svg")
    chk = _asset("check", p["text"], f"check_{theme}.svg")
    dot = _asset("dot", p["text"], f"dot_{theme}.svg")
    cat_rules = ""
    for c in CATEGORIES:
        col = p[f"cat_{c}"]
        cat_rules += f"""
        QFrame#DnsCard[cat="{c}"]:hover, QFrame#DnsCard[cat="{c}"]:focus {{ border: 1px solid {col}; }}
        QLabel#CardIcon[cat="{c}"] {{ background: {alpha(col, 16)}; }}
        QPushButton[seg="true"][accent="{c}"]:checked {{ background: {col}; color: #FFFFFF; }}
        """
    tones = {"ok": p["success"], "mid": p["warning"], "slow": p["warning"], "bad": p["error"], "pending": p["faint"]}
    tone_rules = "".join(
        f'QLabel#Badge[tone="{k}"] {{ background: {alpha(v, 15)}; color: {v}; }}\n' for k, v in tones.items())
    kinds = {"info": p["primary"], "question": p["primary"], "warning": p["warning"],
             "error": p["error"], "success": p["success"]}
    kind_rules = "".join(
        f'QLabel#MsgBadge[kind="{k}"] {{ background: {alpha(v, 15)}; }}\n' for k, v in kinds.items())
    dots = {"success": p["success"], "warning": p["warning"], "error": p["error"], "muted": p["faint"]}
    dot_rules = "".join(
        f'QLabel#StatusDot[kind="{k}"] {{ background: {v}; }}\n' for k, v in dots.items())

    return f"""
    QWidget {{ color: {p['text']}; font-size: 13px; }}
    QMainWindow, QDialog {{ background: {p['bg']}; }}
    QLabel {{ background: transparent; }}
    QToolTip {{ background: {p['card']}; color: {p['text']}; border: 1px solid {p['border_strong']};
                padding: 6px 8px; border-radius: 6px; }}

    QFrame#Sidebar {{ background: {p['sidebar']}; }}
    QFrame#VLine {{ background: {p['border']}; border: none; }}
    QFrame#HLine {{ background: {p['border']}; border: none; max-height: 1px; min-height: 1px; }}
    QWidget#Content, QWidget#PageHost, QWidget#GridInner, QWidget#SettingsInner {{ background: transparent; }}
    QScrollArea {{ background: transparent; border: none; }}

    QLabel#H1 {{ font-size: 24px; font-weight: 700; }}
    QLabel#H2 {{ font-size: 15px; font-weight: 700; }}
    QLabel#Brand {{ font-size: 16px; font-weight: 800; }}
    QLabel#Muted {{ color: {p['muted']}; }}
    QLabel#Faint {{ color: {p['faint']}; font-size: 12px; }}
    QLabel#Link {{ color: {p['primary']}; font-weight: 600; }}
    QLabel#Mono {{ font-family: "Cascadia Mono", "Consolas", "Courier New", monospace; font-size: 12px; }}
    QLabel#VerChip {{ background: {alpha(p['primary'], 16)}; color: {p['primary']}; border-radius: 8px;
                      padding: 1px 8px; font-size: 11px; font-weight: 700; }}
    QLabel#SectionLabel {{ color: {p['faint']}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}

    QFrame#Card {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 16px; }}
    QFrame#Row {{ background: transparent; border: none; border-bottom: 1px solid {p['border']}; }}
    QFrame#ResultRow {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 10px; }}
    QFrame#ResultRow[best="true"] {{ border: 1px solid {alpha(p['success'], 55)}; background: {alpha(p['success'], 8)}; }}

    QFrame#DnsCard {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 14px; }}
    QFrame#DnsCard:hover {{ background: {p['card_hover']}; }}
    QLabel#CardTitle {{ font-size: 14px; font-weight: 700; }}
    QLabel#CardIps {{ font-family: "Cascadia Mono", "Consolas", "Courier New", monospace; font-size: 12px;
                      color: {p['muted']}; }}
    QLabel#CardIcon {{ border-radius: 10px; }}
    {cat_rules}
    QLabel#Badge {{ border-radius: 9px; padding: 2px 9px; font-size: 11px; font-weight: 700; }}
    {tone_rules}
    QLabel#MsgBadge {{ border-radius: 23px; }}
    {kind_rules}
    QLabel#V6Chip {{ background: {alpha(p['primary'], 14)}; color: {p['primary']}; border-radius: 6px;
                     padding: 0px 6px; font-size: 10px; font-weight: 700; }}

    QFrame#StatusBar {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 14px; }}
    QLabel#StatusDot {{ border-radius: 5px; min-width: 10px; max-width: 10px; min-height: 10px; max-height: 10px; }}
    {dot_rules}

    QPushButton {{ background: transparent; border: none; border-radius: 10px; padding: 0 12px;
                   min-height: 38px; font-weight: 600; }}
    QPushButton:disabled {{ color: {p['faint']}; }}
    QPushButton[variant="primary"] {{ background: {p['primary']}; color: {p['on_primary']}; }}
    QPushButton[variant="primary"]:hover {{ background: {p['primary_hover']}; }}
    QPushButton[variant="primary"]:disabled {{ background: {p['border']}; color: {p['faint']}; }}
    QPushButton[variant="success"] {{ background: {p['success']}; color: #0B1410; }}
    QPushButton[variant="success"]:hover {{ background: {lighten_hex(p['success'], 0.18)}; }}
    QPushButton[variant="success"]:disabled {{ background: {p['border']}; color: {p['faint']}; }}
    QPushButton[variant="danger"] {{ background: {p['error']}; color: #FFFFFF; }}
    QPushButton[variant="danger"]:hover {{ background: {lighten_hex(p['error'], 0.18)}; }}
    QPushButton[variant="danger"]:disabled {{ background: {p['border']}; color: {p['faint']}; }}
    QPushButton[variant="soft"] {{ background: {p['card']}; border: 1px solid {p['border']}; }}
    QPushButton[variant="soft"]:hover {{ background: {p['card_hover']}; border: 1px solid {p['border_strong']}; }}
    QPushButton[variant="soft"]:pressed {{ background: {p['input_bg']}; }}
    QPushButton[variant="soft"]:disabled {{ color: {p['faint']}; }}
    QPushButton[variant="ghost"] {{ color: {p['muted']}; }}
    QPushButton[variant="ghost"]:hover {{ background: {p['card']}; color: {p['text']}; }}

    QPushButton[nav="true"] {{ background: transparent; border-radius: 12px; padding: 0; text-align: left; }}
    QPushButton[nav="true"]:hover {{ background: {p['card']}; }}
    QPushButton[nav="true"]:checked {{ background: {alpha(p['primary'], 16)}; }}
    QPushButton[nav="true"] QLabel {{ color: {p['muted']}; font-weight: 600; }}
    QPushButton[nav="true"]:hover QLabel {{ color: {p['text']}; }}
    QPushButton[nav="true"]:checked QLabel {{ color: {p['text']}; }}

    QFrame#Seg {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 13px; }}
    QPushButton[seg="true"] {{ background: transparent; border-radius: 9px; padding: 0 18px; min-height: 32px;
                               color: {p['muted']}; }}
    QPushButton[seg="true"]:hover {{ color: {p['text']}; }}
    QPushButton[seg="true"]:checked {{ background: {p['primary']}; color: #FFFFFF; }}

    QPushButton[chip="true"] {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 17px;
                                padding: 0 14px; min-height: 32px; color: {p['muted']}; }}
    QPushButton[chip="true"]:hover {{ border: 1px solid {p['border_strong']}; color: {p['text']}; }}
    QPushButton[chip="true"]:checked {{ background: {alpha(p['primary'], 16)}; border: 1px solid {p['primary']};
                                        color: {p['text']}; }}
    QPushButton#AdapterChip {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 17px;
                               padding: 0 14px; min-height: 34px; color: {p['muted']}; font-weight: 600; }}
    QPushButton#AdapterChip:hover {{ border: 1px solid {p['border_strong']}; color: {p['text']}; }}

    QLineEdit {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 10px;
                 padding: 0 12px; min-height: 40px; selection-background-color: {p['primary']};
                 selection-color: #FFFFFF; }}
    QLineEdit:hover {{ border: 1px solid {p['border_strong']}; }}
    QLineEdit:focus {{ border: 1px solid {p['primary']}; }}
    QLineEdit[invalid="true"] {{ border: 1px solid {p['error']}; }}

    QComboBox {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 10px;
                 padding: 0 12px; min-height: 40px; }}
    QComboBox:hover {{ border: 1px solid {p['border_strong']}; }}
    QComboBox:disabled {{ color: {p['faint']}; }}
    QComboBox::drop-down {{ border: none; width: 30px; }}
    QComboBox::down-arrow {{ image: url("{chev}"); width: 14px; height: 14px; }}
    QComboBox QAbstractItemView {{ background: {p['card']}; border: 1px solid {p['border_strong']};
                                   selection-background-color: {alpha(p['primary'], 25)};
                                   selection-color: {p['text']}; outline: 0; padding: 4px; }}

    QPlainTextEdit {{ background: {p['input_bg']}; border: 1px solid {p['border']}; border-radius: 12px;
                      padding: 10px; font-family: "Cascadia Mono", "Consolas", "Courier New", monospace;
                      font-size: 12px; selection-background-color: {p['primary']}; selection-color: #FFFFFF; }}

    QProgressBar {{ background: {p['border']}; border: none; border-radius: 3px; max-height: 6px; min-height: 6px;
                    text-align: center; color: transparent; }}
    QProgressBar::chunk {{ background: {p['primary']}; border-radius: 3px; }}

    QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {p['border_strong']}; border-radius: 4px; min-height: 36px; margin: 0 2px; }}
    QScrollBar::handle:vertical:hover {{ background: {p['faint']}; }}
    QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 2px; }}
    QScrollBar::handle:horizontal {{ background: {p['border_strong']}; border-radius: 4px; min-width: 36px; margin: 2px 0; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

    QMenu {{ background: {p['card']}; border: 1px solid {p['border_strong']}; border-radius: 12px; padding: 6px; }}
    QMenu::item {{ padding: 9px 30px 9px 14px; border-radius: 8px; margin: 1px 0; }}
    QMenu::item:selected {{ background: {alpha(p['primary'], 18)}; }}
    QMenu::item:disabled {{ color: {p['faint']}; }}
    QMenu::separator {{ height: 1px; background: {p['border']}; margin: 6px 8px; }}
    QMenu::indicator {{ width: 14px; height: 14px; margin-left: 6px; }}
    QMenu::indicator:exclusive:checked {{ image: url("{dot}"); }}
    QMenu::indicator:non-exclusive:checked {{ image: url("{chk}"); }}
    """


# =============================================================================
#  CUSTOM WIDGETS
# =============================================================================
class ElidedLabel(QLabel):
    """Single-line label that elides with … instead of forcing the layout wider."""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(10)
        self._full = text

    def setText(self, text):
        self._full = text
        self.setToolTip(text)
        super().setText(text)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setPen(self.palette().color(self.foregroundRole()))
        p.setFont(self.font())
        elided = self.fontMetrics().elidedText(self._full, Qt.TextElideMode.ElideRight, self.width())
        align = Qt.AlignmentFlag.AlignVCenter | (
            Qt.AlignmentFlag.AlignRight if self.isRightToLeft() else Qt.AlignmentFlag.AlignLeft)
        p.drawText(self.rect(), int(align), elided)


class ToggleSwitch(QAbstractButton):
    """iOS-style animated switch."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(46, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._offset = 0.0
        self._anim = QPropertyAnimation(self, b"offset", self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate)

    def _get_offset(self):
        return self._offset

    def _set_offset(self, v):
        self._offset = v
        self.update()

    offset = pyqtProperty(float, _get_offset, _set_offset)

    def _animate(self, checked):
        self._anim.stop()
        self._anim.setStartValue(self._offset)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def set_checked_silent(self, checked):
        self.blockSignals(True)
        self.setChecked(checked)
        self.blockSignals(False)
        self._anim.stop()
        self._offset = 1.0 if checked else 0.0
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        track = mix(PAL["border_strong"], PAL["primary"], self._offset)
        if not self.isEnabled():
            track.setAlpha(110)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        knob = h - 8
        t = (1.0 - self._offset) if self.isRightToLeft() else self._offset
        x = 4 + t * (w - knob - 8)
        p.setBrush(QColor("#FFFFFF"))
        p.drawEllipse(QRectF(x, 4, knob, knob))
        if self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(PAL["primary"]), 1.5))
            p.drawRoundedRect(QRectF(0.75, 0.75, w - 1.5, h - 1.5), h / 2, h / 2)


class Segmented(QFrame):
    """Pill-shaped segmented control. `changed(key)` fires only on user clicks."""
    changed = pyqtSignal(str)

    def __init__(self, items, per_item_accent=False, parent=None):
        super().__init__(parent)
        self.setObjectName("Seg")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(4)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons = {}
        for key, text in items:
            b = QPushButton(text)
            b.setCheckable(True)
            b.setProperty("seg", True)
            if per_item_accent:
                b.setProperty("accent", key)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.group.addButton(b)
            lay.addWidget(b)
            self.buttons[key] = b
            b.clicked.connect(lambda _=False, k=key: self.changed.emit(k))

    def set_current(self, key):
        b = self.buttons.get(key)
        if b:
            b.setChecked(True)

    def set_texts(self, mapping):
        for k, t in mapping.items():
            if k in self.buttons:
                self.buttons[k].setText(t)


def make_chip(text, checked=False):
    b = QPushButton(text)
    b.setCheckable(True)
    b.setChecked(checked)
    b.setProperty("chip", True)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def sync(c):
        b.setIcon(svg_icon("check", PAL["primary"], 16) if c else QIcon())
        b.setIconSize(QSize(16, 16))
    b.toggled.connect(sync)
    sync(checked)
    return b


def make_button(text, variant="soft", icon=None, ckey=None, size=18, height=None):
    b = QPushButton(text)
    b.setProperty("variant", variant)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if icon:
        default_key = {"primary": "on_primary", "danger": "on_primary", "success": "bg"}.get(variant, "text")
        bind_icon(b, icon, ckey or default_key, size)
    if height:
        b.setFixedHeight(height)
    return b


class NavButton(QPushButton):
    """Sidebar entry: icon + label inside a button, mirrors automatically in RTL."""
    _all = weakref.WeakSet()

    def __init__(self, icon_name, text, checkable=False, mini=False):
        super().__init__()
        self.setProperty("nav", True)
        self.setCheckable(checkable)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(38 if mini else 44)
        self.icon_name = icon_name
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 0, 14, 0)
        lay.setSpacing(12)
        self.icon_lbl = QLabel()
        self.icon_lbl.setFixedSize(20, 20)
        self.icon_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.text_lbl = QLabel(text)
        self.text_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        if mini:
            self.text_lbl.setStyleSheet("font-size: 12px;")
        lay.addWidget(self.icon_lbl)
        lay.addWidget(self.text_lbl, 1)
        self.toggled.connect(lambda _: self.refresh_icon())
        NavButton._all.add(self)
        self.refresh_icon()

    def setText(self, text):
        self.text_lbl.setText(text)

    def refresh_icon(self):
        key = "text" if self.isChecked() else "muted"
        self.icon_lbl.setPixmap(make_pixmap(self.icon_name, PAL[key], 20))

    @classmethod
    def refresh_all(cls):
        for b in list(cls._all):
            try:
                b.refresh_icon()
            except RuntimeError:
                pass


class DnsCard(QFrame):
    """One DNS provider: name, live latency badge and IP addresses."""
    clicked = pyqtSignal()
    context_requested = pyqtSignal(QPoint)
    favorite_clicked = pyqtSignal()

    def __init__(self, category, name, primary, secondary, has_ipv6=False, favorite=False):
        super().__init__()
        self.setObjectName("DnsCard")
        self.setProperty("cat", category)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumHeight(98)

        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 12)
        root.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(10)
        self.icon = QLabel()
        self.icon.setObjectName("CardIcon")
        self.icon.setProperty("cat", category)
        self.icon.setFixedSize(34, 34)
        self.icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bind_icon(self.icon, "server", f"cat_{category}", 18)
        self.title = ElidedLabel(name)
        self.title.setObjectName("CardTitle")
        self.badge = QLabel("···")
        self.badge.setObjectName("Badge")
        self.badge.setProperty("tone", "pending")
        self.badge.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        top.addWidget(self.icon)
        top.addWidget(self.title, 1)
        top.addWidget(self.badge)
        self.star = QPushButton()
        self.star.setFocusPolicy(Qt.FocusPolicy.TabFocus)   # a mouse click must not move focus
        self.star.setCursor(Qt.CursorShape.PointingHandCursor)
        self.star.setFixedSize(26, 26)
        self.set_favorite(favorite)
        self.star.clicked.connect(lambda _=False: self.favorite_clicked.emit())
        more = QPushButton("⋮")
        more.setCursor(Qt.CursorShape.PointingHandCursor)
        more.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        more.setFixedSize(26, 26)
        more.setStyleSheet(
            "QPushButton { background: transparent; border: none; border-radius: 13px; padding: 0; "
            f"font-size: 20px; font-weight: bold; color: {PAL['muted']}; }}"
            "QPushButton:hover { background: rgba(128,128,128,60); }")
        more.clicked.connect(lambda _=False: self.context_requested.emit(
            more.mapToGlobal(QPoint(0, more.height()))))
        root.addLayout(top)

        bottom = QHBoxLayout()
        bottom.setSpacing(8)
        text = primary + (f"\n{secondary}" if secondary else "")
        self.ips = QLabel(text)
        self.ips.setObjectName("CardIps")
        self.ips.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.ips.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        bottom.addWidget(self.ips, 1)
        if has_ipv6:
            chip = QLabel("IPv6")
            chip.setObjectName("V6Chip")
            chip.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            bottom.addWidget(chip, 0, Qt.AlignmentFlag.AlignBottom)
        # card actions live in the bottom corner, away from the name and ping
        bottom.addWidget(self.star, 0, Qt.AlignmentFlag.AlignBottom)
        bottom.addWidget(more, 0, Qt.AlignmentFlag.AlignBottom)
        root.addLayout(bottom)

        for w in (self.icon, self.title, self.badge, self.ips):
            w.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def set_favorite(self, favorite):
        self.star.setText("★" if favorite else "☆")
        self.star.setStyleSheet(
            "QPushButton { background: transparent; border: none; padding: 0; font-size: 18px; "
            f"color: {PAL['warning'] if favorite else PAL['muted']}; }}")

    def set_ping(self, text):
        tone = "bad"
        m = re.match(r"\s*~?(\d+)\s*ms", text)
        if m:
            v = int(m.group(1))
            tone = "ok" if v < 80 else "mid" if v < 200 else "slow"
        elif text.strip() in ("...", "···"):
            tone = "pending"
        self.badge.setText(text)
        self.badge.setProperty("tone", tone)
        repolish(self.badge)
        self.badge.adjustSize()
        self.badge.updateGeometry()
        self.layout().invalidate()

    def mouseReleaseEvent(self, e):
        if self.rect().contains(e.position().toPoint()):
            if e.button() == Qt.MouseButton.LeftButton:
                self.clicked.emit()
            elif e.button() == Qt.MouseButton.RightButton:
                self.context_requested.emit(e.globalPosition().toPoint())
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.clicked.emit()
        else:
            super().keyPressEvent(e)


class CardGrid(QScrollArea):
    """Scrollable responsive grid – column count follows the available width."""
    def __init__(self, min_card_width=236, spacing=12):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.inner = QWidget()
        self.inner.setObjectName("GridInner")
        self.grid = QGridLayout(self.inner)
        self.grid.setContentsMargins(0, 0, 4, 8)
        self.grid.setSpacing(spacing)
        self.setWidget(self.inner)
        self.items = []
        self.cols = 0
        self.min_card_width = min_card_width
        self.spacing = spacing
        self._empty = None

    def clear(self):
        while self.grid.count():
            self.grid.takeAt(0)
        for w in self.items:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.items = []
        if self._empty is not None:
            self._empty.setParent(None)
            self._empty.deleteLater()
            self._empty = None
        for c in range(12):
            self.grid.setColumnStretch(c, 0)
        for r in range(200):
            self.grid.setRowStretch(r, 0)
        self.cols = 0

    def set_items(self, widgets):
        self.clear()
        self.items = list(widgets)
        self.relayout(force=True)

    def reorder(self, widgets):
        """Re-arranges the existing cards without recreating them."""
        self.items = list(widgets)
        self.relayout(force=True)

    def set_empty(self, widget):
        self.clear()
        self._empty = widget
        self.grid.addWidget(widget, 0, 0)
        self.grid.setRowStretch(1, 1)
        self.grid.setColumnStretch(0, 1)

    def relayout(self, force=False):
        if not self.items:
            return
        width = self.viewport().width()
        cols = max(1, (width + self.spacing) // (self.min_card_width + self.spacing))
        if cols == self.cols and not force:
            return
        while self.grid.count():
            self.grid.takeAt(0)
        for r in range(200):
            self.grid.setRowStretch(r, 0)
        for i, w in enumerate(self.items):
            self.grid.addWidget(w, i // cols, i % cols)
            w.show()
        for c in range(12):
            self.grid.setColumnStretch(c, 1 if c < cols else 0)
        self.grid.setRowStretch((len(self.items) - 1) // cols + 1, 1)
        self.cols = cols

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.relayout()


class SmartLineEdit(QLineEdit):
    """Line edit with a translated Cut / Copy / Paste context menu."""
    def __init__(self, tr, placeholder="", parent=None):
        super().__init__(parent)
        self._tr = tr
        self.setPlaceholderText(placeholder)
        self.setClearButtonEnabled(False)

    def contextMenuEvent(self, event):
        menu = styled_menu(self)
        for label, fn, enabled in (
            (self._tr("Cut"), self.cut, self.hasSelectedText() and not self.isReadOnly()),
            (self._tr("Copy"), self.copy, self.hasSelectedText()),
            (self._tr("Paste"), self.paste, not self.isReadOnly()),
        ):
            act = menu.addAction(label)
            act.setEnabled(enabled)
            act.triggered.connect(fn)
        menu.exec(event.globalPos())


def styled_menu(parent=None):
    """QMenu with rounded, translucent chrome that matches the theme."""
    m = QMenu(parent)
    m.setWindowFlags(m.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
    m.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    return m


# =============================================================================
#  DIALOGS
# =============================================================================
class AppDialog(QDialog):
    def __init__(self, parent, title):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

    def showEvent(self, e):
        super().showEvent(e)
        apply_titlebar_theme(self)


class AppPage(QWidget):
    """An in-window page (replaces the old separate windows)."""
    finished = pyqtSignal()

    def __init__(self, app):
        super().__init__()
        self.app = app
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(12)
        rtl = app.language == "Persian"
        back = make_button(app.tr("Back"), "soft", "arrow-right" if rtl else "arrow-left", size=16)
        back.clicked.connect(lambda: self.close())
        outer.addWidget(back, 0, Qt.AlignmentFlag.AlignLeft)
        self.body = QWidget()
        outer.addWidget(self.body, 1)

    def show(self, nav=None):
        self.app.open_page(self, nav)

    def close(self):
        self.app.close_page(self)


class MessageDialog(AppDialog):
    ICONS = {"info": ("info", "primary"), "question": ("help", "primary"), "warning": ("alert", "warning"),
             "error": ("x-circle", "error"), "success": ("check-circle", "success")}

    def __init__(self, app, kind, title, text, parent=None, ask=False):
        super().__init__(parent, title)
        self.setFixedWidth(480)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 24, 26, 20)
        root.setSpacing(20)

        row = QHBoxLayout()
        row.setSpacing(16)
        badge = QLabel()
        badge.setObjectName("MsgBadge")
        badge.setProperty("kind", kind)
        badge.setFixedSize(46, 46)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_name, ckey = self.ICONS.get(kind, self.ICONS["info"])
        badge.setPixmap(make_pixmap(icon_name, PAL[ckey], 24))
        row.addWidget(badge, 0, Qt.AlignmentFlag.AlignTop)

        col = QVBoxLayout()
        col.setSpacing(6)
        t = QLabel(title)
        t.setObjectName("H2")
        t.setWordWrap(True)
        body = QLabel(text)
        body.setObjectName("Muted")
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        col.addWidget(t)
        col.addWidget(body)
        row.addLayout(col, 1)
        root.addLayout(row)

        btns = QHBoxLayout()
        btns.setSpacing(10)
        btns.addStretch(1)
        if ask:
            no = make_button(app.tr("No"), "soft")
            no.setMinimumWidth(96)
            no.clicked.connect(self.reject)
            yes = make_button(app.tr("Yes"), "primary")
            yes.setMinimumWidth(96)
            yes.setDefault(True)
            yes.clicked.connect(self.accept)
            btns.addWidget(no)
            btns.addWidget(yes)
        else:
            ok = make_button(app.tr("OK"), "primary")
            ok.setMinimumWidth(110)
            ok.setDefault(True)
            ok.clicked.connect(self.accept)
            btns.addWidget(ok)
        root.addLayout(btns)


# =============================================================================
#  DNS DATA  (original lists, unchanged)
# =============================================================================
# --- Known DoH Templates ---
KNOWN_DOH = {
    "8.8.8.8": "https://dns.google/dns-query",
    "8.8.4.4": "https://dns.google/dns-query",
    "2001:4860:4860::8888": "https://dns.google/dns-query",
    "2001:4860:4860::8844": "https://dns.google/dns-query",
    "1.1.1.1": "https://cloudflare-dns.com/dns-query",
    "1.0.0.1": "https://cloudflare-dns.com/dns-query",
    "2606:4700:4700::1111": "https://cloudflare-dns.com/dns-query",
    "2606:4700:4700::1001": "https://cloudflare-dns.com/dns-query",
    "208.67.222.222": "https://doh.opendns.com/dns-query",
    "208.67.220.220": "https://doh.opendns.com/dns-query",
    "2620:119:35::35": "https://doh.opendns.com/dns-query",
    "2620:119:53::53": "https://doh.opendns.com/dns-query",
    "9.9.9.9": "https://dns.quad9.net/dns-query",
    "149.112.112.112": "https://dns.quad9.net/dns-query",
    "2620:fe::fe": "https://dns.quad9.net/dns-query",
    "2620:fe::9": "https://dns.quad9.net/dns-query",
    "76.76.2.0": "https://freedns.controld.com/p0",
    "76.76.10.0": "https://freedns.controld.com/p0",
    "2606:1a40::": "https://freedns.controld.com/p0",
    "2606:1a40:1::": "https://freedns.controld.com/p0",
    "10.202.10.202": "https://dns.403.online/dns-query",
    "10.202.10.102": "https://dns.403.online/dns-query",
    "78.157.42.100": "https://dns.electro.team/dns-query",
    "78.157.42.101": "https://dns.electro.team/dns-query",
}


DEFAULT_DNS_SERVERS = {
    "Iranian": {
        "Shecan": ["178.22.122.100", "185.51.200.2"],
        "Radar": ["10.202.10.10", "10.202.10.11"],
        "Electro": ["78.157.42.100", "78.157.42.101"],
        "Begzar": ["185.55.225.25", "185.55.226.26"],
        "403": ["10.202.10.202", "10.202.10.102"],
        "Shatel": ["85.15.1.14", "85.15.1.15"],
        "Shelter": ["78.157.60.6", "78.157.60.242"],
        "Beshkan": ["181.41.194.177", "181.41.194.186"],
        "Shecan 2": ["178.22.122.101", "185.51.200.1"],
        "Begzar 2": ["185.55.224.24", ""],
        "Shelter 2": ["91.92.250.185", "91.92.244.233"],
        "Hamrah Aval": ["208.67.220.200", "208.67.222.222"],
        "Rightel": ["91.239.100.100", "89.223.43.71"],
        "NobarCloud": ["78.110.120.220", "78.110.120.200"],
        "DynX": ["193.24.103.1", "193.24.103.2"],
        "Bertina": ["193.186.32.32", ""],
        "Hostiran": ["172.29.0.100", "172.29.2.100"],
        "Vanilla": ["10.139.177.21", "10.139.177.22"],
    },
    "Foreign": {
        "Google": ["8.8.8.8", "8.8.4.4", "2001:4860:4860::8888", "2001:4860:4860::8844"],
        "Cloudflare": ["1.1.1.1", "1.0.0.1", "2606:4700:4700::1111", "2606:4700:4700::1001"],
        "OpenDNS": ["208.67.222.222", "208.67.220.220", "2620:119:35::35", "2620:119:53::53"],
        "Comodo": ["8.26.56.26", "8.20.247.20"],
        "Quad9": ["9.9.9.9", "149.112.112.112", "2620:fe::fe", "2620:fe::9"],
        "AlternateDNS": ["76.76.19.19", "76.223.122.150", "2602:fcbc::ad", "2602:fcbc:2::ad"],
        "Control D": ["76.76.2.0", "76.76.10.0", "2606:1a40::", "2606:1a40:1::"],
        "Yandex": ["77.88.8.8", "77.88.8.1", "2a02:6b8::feed:0ff", "2a02:6b8:0:1::feed:0ff"],
        "Cisco": ["208.67.222.222", "208.67.222.20"],
        "Verisign": ["64.6.64.6", "64.6.65.6"],
        "Hurricane Electric": ["74.82.42.42", ""],
        "AdGuard": ["94.140.14.14", "94.140.15.15", "2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff"],
        "Cloudflare Family": ["1.1.1.3", "1.0.0.3", "2606:4700:4700::1113", "2606:4700:4700::1003"],
        "CleanBrowsing Family": ["185.228.168.168", "185.228.169.168", "2a0d:2a00:1::", "2a0d:2a00:2::"],
        "DNS.SB": ["185.222.222.222", "45.11.45.11"],
    },
    "Custom": {}
}


def clean_ip(text, version):
    """Returns the normalised address, "" if empty; raises ValueError for anything else."""
    text = str(text or "").strip()
    if not text:
        return ""
    address = ipaddress.ip_address(text)
    if address.version != version or "%" in text:     # a zone id can carry any text
        raise ValueError(repr(text))
    return str(address)


def clean_dns_entry(ips):
    """A saved or imported entry as clean addresses; raises ValueError if it cannot be used."""
    if not isinstance(ips, list) or not 1 <= len(ips) <= 4 or not all(isinstance(ip, str) for ip in ips):
        raise ValueError("expected a list of 1 to 4 addresses")
    cleaned = [clean_ip(ip, 4 if i < 2 else 6) for i, ip in enumerate(ips)]
    cleaned = ["" if ip in ("0.0.0.0", "::") else ip for ip in cleaned]
    if not cleaned[0] and not (len(cleaned) > 2 and cleaned[2]):
        raise ValueError("no primary address")
    return cleaned


def run_cmd(cmd, timeout=None, encoding="oem", shell=True):
    """subprocess.run wrapper: captures output and never flashes a console window."""
    kwargs = dict(shell=shell, capture_output=True, text=True, encoding=encoding, errors="ignore")
    if timeout:
        kwargs["timeout"] = timeout
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    if flags:
        kwargs["creationflags"] = flags
    return subprocess.run(cmd, **kwargs)


def write_json_atomic(path, data, **dump_kwargs):
    """Writes to a temp file first, then swaps it in, so the old file survives a crash."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, **dump_kwargs)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def clean_dns_lists(iranian, foreign):
    """Fixes bad entries that may still come from an old cache or the GitHub list."""
    if iranian.get("Irancell", [""])[0] == "74.82.42.42":      # it is Hurricane Electric
        del iranian["Irancell"]
        foreign["Hurricane Electric"] = ["74.82.42.42", ""]
    for dns_list in (iranian, foreign):
        for ips in dns_list.values():
            ips[:] = ["" if ip in ("0.0.0.0", "::") else ip for ip in ips]
            if len(ips) > 1 and not ips[0]:
                ips[0], ips[1] = ips[1], ""


def run_powershell(script, timeout=15):
    """Runs a PowerShell script; its output does not depend on the Windows language."""
    script = "$ErrorActionPreference='Stop';[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + script
    result = run_cmd(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                     timeout=timeout, encoding="utf-8", shell=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"PowerShell exit code {result.returncode}")
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


# DoH servers Windows ships with: they are only switched back off, never removed
WINDOWS_DOH = {"8.8.8.8", "8.8.4.4", "1.1.1.1", "1.0.0.1", "9.9.9.9", "149.112.112.112",
               "2001:4860:4860::8888", "2001:4860:4860::8844", "2606:4700:4700::1111",
               "2606:4700:4700::1001", "2620:fe::fe", "2620:fe::9"}


def doh_enable_script(ips):
    """Encrypted only for these addresses. They must all be keys of KNOWN_DOH."""
    return "".join(
        f"$c=if(Get-DnsClientDohServerAddress -ServerAddress '{ip}' -ErrorAction SilentlyContinue)"
        "{'Set-DnsClientDohServerAddress'}else{'Add-DnsClientDohServerAddress'};"
        f"& $c -ServerAddress '{ip}' -DohTemplate '{KNOWN_DOH[ip]}' -AutoUpgrade $true "
        "-AllowFallbackToUdp $false | Out-Null;" for ip in ips)


def doh_release_script():
    """Undoes the entries that look exactly like ours (our template, encrypted only)."""
    script = ""
    for ip, template in KNOWN_DOH.items():
        undo = (f"Set-DnsClientDohServerAddress -ServerAddress '{ip}' -AutoUpgrade $false | Out-Null"
                if ip in WINDOWS_DOH else f"Remove-DnsClientDohServerAddress -ServerAddress '{ip}'")
        script += (f"$e=Get-DnsClientDohServerAddress -ServerAddress '{ip}' -ErrorAction SilentlyContinue;"
                   f"if($e -and $e.AutoUpgrade -and -not $e.AllowFallbackToUdp -and $e.DohTemplate -eq '{template}')"
                   "{" + undo + "};")
    return script + "exit 0"


# Physical adapter (or Hyper-V external switch) that holds the best default route.
# VPN adapters are virtual, so they are never picked.
ACTIVE_ADAPTER_SCRIPT = (
    "$up=@(Get-NetAdapter | Where-Object {$_.Status -eq 'Up' -and ($_.HardwareInterface -or "
    "$_.InterfaceDescription -like 'Hyper-V Virtual Ethernet*')});"
    "$routes=@(Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | "
    "Where-Object {$up.ifIndex -contains $_.ifIndex} | Sort-Object {$_.RouteMetric + "
    "(Get-NetIPInterface -InterfaceIndex $_.ifIndex -AddressFamily IPv4).InterfaceMetric});"
    "if($routes.Count){($up | Where-Object {$_.ifIndex -eq $routes[0].ifIndex}).Name}"
)


def parse_interface_table(output):
    """Adapter names from 'netsh interface ipv4 show interfaces' (index 1 is loopback)."""
    rows = re.findall(r"^\s*(\d+)\s+\d+\s+\d+\s+.+?\s{2,}(\S.*?)\s*$", output, re.MULTILINE)
    return sorted((name for index, name in rows if index != "1"), key=str.lower)


class TextShim:
    """Gives the scanner thread a tiny text-box API (insert/see) on top of the dialog."""
    def __init__(self, dialog):
        self.dialog = dialog

    def insert(self, where, text):
        self.dialog.append_result(text)

    def see(self, where):
        self.dialog.scroll_to_end()


# =============================================================================
#  MAIN WINDOW
# =============================================================================
# ---------------------------------------------------------------- in-app guide
HELP_HTML = {
"Persian": """<h3>۱. شروع کار</h3><ul><li>برنامه پرتابل است و نصب نمی‌خواهد.</li><li>تغییر DNS به دسترسی ادمین نیاز دارد. برای درخواست خودکار آن در هر اجرا، در تنظیمات «همیشه با دسترسی ادمین اجرا شود» را روشن کنید.</li><li>از دکمه کارت شبکه (با آیکن Wi-Fi) در بالای صفحه DNS، شبکه را ببینید. حالت خودکار معمولاً کافی است؛ اگر درست تشخیص نداد (مثلاً با VPN روشن)، Wi-Fi یا Ethernet را دستی انتخاب کنید.</li></ul>
<h3>۲. اتصال به DNS</h3><ul><li>دسته‌ها: <b>ایرانی</b>، <b>خارجی</b> و <b>دلخواه</b>.</li><li>با ستاره (☆) روی هر کارت آن را به علاقه‌مندی‌ها اضافه کنید تا بالای لیست بماند.</li><li>روی کارت هر DNS کلیک کنید تا روی شبکه انتخاب‌شده اعمال شود و کش DNS پاک شود.</li><li>برای بازگشت به تنظیمات خودکار (DHCP) دکمه <b>دی ان اس پیش‌فرض</b> کنار دسته‌بندی‌ها را بزنید.</li></ul>
<h3>۳. پینگ</h3><ul><li>عدد روی هر کارت، پینگ سرور است (علامت ~ یعنی زمان تقریبی پاسخ DNS) و هر ۶۰ ثانیه تازه می‌شود.</li><li><b>Timeout</b> یعنی سرور به پینگ پاسخ نداده است.</li><li>با VPN روشن، نتیجه پینگ قابل اعتماد نیست.</li></ul>
<h3>۴. دکمه‌های بالای صفحه (بالای کارت‌ها)</h3><ul><li><b>نمایش دی ان اس فعلی:</b> نام و آدرس DNS تنظیم‌شده روی سیستم.</li><li><b>پینگ دی ان اس فعلی:</b> پینگ لحظه‌ای همان DNS.</li><li><b>پینگ تمام دی ان اس ها:</b> همه را تست و بر اساس سرعت مرتب می‌کند و می‌توانید به سریع‌ترین وصل شوید.</li><li><b>افزودن دی ان اس دلخواه:</b> نام و دست‌کم یک آدرس اصلی (IPv4 یا IPv6) لازم است؛ آدرس دوم اختیاری است. فیلدهای IPv6 با دکمه «آدرس‌های IPv6» باز می‌شوند.</li></ul>
<h3>۵. DNS دلخواه و پشتیبان</h3><ul><li>برای ویرایش یا حذف، دکمه ⋮ هر کارت را بزنید. «به‌روزرسانی لیست DNS» لیست ایرانی و خارجی را برمی‌گرداند.</li><li>در پنجره افزودن، بخش «پشتیبان‌گیری» را باز کنید؛ با <b>خروجی JSON</b> از لیست خود پشتیبان بگیرید و با <b>ورودی JSON</b> آن را برگردانید.</li></ul>
<h3>۶. اسکنر آدرس (URL)</h3><ul><li>از نوار کناری «اسکنر آدرس (URL)» را باز کنید، آدرس سایت تحریم‌شده (یا یک IP برای تست پینگ و پورت) را وارد کنید و دسته‌های مورد نظر را انتخاب کنید.</li><li>اسکن را شروع کنید؛ DNSهای موفق به ترتیب کمترین پینگ نمایش داده می‌شوند؛ یکی را انتخاب و وصل شوید. اگر جواب، صفحه فیلترینگ باشد «فیلتر است» نوشته می‌شود.</li><li>با «ذخیره سایت» آدرس‌های پرکاربرد را نگه دارید و با یک کلیک دوباره اسکن کنید؛ برای حذف راست‌کلیک کنید.</li><li>نتیجه به شبکه و وضعیت سایت در همان لحظه بستگی دارد.</li></ul>
<h3>۷. تنظیمات</h3><ul><li><b>اجرا هنگام روشن شدن ویندوز:</b> برنامه با ورود به ویندوز اجرا می‌شود (ممکن است تأیید ادمین بخواهد).</li><li><b>سینی سیستم (Tray):</b> با بستن پنجره، برنامه کنار ساعت می‌ماند. با راست‌کلیک می‌توانید سریع DNS را عوض کنید (علاقه‌مندی‌ها، موارد اخیر و پیش‌فرض) یا با Exit کامل خارج شوید.</li><li><b>IPv6:</b> آدرس IPv6 سرویس را هم تنظیم می‌کند. اگر سرویس IPv6 نداشته باشد، IPv6 DNS مسدود می‌شود تا DNS اینترنت‌دهنده نشت نکند.</li><li><b>DoH (ویندوز ۱۱ به بالا):</b> درخواست‌های DNS را رمزنگاری می‌کند. فقط برای سرویس‌هایی کار می‌کند که آدرس DoH آن‌ها مشخص است و بازگشت به حالت رمزنشده ندارد؛ اگر سایتی باز نشد، DoH را خاموش کنید.</li><li>پس از تغییر IPv6 یا DoH، دوباره روی DNS کلیک کنید تا اعمال شود.</li><li><b>ظاهر و زبان:</b> تم تیره یا روشن، زبان فارسی یا انگلیسی.</li></ul>
<h3>۸. نوار کناری</h3><ul><li><b>لاگ:</b> گزارش فعالیت‌ها، با امکان کپی.</li><li><b>بروزرسانی لیست:</b> لیست ایرانی و خارجی را از گیت‌هاب می‌گیرد؛ DNSهای دلخواه شما حفظ می‌شوند.</li><li><b>بررسی بروزرسانی</b> (در تنظیمات): نسخه جدید برنامه را بررسی می‌کند.</li></ul>
<h3>۹. رفع مشکل</h3><ul><li>اگر DNS تغییر نکرد: برنامه را با ادمین اجرا و کارت شبکه درست را انتخاب کنید، سپس لاگ را ببینید.</li><li>اگر اینترنت قطع شد: <b>دی ان اس پیش‌فرض</b> را بزنید.</li><li>اگر سایتی باز نشد: DNS دیگری امتحان کنید یا از اسکنر استفاده کنید و مرورگر را ببندید و دوباره باز کنید.</li></ul>
<p>موفق باشید!<br>Mehrshad Asgary</p><p><a href="https://github.com/mehrshadasgary/Iran-DNS-Switcher">github.com/mehrshadasgary/Iran-DNS-Switcher</a></p>""",
"English": """<h3>1. Getting started</h3><ul><li>The app is portable; no installation is needed.</li><li>Changing DNS needs administrator rights. To be asked at every start, turn on Always Run as Administrator in Settings.</li><li>Check the network adapter button (Wi-Fi icon) at the top of the DNS page. Auto-detect usually works; if it picks the wrong one (e.g. with a VPN on), choose Wi-Fi or Ethernet yourself.</li></ul>
<h3>2. Connecting to a DNS</h3><ul><li>Categories: <b>Iranian</b>, <b>Foreign</b> and <b>Custom</b>.</li><li>Use the star (☆) on a card to mark a favorite, which stays at the top.</li><li>Click a card to apply that DNS to the selected adapter and flush the DNS cache.</li><li>Press <b>Default DNS</b>, next to the category tabs, to return to automatic (DHCP) settings.</li></ul>
<h3>3. Ping</h3><ul><li>Each card shows the server's ping (~ means an approximate DNS reply time), refreshed every 60 seconds.</li><li><b>Timeout</b> means the server did not answer the ping.</li><li>Ping results are not reliable while a VPN is on.</li></ul>
<h3>4. Top buttons (above the cards)</h3><ul><li><b>Show Current DNS:</b> the name and addresses of the DNS currently set on your system.</li><li><b>Ping Current DNS:</b> a live ping of that DNS.</li><li><b>Ping All DNS:</b> tests all servers, sorts them by speed and lets you connect to the fastest.</li><li><b>Add Custom DNS:</b> a name and at least one primary address (IPv4 or IPv6) are required; secondary addresses are optional. The IPv6 addresses button opens the IPv6 fields.</li></ul>
<h3>5. Custom DNS and backup</h3><ul><li>Press ⋮ on any card to edit or delete it. Update DNS List restores the Iranian and Foreign lists.</li><li>In the add window, open Backup & Restore and use <b>Export JSON</b> to back up your list and <b>Import JSON</b> to restore it.</li></ul>
<h3>6. URL Scanner</h3><ul><li>Open URL Scanner from the sidebar, enter the address of a restricted website (or an IP to test its ping and ports) and select the categories to test.</li><li>Start the scan, then pick one of the working servers, listed from lowest ping, and connect. A block page answer is reported as Filtered.</li><li>Use Save site to keep the addresses you use often; click one to scan it again, right-click to delete it.</li><li>Results depend on your network and the website at that moment.</li></ul>
<h3>7. Settings</h3><ul><li><b>Run on Windows Startup:</b> starts the app when you sign in (may ask for admin approval).</li><li><b>Minimize to System Tray:</b> closing the window keeps the app in the tray. Right-click the icon to switch quickly (favorites, recent DNS and Default) or to quit with Exit.</li><li><b>IPv6:</b> also sets the service's IPv6 servers. If it has none, IPv6 DNS is blocked so your provider's DNS does not leak.</li><li><b>DoH (Windows 11+):</b> encrypts DNS requests. It works only for services with a known DoH address, and there is no unencrypted fallback: if a site stops opening, turn DoH off.</li><li>After changing IPv6 or DoH, click your DNS again to apply it.</li><li><b>Appearance and language:</b> Dark or Light theme, English or Persian.</li></ul>
<h3>8. Sidebar</h3><ul><li><b>Log:</b> activity record, which you can copy.</li><li><b>Update DNS List:</b> downloads the Iranian and Foreign lists from GitHub; your custom servers are kept.</li><li><b>Check for Updates</b> (in Settings): looks for a new app version.</li></ul>
<h3>9. Troubleshooting</h3><ul><li>DNS not changing: run as administrator, choose the correct adapter, then check the Log.</li><li>No internet: press <b>Default DNS</b>.</li><li>A site will not open: try another DNS or the scanner, then restart your browser.</li></ul>
<p>Good luck!<br>Mehrshad Asgary</p><p><a href="https://github.com/mehrshadasgary/Iran-DNS-Switcher">github.com/mehrshadasgary/Iran-DNS-Switcher</a></p>""",
}


class IranDNSSwitcher(QMainWindow):
    ui_call = pyqtSignal(object)
    log_added = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        # --- Logging ---
        self.log_messages = []
        self.log("Application started")
        self.ui_call.connect(self._run_ui_call)

        self.setWindowTitle(APP_TITLE)           # (title is used by the single-instance check)
        self._force_quit = False
        self._busy = False
        self._loading_ifaces = False
        self._i18n = []
        self._status = ("", "muted")

        # --- Version and GitHub Info for Update Check ---
        self.current_version = "v2.8"
        self.github_repo = "mehrshadasgary/Iran-DNS-Switcher"

        # --- Translations ---
        self.translations = TRANSLATIONS

        # --- Files for storing data ---
        app_data_path = os.getenv("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
        app_folder = os.path.join(app_data_path, "IranDNSSwitcher")
        if not os.path.exists(app_folder):
            os.makedirs(app_folder)
            self.log(f"Created application data folder at: {app_folder}")
        self.save_file = os.path.join(app_folder, "custom_dns.json")
        self.dns_list_file = os.path.join(app_folder, "dns_list.json")
        self.settings_file = os.path.join(app_folder, "settings.json")
        self.smart = smart_dns.SmartMode(app_folder, run_powershell, write_json_atomic, self.log)
        self.ping_order_file = os.path.join(app_folder, "ping_order.json")
        self.ping_order = {}              # {category: [[name, last ping], ...]}
        try:
            with open(self.ping_order_file, "r", encoding="utf-8") as f:
                self.ping_order = dict(json.load(f))
        except (OSError, ValueError, TypeError):
            pass                          # first run or damaged file

        # --- Settings state (same JSON keys as before) ---
        self.startup_enabled = False
        self.tray_enabled = False
        self.admin_enabled = False
        self.recent_dns = []
        self.favorites = []
        self.saved_sites = []
        self.ipv6_enabled = False
        self.doh_enabled = False
        self.doh_applied = False          # this app has DoH entries in Windows
        self.theme = "Dark"
        self.language = "English"
        self.selected_interface = "auto"
        self.tray = None
        self.icon_path = None

        # --- Icon ---
        self.app_icon = make_app_icon()
        self.logo_pixmap = make_brand_pixmap(44)
        try:
            base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            icon_path = os.path.join(base_dir, "Logo-IranDnsSwitcher.ico")
            if os.path.exists(icon_path):
                ico = QIcon(icon_path)
                if not ico.isNull():
                    self.app_icon = ico
                    pm = ico.pixmap(QSize(88, 88))
                    if not pm.isNull():
                        self.logo_pixmap = pm.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio,
                                                     Qt.TransformationMode.SmoothTransformation)
                    self.icon_path = icon_path
                    self.log("Application icon loaded successfully.")
            else:
                self.log(f"Warning: Icon file not found at {icon_path}")
        except Exception as e:
            self.log(f"Error setting icon: {e}")
        self.setWindowIcon(self.app_icon)
        QApplication.instance().setWindowIcon(self.app_icon)

        # --- DNS data ---
        import copy
        self.KNOWN_DOH = KNOWN_DOH
        self.DEFAULT_DNS_SERVERS = copy.deepcopy(DEFAULT_DNS_SERVERS)
        self.dns_servers = {}
        self.current_category = "Iranian"
        self.ping_generation = 0
        self.active_ping_cards = {}
        self.load_main_dns_list()
        self.load_custom_dns()

        # --- Settings first, so the very first paint already uses the right theme/language ---
        self.load_settings()
        self.apply_theme(save=False)
        self.apply_language_direction()

        self.setup_ui()
        self.apply_initial_settings()
        self.center_window(1120, 760)
        self._init_tray()

        self.ping_timer = QTimer(self)
        self.ping_timer.timeout.connect(self._auto_refresh_pings)
        self.ping_timer.start(self.PING_INTERVAL * 1000)

        # --- Start Update Check in a Background Thread ---
        threading.Thread(target=self.check_for_updates, daemon=True).start()

    PING_INTERVAL = 60      # seconds

    def _auto_refresh_pings(self):
        """Re-pings the visible category; idle when hidden, minimized or under the mouse."""
        if (not self.isVisible() or self.isMinimized() or self.pages.currentWidget() is not self.page_home
                or self.dns_grid.underMouse() or not self.active_ping_cards):
            return
        self.ping_generation += 1
        dns_list = dict(self.dns_servers.get(self.current_category, {}))
        threading.Thread(target=self._run_live_pings, args=(dns_list, self.ping_generation, False),
                         daemon=True).start()

    # ------------------------------------------------------------------ helpers
    def tr(self, text, **kwargs):
        """Translates a given text based on current language."""
        translated = self.translations.get(self.language, {}).get(text, text)
        if kwargs:
            try:
                return translated.format(**kwargs)
            except Exception:
                return translated
        return translated

    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_messages.append(log_entry)
        try:
            print(log_entry)
        except Exception:
            pass
        try:
            self.log_added.emit(log_entry)
        except Exception:
            pass

    def ui(self, fn, *args):
        """Runs `fn(*args)` on the GUI thread (safe to call from worker threads)."""
        self.ui_call.emit((fn, args))

    def _run_ui_call(self, payload):
        fn, args = payload
        try:
            fn(*args)
        except RuntimeError:
            pass                                  # target widget was already closed
        except Exception as e:
            self.log(f"UI callback error: {e}")

    @staticmethod
    def _in_main_thread():
        return threading.current_thread() is threading.main_thread()

    def reg_text(self, widget, key):
        """Registers a widget whose text must follow the UI language."""
        widget.setText(self.tr(key))
        self._i18n.append((widget, key))
        return widget

    # -------------------------------------------------------------- message boxes
    def _msg(self, kind, title, text, parent=None, ask=False):
        if not self._in_main_thread():
            self.ui(self._msg, kind, title, text, parent, ask)
            return False
        parent = parent if parent is not None else self
        dlg = MessageDialog(self, kind, title, text, parent, ask)
        result = dlg.exec() == QDialog.DialogCode.Accepted
        dlg.deleteLater()
        return result

    def msg_info(self, title, text, parent=None):
        return self._msg("info", title, text, parent)

    def msg_success(self, title, text, parent=None):
        return self._msg("success", title, text, parent)

    def msg_warn(self, title, text, parent=None):
        return self._msg("warning", title, text, parent)

    def msg_error(self, title, text, parent=None):
        return self._msg("error", title, text, parent)

    def ask_yes_no(self, title, text, parent=None):
        return self._msg("question", title, text, parent, ask=True)

    # ----------------------------------------------------------------- theme/lang
    def apply_theme(self, save=True):
        global PAL, THEME_NAME
        PAL.clear()
        PAL.update(PALETTES.get(self.theme, PALETTES["Dark"]))
        THEME_NAME = self.theme if self.theme in PALETTES else "Dark"
        QApplication.instance().setStyleSheet(build_qss(PAL, THEME_NAME))
        refresh_bound_icons()
        NavButton.refresh_all()
        if hasattr(self, "status_label"):
            self._render_status()
        apply_titlebar_theme(self)
        if hasattr(self, "settings_page"):
            for sw in self._switches:
                sw.update()

    def apply_language_direction(self):
        QApplication.instance().setLayoutDirection(
            Qt.LayoutDirection.RightToLeft if self.language == "Persian" else Qt.LayoutDirection.LeftToRight)

    def change_theme(self, theme):
        self.theme = theme
        self.apply_theme()
        self.save_settings()
        self.log(f"Theme changed to: {theme}")

    def change_language(self, lang):
        self.language = lang
        self.save_settings()
        self.log(f"Language changed to: {lang}")
        self.apply_language_direction()
        self.update_ui_texts()

    def center_window(self, width, height):
        screen = QGuiApplication.primaryScreen().availableGeometry()
        app_height = height
        if screen.height() < (height + 100):
            app_height = max(600, screen.height() - 120)
            self.log(f"Screen height ({screen.height()}px) is small. Adjusting window height from {height}px to {app_height}px.")
        app_width = min(width, screen.width() - 40)
        self.resize(app_width, app_height)
        self.move(screen.x() + (screen.width() - app_width) // 2,
                  screen.y() + (screen.height() - app_height) // 2 - 20)

    def showEvent(self, e):
        super().showEvent(e)
        apply_titlebar_theme(self)
        if self.tray is not None and not self.tray_enabled and self.tray.isVisible():
            self.tray.hide()                      # window is back (e.g. restored by a second launch)

    def changeEvent(self, e):
        super().changeEvent(e)
        # with the tray option on, minimizing also goes to the tray
        if (e.type() == e.Type.WindowStateChange and self.isMinimized() and self.tray_enabled
                and self.tray is not None and QSystemTrayIcon.isSystemTrayAvailable()):
            QTimer.singleShot(0, self.hide_window_to_tray)

    def _sync_tray_icon(self):
        """The icon stays next to the clock for as long as the option is on."""
        if self.tray is not None:
            self.tray.setVisible(self.tray_enabled and QSystemTrayIcon.isSystemTrayAvailable())

    # ------------------------------------------------------------------------ UI
    def setup_ui(self):
        self.setMinimumSize(1040, 660)
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_sidebar())
        vline = QFrame()
        vline.setObjectName("VLine")
        vline.setFixedWidth(1)
        outer.addWidget(vline)

        content = QWidget()
        content.setObjectName("Content")
        c = QVBoxLayout(content)
        c.setContentsMargins(26, 24, 26, 18)
        c.setSpacing(16)
        self._subpage, self._base, self._anim = None, 0, None
        self.pages = QStackedWidget()
        self.pages.setObjectName("PageHost")
        self.page_home = self._build_home_page()
        self.settings_page = self._build_settings_page()
        self.pages.addWidget(self.page_home)
        self.pages.addWidget(self.settings_page)
        c.addWidget(self.pages, 1)
        c.addWidget(self._build_status_bar())
        outer.addWidget(content, 1)

        self.nav_dns.setChecked(True)

    # ---- page navigation
    def open_page(self, page, nav=None):
        old, self._subpage = self._subpage, page
        self._stop_anim()
        self.pages.addWidget(page)
        self._switch_to(page)
        self._dispose_page(old)
        (nav or self.nav_dns).setChecked(True)

    def close_page(self, page):
        if page is self._subpage:
            self.show_main(self._base)

    def show_main(self, index):
        old, self._subpage = self._subpage, None
        self._base = index
        self._stop_anim()
        self._switch_to(self.pages.widget(index))
        self._dispose_page(old)
        (self.settings_nav if index else self.nav_dns).setChecked(True)

    def _dispose_page(self, page):
        if page is None:
            return
        self.pages.removeWidget(page)
        page.hide()
        page.finished.emit()
        page.deleteLater()

    def _switch_to(self, widget):
        """Shows a page with a short slide + fade."""
        if self.pages.currentWidget() is widget:
            return
        self.pages.setCurrentWidget(widget)
        effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(effect)
        fade = QPropertyAnimation(effect, b"opacity")
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        slide = QPropertyAnimation(widget, b"pos")
        slide.setStartValue(QPoint(-40 if self.language == "Persian" else 40, 0))
        slide.setEndValue(QPoint(0, 0))
        group = QParallelAnimationGroup(self)
        for a in (fade, slide):
            a.setDuration(260)
            a.setEasingCurve(QEasingCurve.Type.OutCubic)
            group.addAnimation(a)
        group.finished.connect(self._stop_anim)
        self._anim = (group, widget)
        group.start()

    def _stop_anim(self):
        if self._anim is None:
            return
        (group, widget), self._anim = self._anim, None
        group.stop()
        widget.move(0, 0)
        widget.setGraphicsEffect(None)
        group.deleteLater()

    # ---- sidebar
    def _build_sidebar(self):
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(236)
        sb = QVBoxLayout(self.sidebar)
        sb.setContentsMargins(16, 24, 16, 16)
        sb.setSpacing(6)

        brand = QHBoxLayout()
        brand.setSpacing(12)
        logo = QLabel()
        logo.setPixmap(self.logo_pixmap)
        logo.setFixedSize(44, 44)
        brand.addWidget(logo)
        col = QVBoxLayout()
        col.setSpacing(3)
        title = QLabel("Iran DNS\nSwitcher")
        title.setObjectName("Brand")
        title.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        ver = QLabel(self.current_version)
        ver.setObjectName("VerChip")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        col.addWidget(title)
        col.addWidget(ver, 0, Qt.AlignmentFlag.AlignLeft)
        brand.addLayout(col, 1)
        sb.addLayout(brand)

        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("Faint")
        self.subtitle_label.setWordWrap(True)
        self.reg_text(self.subtitle_label, "Fast & Easy DNS Configuration for Iran")
        sb.addSpacing(6)
        sb.addWidget(self.subtitle_label)
        sb.addSpacing(18)

        self.nav_dns = NavButton("globe", "", checkable=True)
        self.url_scanner_btn = NavButton("search", "", checkable=True)
        self.settings_nav = NavButton("sliders", "", checkable=True)
        group = QButtonGroup(self)
        group.setExclusive(True)
        group.addButton(self.nav_dns)
        group.addButton(self.settings_nav)
        group.addButton(self.url_scanner_btn)
        self.reg_text(self.nav_dns, "DNS")
        self.reg_text(self.url_scanner_btn, "URL Scanner")
        self.reg_text(self.settings_nav, "Settings")
        self.nav_dns.clicked.connect(lambda: self.show_main(0))
        self.settings_nav.clicked.connect(lambda: self.show_main(1))
        self.url_scanner_btn.clicked.connect(self.show_url_scanner_window)
        self.smart_btn = NavButton("globe", "", checkable=True)
        group.addButton(self.smart_btn)
        self.reg_text(self.smart_btn, "Smart DNS")
        self.smart_btn.clicked.connect(self.show_smart_page)
        for b in (self.nav_dns, self.url_scanner_btn, self.smart_btn, self.settings_nav):
            sb.addWidget(b)

        sb.addStretch(1)
        hl = QFrame()
        hl.setObjectName("HLine")
        sb.addWidget(hl)
        sb.addSpacing(6)

        self.help_btn = NavButton("help", "", checkable=True, mini=True)
        self.log_btn = NavButton("file", "", checkable=True, mini=True)
        group.addButton(self.log_btn)
        group.addButton(self.help_btn)
        self.update_dns_btn = NavButton("refresh", "", mini=True)
        self.reg_text(self.help_btn, "Help")
        self.reg_text(self.log_btn, "Log")
        self.reg_text(self.update_dns_btn, "Update DNS List")
        self.help_btn.clicked.connect(self.show_help)
        self.log_btn.clicked.connect(self.show_log_window)
        self.update_dns_btn.clicked.connect(self.update_dns_list_from_github)
        for b in (self.help_btn, self.log_btn, self.update_dns_btn):
            sb.addWidget(b)

        sb.addSpacing(8)
        self.dev_label = QLabel()
        self.dev_label.setObjectName("Faint")
        self.dev_label.setWordWrap(True)
        self.dev_label.setContentsMargins(8, 0, 8, 0)
        self.contact_link = QLabel()
        self.contact_link.setObjectName("Link")
        self.contact_link.setCursor(Qt.CursorShape.PointingHandCursor)
        self.contact_link.setContentsMargins(8, 0, 8, 0)
        self.contact_link.mousePressEvent = lambda e: self.open_link("https://mehrshadasgary.ir")
        sb.addWidget(self.dev_label)
        sb.addWidget(self.contact_link)
        return self.sidebar

    # ---- home page
    def _build_home_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        head = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        self.section_title = QLabel()
        self.section_title.setObjectName("H1")
        self.hint_label = QLabel()
        self.hint_label.setObjectName("Faint")
        self.reg_text(self.section_title, "Select DNS Provider:")
        self.reg_text(self.hint_label, "Click a card to apply that DNS")
        col.addWidget(self.section_title)
        col.addWidget(self.hint_label)
        head.addLayout(col, 1)
        self.adapter_chip = QPushButton()
        self.adapter_chip.setObjectName("AdapterChip")
        self.adapter_chip.setCursor(Qt.CursorShape.PointingHandCursor)
        bind_icon(self.adapter_chip, "wifi", "muted", 16)
        self.adapter_chip.clicked.connect(lambda: self.toggle_network_menu(self.adapter_chip))
        head.addWidget(self.adapter_chip, 0, Qt.AlignmentFlag.AlignTop)
        lay.addLayout(head)

        tools = QHBoxLayout()
        tools.setSpacing(8)
        self.current_dns_btn = make_button("", "soft", "eye")
        self.ping_current_btn = make_button("", "soft", "activity")
        self.ping_all_btn = make_button("", "soft", "zap")
        self.add_custom_dns_btn = make_button("", "soft", "plus")
        self.reg_text(self.current_dns_btn, "Show Current DNS")
        self.reg_text(self.ping_current_btn, "Ping Current DNS")
        self.reg_text(self.ping_all_btn, "Ping All DNS")
        self.reg_text(self.add_custom_dns_btn, "Add Custom DNS")
        self.current_dns_btn.clicked.connect(self.show_current_dns)
        self.ping_current_btn.clicked.connect(self.ping_current_dns)
        self.ping_all_btn.clicked.connect(self.ping_all_dns)
        self.add_custom_dns_btn.clicked.connect(self.open_add_custom_dns_window)
        for b in (self.current_dns_btn, self.ping_current_btn, self.ping_all_btn, self.add_custom_dns_btn):
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            tools.addWidget(b, 1)
        lay.addLayout(tools)

        tabs = QHBoxLayout()
        self.category_seg = Segmented([(c, self.tr(c)) for c in CATEGORIES], per_item_accent=True)
        self.category_seg.changed.connect(self.display_dns_for_category)
        self.category_buttons = self.category_seg.buttons
        tabs.addWidget(self.category_seg)
        tabs.addStretch(1)
        self.default_btn = make_button("", "soft", "reset")
        self.reg_text(self.default_btn, "Default DNS")
        self.default_btn.clicked.connect(lambda: self.change_dns("auto", "Default (DHCP)"))
        tabs.addWidget(self.default_btn)
        lay.addLayout(tabs)

        self.dns_grid = CardGrid()
        lay.addWidget(self.dns_grid, 1)
        return page

    # ---- settings page
    def _setting_row(self, title_key, desc_key, widget, last=False):
        row = QFrame()
        row.setObjectName("Row")
        if last:
            row.setStyleSheet("QFrame#Row { border-bottom: none; }")
        h = QHBoxLayout(row)
        h.setContentsMargins(4, 14, 4, 14)
        h.setSpacing(18)
        col = QVBoxLayout()
        col.setSpacing(3)
        t = QLabel()
        t.setObjectName("H2")
        self.reg_text(t, title_key)
        col.addWidget(t)
        if desc_key:
            d = QLabel()
            d.setObjectName("Muted")
            d.setWordWrap(True)
            self.reg_text(d, desc_key)
            col.addWidget(d)
        h.addLayout(col, 1)
        h.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
        return row

    def _settings_card(self, title_key):
        card = QFrame()
        card.setObjectName("Card")
        v = QVBoxLayout(card)
        v.setContentsMargins(22, 18, 22, 8)
        v.setSpacing(0)
        lbl = QLabel()
        lbl.setObjectName("SectionLabel")
        self.reg_text(lbl, title_key)
        self._section_labels.append(lbl)
        v.addWidget(lbl)
        return card, v

    def _build_settings_page(self):
        self._switches = []
        self._section_labels = []
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("SettingsInner")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 8, 12)
        lay.setSpacing(16)

        title = QLabel()
        title.setObjectName("H1")
        self.reg_text(title, "Settings")
        lay.addWidget(title)

        def switch(attr_getter, handler):
            sw = ToggleSwitch()
            sw.set_checked_silent(attr_getter())
            sw.toggled.connect(handler)
            self._switches.append(sw)
            return sw

        # General
        card, v = self._settings_card("General")
        self.sw_startup = switch(lambda: self.startup_enabled, self._on_startup_toggled)
        self.sw_tray = switch(lambda: self.tray_enabled, self._on_tray_toggled)
        self.sw_admin = switch(lambda: self.admin_enabled, self._on_admin_toggled)
        v.addWidget(self._setting_row("Always Run as Administrator",
                                      "Ask for administrator rights every time the app starts", self.sw_admin))
        v.addWidget(self._setting_row("Run on Windows Startup",
                                      "Launch automatically when you sign in to Windows", self.sw_startup))
        v.addWidget(self._setting_row("Minimize to System Tray",
                                      "Stay in the system tray; closing or minimizing hides the window there",
                                      self.sw_tray, last=True))
        lay.addWidget(card)

        # Connection
        card, v = self._settings_card("Connection")
        self.sw_ipv6 = switch(lambda: self.ipv6_enabled, self._on_ipv6_toggled)
        self.sw_doh = switch(lambda: self.doh_enabled, self._on_doh_toggled)
        v.addWidget(self._setting_row(
            "Enable IPv6 Support",
            "If enabled without custom IPv6 servers, it blocks IPv6 traffic to prevent your real ISP DNS from leaking.",
            self.sw_ipv6))
        v.addWidget(self._setting_row(
            "Enable DoH (Windows 11+)",
            "Encrypts your DNS requests. This increases privacy and helps bypass deep packet inspection (DPI). Recommended for Windows 11+.",
            self.sw_doh, last=True))
        lay.addWidget(card)

        # Appearance
        card, v = self._settings_card("Appearance")
        self.theme_seg = Segmented([("Dark", self.tr("Dark")), ("Light", self.tr("Light"))])
        self.theme_seg.set_current(self.theme)
        self.theme_seg.changed.connect(self.change_theme)
        self.lang_seg = Segmented([("English", "English"), ("Persian", "فارسی")])
        self.lang_seg.set_current(self.language)
        self.lang_seg.changed.connect(self.change_language)
        v.addWidget(self._setting_row("Theme", None, self.theme_seg))
        v.addWidget(self._setting_row("Language", None, self.lang_seg, last=True))
        lay.addWidget(card)

        # Help / FAQ
        card, v = self._settings_card("Help / FAQ")
        faq = [("1. URL Scanner:", "Enter a blocked website URL. The scanner tests all DNS servers and finds the ones that bypass the block."),
               ("2. DoH (DNS over HTTPS):", "Encrypts your DNS requests. This increases privacy and helps bypass deep packet inspection (DPI). Recommended for Windows 11+."),
               ("3. IPv6 Anti-Leak:", "If enabled without custom IPv6 servers, it blocks IPv6 traffic to prevent your real ISP DNS from leaking."),
               ("4. Network Selection:", "If 'Auto-detect' fails (e.g., due to active VPNs), manually select your Wi-Fi or Ethernet adapter using the 'Network Adapter' button on the main page.")]
        for i, (k, d) in enumerate(faq):
            v.addWidget(self._setting_row(k, d, QWidget(), last=(i == len(faq) - 1)))
        lay.addWidget(card)

        # About
        card, v = self._settings_card("About")
        about = QFrame()
        about.setObjectName("Row")
        about.setStyleSheet("QFrame#Row { border-bottom: none; }")
        h = QHBoxLayout(about)
        h.setContentsMargins(4, 12, 4, 14)
        col = QVBoxLayout()
        col.setSpacing(3)
        name = QLabel(f"{APP_TITLE}  {self.current_version}")
        name.setObjectName("H2")
        name.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.about_dev = QLabel()
        self.about_dev.setObjectName("Muted")
        self.reg_text(self.about_dev, "Developed by Mehrshad Asgary")
        col.addWidget(name)
        col.addWidget(self.about_dev)
        h.addLayout(col, 1)
        self.check_update_btn = make_button("", "soft", "refresh")
        self.reg_text(self.check_update_btn, "Check for Updates")
        self.check_update_btn.clicked.connect(lambda: self.check_for_updates(manual=True))
        h.addWidget(self.check_update_btn)
        v.addWidget(about)
        lay.addWidget(card)
        lay.addStretch(1)

        scroll.setWidget(inner)
        return scroll

    # ---- status bar
    def _build_status_bar(self):
        bar = QFrame()
        bar.setObjectName("StatusBar")
        h = QHBoxLayout(bar)
        h.setContentsMargins(18, 12, 18, 12)
        h.setSpacing(12)
        self.status_dot = QLabel()
        self.status_dot.setObjectName("StatusDot")
        self.status_dot.setProperty("kind", "success")
        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        h.addWidget(self.status_dot, 0, Qt.AlignmentFlag.AlignVCenter)
        h.addWidget(self.status_label, 1)
        return bar

    def set_status(self, text, kind="muted"):
        self._status = (text, kind)
        self._render_status()

    def _render_status(self):
        text, kind = self._status
        color = PAL["muted"] if kind == "muted" else PAL[kind]
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.status_dot.setProperty("kind", kind)
        repolish(self.status_dot)

    # ---- texts
    def update_ui_texts(self):
        """Refreshes all static text when the language changes."""
        for w, key in self._i18n:
            try:
                w.setText(self.tr(key))
            except RuntimeError:
                pass
        self.dev_label.setText(f"{self.tr('Developed by Mehrshad Asgary')}")
        self.contact_link.setText(self.tr("Contact Me") + "  ↗")
        self.category_seg.set_texts({c: self.tr(c) for c in CATEGORIES})
        self.theme_seg.set_texts({"Dark": self.tr("Dark"), "Light": self.tr("Light")})
        self._update_adapter_chip()
        self.set_status(self.tr("Ready to change DNS"), "success")
        self.display_dns_for_category(self.current_category)

    def _adapter_label(self):
        return self.tr("Auto-detect (Default)") if self.selected_interface == "auto" else self.selected_interface

    def _update_adapter_chip(self):
        self.adapter_chip.setText(f"{self.tr('Network Adapter')}: {self._adapter_label()}  ▾")
        self.adapter_chip.setToolTip(self.tr("Network"))

    # ----------------------------------------------------------- network menu
    def _popup_beside(self, menu, anchor, below=False):
        size = menu.sizeHint()
        rtl = anchor.isRightToLeft()
        if below:
            x = anchor.width() - size.width() if rtl else 0
            pos = anchor.mapToGlobal(QPoint(x, anchor.height() + 6))
        else:
            x = -size.width() - 8 if rtl else anchor.width() + 8
            pos = anchor.mapToGlobal(QPoint(x, 0))
        menu.popup(pos)

    def toggle_network_menu(self, anchor=None):
        """Loads the adapters (off the UI thread) and shows them in a popup menu."""
        if self._loading_ifaces:
            return
        self._loading_ifaces = True
        anchor = anchor or self.adapter_chip

        def work():
            interfaces = self.get_all_network_interfaces()
            self.ui(self._show_network_menu, interfaces, anchor)
        threading.Thread(target=work, daemon=True).start()

    def _show_network_menu(self, interfaces, anchor):
        self._loading_ifaces = False
        menu = styled_menu(self)
        group = QActionGroup(menu)
        group.setExclusive(True)

        auto = QAction(self.tr("Auto-detect (Default)"), menu, checkable=True)
        auto.setChecked(self.selected_interface == "auto")
        auto.triggered.connect(lambda: self.select_interface_from_menu("auto"))
        group.addAction(auto)
        menu.addAction(auto)
        menu.addSeparator()
        if not interfaces:
            none = menu.addAction(self.tr("No interfaces found"))
            none.setEnabled(False)
        else:
            for name in interfaces:
                act = QAction(name, menu, checkable=True)
                act.setChecked(self.selected_interface == name)
                act.triggered.connect(lambda _=False, n=name: self.select_interface_from_menu(n))
                group.addAction(act)
                menu.addAction(act)
        menu.aboutToHide.connect(menu.deleteLater)
        self._popup_beside(menu, anchor, below=True)

    def select_interface_from_menu(self, interface_name):
        self.selected_interface = "auto" if interface_name == "auto" else interface_name
        self.select_interface("Auto-detect (Default)" if interface_name == "auto" else interface_name)

    def select_interface(self, interface_name):
        self.log(f"User selected network interface: {interface_name}")
        translated = self.tr("Auto-detect (Default)") if interface_name == "Auto-detect (Default)" else interface_name
        self.set_status(self.tr("Network interface set to: {interface}").format(interface=translated), "muted")
        self._update_adapter_chip()

    def get_all_network_interfaces(self):
        self.log("Attempting to get all network interfaces...")
        try:
            # netsh is much faster than PowerShell; only the table rows are read, never the
            # translated headings. Includes PPPoE / VPN, so they can be chosen by hand.
            result = run_cmd("netsh interface ipv4 show interfaces", timeout=10)
            if result.returncode != 0:
                raise RuntimeError(result.stdout.strip() or result.stderr.strip())
            interfaces = parse_interface_table(result.stdout)
            self.log(f"Found interfaces: {interfaces}")
            return interfaces
        except Exception as e:
            self.log(f"An exception occurred in get_all_network_interfaces: {e}")
            return []

    # --------------------------------------------------------- DNS cards display
    @staticmethod
    def _display_ips(dns_values):
        primary = dns_values[0] if dns_values[0] else (dns_values[2] if len(dns_values) > 2 else "")
        secondary = dns_values[1] if dns_values[0] and len(dns_values) > 1 and dns_values[1] else (
            dns_values[3] if not dns_values[0] and len(dns_values) > 3 and dns_values[3] else "")
        return primary, secondary

    def display_dns_for_category(self, category_name):
        self.log(f"Displaying DNS category: {category_name}")
        self.current_category = category_name
        self.category_seg.set_current(category_name)

        dns_list = self.dns_servers.get(category_name, {})
        self.ping_generation += 1
        current_gen = self.ping_generation
        self.active_ping_cards.clear()

        if not dns_list:
            self.dns_grid.set_empty(self._build_empty_state(category_name))
            return

        cards = []
        saved = dict(self.ping_order.get(category_name, []))
        rank = {name: i for i, name in enumerate(saved)}
        for dns_name, dns_values in sorted(dns_list.items(), key=lambda item: (
                not self._is_favorite(category_name, item[0]), rank.get(item[0], len(rank)))):
            primary, secondary = self._display_ips(dns_values)
            has_v6 = len(dns_values) > 2 and bool(dns_values[2] or (len(dns_values) > 3 and dns_values[3]))
            card = DnsCard(category_name, dns_name, primary, secondary, has_v6,
                           self._is_favorite(category_name, dns_name))
            card.favorite_clicked.connect(
                lambda cat=category_name, name=dns_name: self.toggle_favorite(cat, name))
            card.clicked.connect(lambda cat=category_name, name=dns_name: self.change_dns(cat, name))
            card.context_requested.connect(lambda pos, name=dns_name: self.show_delete_menu(pos, name))
            if dns_name in saved:
                card.set_ping(saved[dns_name])
            self.active_ping_cards[dns_name] = card
            cards.append(card)
        self.dns_grid.set_items(cards)
        threading.Thread(target=self._run_live_pings, args=(dict(dns_list), current_gen), daemon=True).start()

    def _build_empty_state(self, category_name):
        box = QFrame()
        box.setObjectName("Card")
        v = QVBoxLayout(box)
        v.setContentsMargins(30, 38, 30, 38)
        v.setSpacing(10)
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic = QLabel()
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bind_icon(ic, "server", "faint", 40)
        title = QLabel(self.tr("No DNS servers in '{category}' category.", category=self.tr(category_name)))
        title.setObjectName("H2")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)
        v.addWidget(ic)
        v.addWidget(title)
        if category_name == "Custom":
            sub = QLabel(self.tr("Add your own DNS servers and switch to them with one click."))
            sub.setObjectName("Muted")
            sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sub.setWordWrap(True)
            v.addWidget(sub)
            btn = make_button(self.tr("Add Custom DNS"), "primary", "plus")
            btn.clicked.connect(self.open_add_custom_dns_window)
            v.addSpacing(8)
            v.addWidget(btn, 0, Qt.AlignmentFlag.AlignCenter)
        return box

    def _run_live_pings(self, dns_list, generation, warn=True):
        """Runs ping for the currently displayed category in the background."""
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as executor:
            futures = {}
            latencies = {}
            for dns_name, dns_values in dns_list.items():
                primary_ip = dns_values[0] if dns_values[0] else (dns_values[2] if len(dns_values) > 2 else "")
                if primary_ip:
                    futures[executor.submit(self.ping_dns_server, primary_ip)] = (dns_name, dns_values)
            for future in concurrent.futures.as_completed(futures):
                if self.ping_generation != generation:
                    break
                dns_name, dns_values = futures[future]
                try:
                    latency, display_string = future.result()
                    latencies[dns_name] = latency
                    self.ui(self._update_button_ping_text, dns_name, dns_values, display_string, generation)
                except Exception as e:
                    self.log(f"Live ping failed for {dns_name}: {e}")
        # all results are in: order the cards from fastest to slowest
        self.ui(self._sort_cards_by_ping, latencies, generation)
        if warn:
            self._warn_if_vpn()

    def _sort_cards_by_ping(self, latencies, generation):
        """Fastest first; timeouts and failed servers go to the end."""
        if self.ping_generation != generation:
            return
        if all(card.badge.text() == "—" for card in self.active_ping_cards.values()):
            return                        # keep the last real order
        ordered = sorted(self.active_ping_cards.items(),
                         key=lambda item: (not self._is_favorite(self.current_category, item[0]),
                                           latencies.get(item[0], float("inf"))))
        self.dns_grid.reorder([card for _, card in ordered])
        self.ping_order[self.current_category] = [[name, card.badge.text()] for name, card in ordered]
        self._save_ping_order()

    def _dns_by_key(self, key):
        """Addresses for "Category/name", or None. Names may repeat across categories."""
        category, _, name = key.partition("/")
        return self.dns_servers.get(category, {}).get(name)

    def _display_name(self, key):
        """The name, plus the category when another category has the same name."""
        category, _, name = key.partition("/")
        repeated = sum(name in servers for servers in self.dns_servers.values()) > 1
        return f"{name} ({self.tr(category)})" if repeated else name

    def _is_favorite(self, category, name):
        return f"{category}/{name}" in self.favorites

    def toggle_favorite(self, category, name):
        key = f"{category}/{name}"
        if key in self.favorites:
            self.favorites.remove(key)
        else:
            self.favorites.append(key)
        self.save_settings()
        self._update_favorite_card(category, name)

    def _update_favorite_card(self, category, name):
        """Updates the star and the card order in place, so the list keeps its scroll position."""
        card = self.active_ping_cards.get(name)
        if card is None:
            return
        card.set_favorite(self._is_favorite(category, name))
        names = list(self.dns_servers.get(category, {}))

        def order(item):
            ms = re.match(r"\s*~?(\d+)\s*ms", item[1].badge.text())
            return (not self._is_favorite(category, item[0]),
                    int(ms[1]) if ms else float("inf"), names.index(item[0]))

        bar = self.dns_grid.verticalScrollBar()
        position = bar.value()
        self.dns_grid.reorder([c for _, c in sorted(self.active_ping_cards.items(), key=order)])
        bar.setValue(position)
        QTimer.singleShot(0, lambda: bar.setValue(position))   # again after the layout settles

    def _save_ping_order(self):
        try:
            write_json_atomic(self.ping_order_file, self.ping_order, ensure_ascii=False, indent=2)
        except OSError as e:
            self.log(f"Could not save ping order: {e}")

    def _update_button_ping_text(self, dns_name, dns_values, ping_str, generation):
        if self.ping_generation != generation:
            return
        card = self.active_ping_cards.get(dns_name)
        if card is not None:
            card.set_ping(ping_str)

    def show_delete_menu(self, global_pos, dns_name):
        """Right-click menu on a DNS card."""
        menu = styled_menu(self)
        category = self.current_category
        edit = menu.addAction(svg_icon("edit", PAL["muted"], 16), self.tr("Edit '{name}'").format(name=dns_name))
        edit.triggered.connect(lambda _=False: self.open_add_custom_dns_window(dns_name, category))
        act = menu.addAction(svg_icon("trash", PAL["error"], 16), self.tr("Delete '{name}'").format(name=dns_name))
        act.triggered.connect(lambda: self.delete_custom_dns(dns_name, category))
        menu.aboutToHide.connect(menu.deleteLater)
        menu.popup(global_pos)

    # ------------------------------------------------------------------ Log / help
    def show_smart_page(self):
        page = getattr(self, "smart_page", None)
        try:
            if page is not None and page.page.isVisible():
                return
        except RuntimeError:
            pass
        self.smart_page = smart_dns.SmartPage(self)
        self.smart_page.show(self.smart_btn)

    def show_log_window(self):
        win = getattr(self, "log_window", None)
        if win is not None:
            try:
                if win.isVisible():
                    win.raise_()
                    win.activateWindow()
                    return
            except RuntimeError:
                pass

        dlg = AppPage(self)
        v = QVBoxLayout(dlg.body)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14)
        head = QLabel(self.tr("Application Log"))
        head.setObjectName("H1")
        v.addWidget(head)
        box = QPlainTextEdit()
        box.setReadOnly(True)
        box.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        box.setPlainText("\n".join(self.log_messages))
        box.verticalScrollBar().setValue(box.verticalScrollBar().maximum())
        v.addWidget(box, 1)

        def on_log(entry):
            sb = box.verticalScrollBar()
            at_end = sb.value() >= sb.maximum() - 4
            box.appendPlainText(entry)
            if at_end:
                sb.setValue(sb.maximum())
        self.log_added.connect(on_log)
        dlg.destroyed.connect(lambda: self._safe_disconnect(self.log_added, on_log))

        def copy_log():
            self.log("Log content copied to clipboard.")
            QApplication.clipboard().setText(box.toPlainText())
            self.msg_success(self.tr("Copied"), self.tr("Log content has been copied to the clipboard."), dlg)

        row = QHBoxLayout()
        row.addStretch(1)
        copy_btn = make_button(self.tr("Copy to Clipboard"), "soft", "copy")
        copy_btn.clicked.connect(copy_log)
        close_btn = make_button(self.tr("Close"), "primary")
        close_btn.setMinimumWidth(100)
        close_btn.clicked.connect(dlg.close)
        row.addWidget(copy_btn)
        row.addWidget(close_btn)
        v.addLayout(row)
        self.log_window = dlg
        dlg.show(self.log_btn)

    @staticmethod
    def _safe_disconnect(signal, slot):
        try:
            signal.disconnect(slot)
        except (TypeError, RuntimeError):
            pass

    def show_help(self):
        """Shows the built-in guide; it opens in the language chosen in Settings."""
        page = AppPage(self)
        v = QVBoxLayout(page.body)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        head = QLabel()
        head.setObjectName("H1")
        lang = Segmented([("English", "English"), ("Persian", "فارسی")])
        view = QTextBrowser()
        view.setOpenExternalLinks(True)
        view.setStyleSheet(
            f"QTextBrowser {{ background: {PAL['card']}; color: {PAL['text']}; "
            f"border: 1px solid {PAL['border']}; border-radius: 12px; padding: 14px; font-size: 14px; }}")

        def render(key):
            rtl = key == "Persian"
            direction = Qt.LayoutDirection.RightToLeft if rtl else Qt.LayoutDirection.LeftToRight
            lang.set_current(key)
            head.setText("راهنمای کامل برنامه" if rtl else "User Guide")
            view.setLayoutDirection(direction)
            option = view.document().defaultTextOption()
            option.setTextDirection(direction)
            view.document().setDefaultTextOption(option)
            view.setHtml(HELP_HTML[key])

        lang.changed.connect(render)
        v.addWidget(head)
        v.addWidget(lang, 0, Qt.AlignmentFlag.AlignLeft)
        v.addWidget(view, 1)
        render(self.language)
        page.show(self.help_btn)

    # ----------------------------------------------------------------- updates
    @staticmethod
    def _version_tuple(v):
        nums = re.findall(r"\d+", v or "")
        return tuple(int(n) for n in nums)

    def check_for_updates(self, manual=False):
        if manual and self._in_main_thread():
            self.set_status(self.tr("Checking for updates..."), "warning")
            threading.Thread(target=self.check_for_updates, args=(True,), daemon=True).start()
            return
        self.log("Checking for updates...")
        try:
            api_url = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
            response = requests.get(api_url, timeout=5)
            response.raise_for_status()
            data = response.json()
            latest_version = data.get("tag_name")
            self.log(f"Found latest version: {latest_version}. Current version: {self.current_version}")

            try:
                newer = self._version_tuple(latest_version) > self._version_tuple(self.current_version)
            except Exception:
                newer = bool(latest_version and latest_version > self.current_version)

            if latest_version and newer:
                self.log("New update is available.")
                self.ui(self._prompt_update, data)
            else:
                self.log("Application is up to date.")
                if manual:
                    self.ui(self._notify_up_to_date)
        except requests.exceptions.RequestException as e:
            self.log(f"Could not check for updates (RequestException): {e}")
            if manual:
                self.ui(self._notify_update_error, str(e))
        except Exception as e:
            self.log(f"An unexpected error occurred during update check: {e}")
            if manual:
                self.ui(self._notify_update_error, str(e))

    def _prompt_update(self, release):
        self.set_status(self.tr("New update is available."), "warning")
        page = getattr(self, "update_page", None)
        if page is not None and page.busy:
            return                            # its page is open and downloading
        self.update_page = updater.UpdatePage(self, release)
        self.update_page.show()

    def _notify_up_to_date(self):
        self.set_status(self.tr("Application is up to date."), "success")
        self.msg_success(self.tr("Check for Updates"), self.tr("Application is up to date."))

    def _notify_update_error(self, err):
        self.set_status(self.tr("Update Error"), "error")
        self.msg_error(self.tr("Update Error"), self.tr("A network error occurred while fetching the DNS list:\n\n{e}").format(e=err))

    def update_dns_list_from_github(self):
        """Starts the process of updating the DNS list from GitHub in a new thread."""
        if self.ask_yes_no(self.tr("Update DNS List"),
                           self.tr("This will fetch the latest DNS list from GitHub. Your custom DNS entries will not be affected.\n\nDo you want to continue?")):
            self.set_status(self.tr("Updating DNS list from GitHub..."), "warning")
            threading.Thread(target=self._update_dns_list_threaded, daemon=True).start()

    def _update_dns_list_threaded(self):
        """Fetches and processes the DNS list from GitHub using a plain text file."""
        self.log("Attempting to update DNS list from GitHub...")
        try:
            headers = {"Cache-Control": "no-cache", "Pragma": "no-cache"}
            dns_list_url = f"https://raw.githubusercontent.com/{self.github_repo}/main/dns_servers.txt"
            response = requests.get(dns_list_url, timeout=10, headers=headers)
            response.raise_for_status()

            file_content = response.text
            if file_content.startswith("\ufeff"):
                self.log("Detected and stripped UTF-8 BOM from the beginning of the file.")
                file_content = file_content.lstrip("\ufeff")

            new_iranian_dns = {}
            new_foreign_dns = {}
            current_category = None
            for line in file_content.splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.lower().startswith("category: iranian"):
                    current_category = "Iranian"
                elif line.lower().startswith("category: foreign"):
                    current_category = "Foreign"
                elif ":" in line and current_category:
                    try:
                        name, ips_str = line.split(":", 1)
                        ips = [ip.strip() for ip in ips_str.split(",")]
                        if current_category == "Iranian":
                            new_iranian_dns[name.strip()] = ips
                        elif current_category == "Foreign":
                            new_foreign_dns[name.strip()] = ips
                    except ValueError:
                        continue

            if new_iranian_dns or new_foreign_dns:
                self._inject_missing_ipv6(new_iranian_dns, "Iranian")
                self._inject_missing_ipv6(new_foreign_dns, "Foreign")
                clean_dns_lists(new_iranian_dns, new_foreign_dns)
                self.dns_servers["Iranian"] = new_iranian_dns
                self.dns_servers["Foreign"] = new_foreign_dns
                self.save_main_dns_list()
                self.ui(self.refresh_dns_display_after_update)
            else:
                self.ui(self.msg_error, self.tr("Update Error"), self.tr("The fetched DNS list from GitHub is empty or has an invalid format."))
                self.ui(self.set_status, self.tr("✗ Error: Invalid DNS list format"), "error")
        except requests.exceptions.RequestException as e:
            self.log(f"Could not update DNS list (RequestException): {e}")
            self.ui(self.msg_error, self.tr("Update Error"), self.tr("A network error occurred while fetching the DNS list:\n\n{e}").format(e=e))
            self.ui(self.set_status, self.tr("✗ Error: Failed to fetch DNS list"), "error")
        except Exception as e:
            self.log(f"An unexpected error occurred during DNS list update: {e}")
            self.ui(self.msg_error, self.tr("Update Error"), self.tr("An unexpected error occurred:\n\n{e}").format(e=e))
            self.ui(self.set_status, self.tr("✗ Error: Unexpected update failure"), "error")

    def refresh_dns_display_after_update(self):
        self.display_dns_for_category(self.current_category)
        self.set_status(self.tr("✓ DNS list updated successfully!"), "success")
        self.msg_success(self.tr("Update Complete"), self.tr("The DNS list has been successfully updated from GitHub."))

    # -------------------------------------------------------------------- ping
    def _warn_if_vpn(self):
        """Tells the user when traffic goes through a VPN (call from a worker thread)."""
        if sys.platform != "win32":
            return
        script = ("$i=(Find-NetRoute -RemoteIPAddress '192.0.2.1')[0].InterfaceIndex;"
                  "if((Get-NetAdapter -Physical).ifIndex -notcontains $i){'VPN'}")
        try:
            out = run_cmd(["powershell", "-NoProfile", "-Command", script], timeout=8, shell=False).stdout
        except Exception as e:
            self.log(f"VPN check failed: {e}")
            return
        if "VPN" not in out:
            if getattr(self, "_vpn_warned", False):      # clear our own old warning
                self._vpn_warned = False
                self.ui(self.set_status, self.tr("Ready to change DNS"), "success")
        else:
            if ctypes.windll.shell32.IsUserAnAdmin():
                return                    # pings already go outside the VPN
            self._vpn_warned = True
            self.ui(self.set_status, self.tr("VPN is on: run as administrator to see your real ping."), "warning")

    def dns_latency(self, server):
        """Times a real DNS query. Works even when the server blocks ICMP ping."""
        start = time.perf_counter()
        try:
            resolve_a("google.com", server, timeout=1.5, attempts=1)
        except socket.timeout:
            return float("inf"), "Timeout"
        except Exception as e:
            self.log(f"DNS query error for {server}: {e}")
            return float("inf"), "Failed"
        latency = (time.perf_counter() - start) * 1000
        return latency, f"{max(1, round(latency))} ms"

    # ---- ping outside the VPN with a short-lived host route (needs administrator)
    _route_lock = threading.Lock()
    _route_users = {}                     # ip -> number of pings using our route
    _vpn_cache = (0.0, None)              # (time, (gateway, if_index, current_dns) or None)

    def _vpn_info(self):
        """Call while holding _route_lock."""
        stamp, info = self._vpn_cache
        if time.time() - stamp < 10:
            return info
        script = ("$p=(Get-NetAdapter -Physical | Where-Object Status -eq 'Up').ifIndex;"
                  "$i=(Find-NetRoute -RemoteIPAddress '192.0.2.1')[0].InterfaceIndex;"
                  "if($p -notcontains $i){"
                  "$r=Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Where-Object {$p -contains $_.ifIndex} |"
                  " Sort-Object RouteMetric | Select-Object -First 1;"
                  "\"$($r.NextHop) $($r.ifIndex)\";"
                  "(Get-DnsClientServerAddress -AddressFamily IPv4).ServerAddresses}")
        info = None
        try:
            lines = run_cmd(["powershell", "-NoProfile", "-Command", script],
                            timeout=8, shell=False).stdout.split("\n")
            gateway, index = lines[0].split()
            info = (clean_ip(gateway, 4), str(int(index)), {l.strip() for l in lines[1:]})
        except Exception:
            pass                          # no VPN, or it could not be checked
        self._vpn_cache = (time.time(), info)
        return info

    def ping_dns_server(self, ip_address):
        routed = False
        if sys.platform == "win32" and ":" not in ip_address and ctypes.windll.shell32.IsUserAnAdmin():
            try:
                target = clean_ip(ip_address, 4)
                with self._route_lock:
                    info = self._vpn_info()
                    # never move the DNS server in use outside the VPN: lookups would leak
                    if info and target not in info[2]:
                        if not self._route_users.get(target):
                            r = run_cmd(["route", "add", target, "mask", "255.255.255.255", info[0],
                                         "metric", "1", "if", info[1]], timeout=5, shell=False)
                            routed = r.returncode == 0 and not r.stderr.strip()
                        else:
                            routed = True
                        if routed:
                            self._route_users[target] = self._route_users.get(target, 0) + 1
            except Exception as e:
                self.log(f"Could not add a temporary route for {ip_address}: {e}")
        try:
            return self._ping_once(ip_address)
        finally:
            if routed:
                with self._route_lock:
                    self._route_users[target] -= 1
                    if not self._route_users[target]:
                        run_cmd(["route", "delete", target, "mask", "255.255.255.255"], timeout=5, shell=False)

    def _ping_once(self, ip_address):
        if sys.platform == "win32":
            ping_exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "ping.exe")
            command = [ping_exe, "-n", "2", "-w", "1000", ip_address]
        else:
            command = ["ping", "-c", "2", "-W", "1", ip_address]
        try:
            startupinfo = None
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            kwargs = dict(capture_output=True, text=True, errors="ignore", timeout=5, startupinfo=startupinfo)
            if sys.platform == "win32":
                kwargs["encoding"] = "oem"
            result = subprocess.run(command, **kwargs)
            output = result.stdout
            if result.returncode == 0:
                times = re.findall(r"time(?:<|=)(\d+(?:\.\d+)?)\s?ms", output)
                if times:
                    latency = min(map(float, times))
                    if latency <= 2:      # answered locally by the VPN: not a real ping
                        return float("inf"), "—"
                    return latency, f"{int(latency)} ms"
            if "Request timed out" in output or "Destination host unreachable" in output:
                return float("inf"), "Timeout"
            latency, text = self.dns_latency(ip_address)    # ping blocked (e.g. by a VPN)
            return latency, ("~" + text if latency != float("inf") else text)
        except subprocess.TimeoutExpired:
            return float("inf"), "Timeout"
        except Exception as e:
            self.log(f"Ping error for {ip_address}: {e}")
            return float("inf"), "Error"

    def ping_all_dns(self):
        self.set_status(self.tr("Pinging all DNS servers..."), "warning")
        threading.Thread(target=self._ping_all_dns_threaded, daemon=True).start()

    def _ping_all_dns_threaded(self):
        jobs = []
        for category, dns_list in self.dns_servers.items():
            for name, ips in dns_list.items():
                primary_ip = ips[0] if ips[0] else (ips[2] if len(ips) > 2 else "")
                if not ips or not primary_ip:
                    continue
                jobs.append((category, name, primary_ip))

        def one(job):
            category, name, ip = job
            self.ui(self.set_status, self.tr("Pinging {name}...").format(name=name), "warning")
            latency, display_string = self.ping_dns_server(ip)
            if display_string in ["Timeout", "Failed", "Error"]:
                display_string = self.tr(display_string)
            return {"category": category, "name": name, "ip": ip, "latency": latency, "display": display_string}

        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
            ping_results = list(ex.map(one, jobs))
        sorted_results = sorted(ping_results, key=lambda x: x["latency"])
        self.ui(self._update_all_ping_results_ui, sorted_results)
        self._warn_if_vpn()

    @staticmethod
    def _latency_tone(display):
        m = re.match(r"\s*~?(\d+)\s*ms", display)
        if not m:
            return "bad"
        v = int(m.group(1))
        return "ok" if v < 80 else "mid" if v < 200 else "slow"

    def _update_all_ping_results_ui(self, results):
        real = not all(r["display"] == "—" for r in results)
        for category, dns_list in (self.dns_servers.items() if real else ()):
            self.ping_order[category] = [[r["name"], r["display"]] for r in results if r["category"] == category]
        self._save_ping_order()
        visible = []
        for name, ping in self.ping_order.get(self.current_category, []):
            card = self.active_ping_cards.get(name)
            if card is not None:
                card.set_ping(ping)
                visible.append(card)
        if visible and len(visible) == len(self.active_ping_cards):
            self.dns_grid.reorder(visible)

        old = getattr(self, "all_ping_window", None)
        if old is not None:
            try:
                old.close()
            except RuntimeError:
                pass

        dlg = AppPage(self)
        v = QVBoxLayout(dlg.body)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14)
        head = QLabel(self.tr("Ping Results (Sorted by Latency):"))
        head.setObjectName("H2")
        head.setWordWrap(True)
        v.addWidget(head)

        cols = QHBoxLayout()
        cols.setContentsMargins(14, 0, 14, 0)
        for text, stretch, align in ((self.tr("DNS Name"), 4, Qt.AlignmentFlag.AlignLeft),
                                     (self.tr("Primary IP"), 4, Qt.AlignmentFlag.AlignLeft),
                                     (self.tr("Latency"), 2, Qt.AlignmentFlag.AlignRight)):
            l = QLabel(text)
            l.setObjectName("Faint")
            l.setAlignment(align | Qt.AlignmentFlag.AlignVCenter)
            cols.addWidget(l, stretch)
        v.addLayout(cols)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("GridInner")
        rows = QVBoxLayout(inner)
        rows.setContentsMargins(0, 0, 6, 0)
        rows.setSpacing(6)
        for i, res in enumerate(results):
            row = QFrame()
            row.setObjectName("ResultRow")
            row.setProperty("best", bool(i == 0 and res["latency"] != float("inf")))
            h = QHBoxLayout(row)
            h.setContentsMargins(14, 10, 14, 10)
            name = ElidedLabel(self._display_name(f"{res['category']}/{res['name']}"))
            ip = QLabel(res["ip"])
            ip.setObjectName("Mono")
            ip.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            badge = QLabel(res["display"])
            badge.setObjectName("Badge")
            badge.setProperty("tone", self._latency_tone(res["display"]))
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            h.addWidget(name, 4)
            h.addWidget(ip, 4)
            h.addWidget(badge, 0, Qt.AlignmentFlag.AlignRight)
            rows.addWidget(row)
        rows.addStretch(1)
        scroll.setWidget(inner)
        v.addWidget(scroll, 1)

        btns = QHBoxLayout()
        btns.setSpacing(10)
        btns.addStretch(1)
        if results and results[0]["latency"] != float("inf"):
            fastest = results[0]
            connect_btn = make_button(self.tr("Connect to Fastest: {name}").format(
                name=self._display_name(f"{fastest['category']}/{fastest['name']}")), "success", "zap")
            connect_btn.clicked.connect(lambda: self.connect_to_fastest_dns(fastest))
            btns.addWidget(connect_btn)
        close_btn = make_button(self.tr("Close"), "soft")
        close_btn.clicked.connect(dlg.close)
        btns.addWidget(close_btn)
        v.addLayout(btns)

        self.all_ping_window = dlg
        dlg.show()
        self.set_status(self.tr("Ping test complete. Results are ready."), "success")

    def connect_to_fastest_dns(self, fastest_dns_info):
        """Finds the full DNS info and applies the settings for the fastest DNS."""
        dns_name = fastest_dns_info["name"]
        self.log(f"User requested to connect to the fastest DNS: {dns_name}")
        found_category = fastest_dns_info["category"]
        dns_servers_list = self._dns_by_key(f"{found_category}/{dns_name}")
        if dns_servers_list:
            self.log(f"Found '{dns_name}' in category '{found_category}' with IPs: {dns_servers_list}")
            win = getattr(self, "all_ping_window", None)
            if win is not None:
                try:
                    win.close()
                except RuntimeError:
                    pass
            self._apply_dns_settings(dns_name, dns_servers_list)
        else:
            self.log(f"Error: Could not find the DNS server details for '{dns_name}' in self.dns_servers dictionary.")
            self.msg_error(self.tr("Error"), self.tr("An error occurred. Could not find the details for '{name}' to apply the settings.").format(name=dns_name))

    def ping_current_dns(self):
        self.set_status(self.tr("Pinging current DNS..."), "warning")
        threading.Thread(target=self._ping_current_dns_threaded, daemon=True).start()

    def _get_current_dns_ips(self):
        try:
            interface_name = self.get_network_interface()
            if not interface_name:
                return []
            dns_servers_found = []
            res_v4 = run_cmd(f'netsh interface ipv4 show dns name="{interface_name}"', timeout=5)
            for line in res_v4.stdout.split("\n"):
                parts = line.split()
                if parts:
                    ip_cand = parts[-1]
                    if self.is_valid_ip(ip_cand) and ip_cand not in dns_servers_found:
                        dns_servers_found.append(ip_cand)
            res_v6 = run_cmd(f'netsh interface ipv6 show dns name="{interface_name}"', timeout=5)
            for line in res_v6.stdout.split("\n"):
                parts = line.split()
                if parts:
                    ip_cand = parts[-1]
                    if self.is_valid_ipv6(ip_cand) and ip_cand not in dns_servers_found:
                        dns_servers_found.append(ip_cand)
            return dns_servers_found
        except Exception as e:
            self.log(f"Error getting current DNS IPs: {e}")
            return []

    def _ping_current_dns_threaded(self):
        current_dns_ips = self._get_current_dns_ips()
        if not current_dns_ips:
            self.ui(self.msg_warn, self.tr("Ping Failed"), self.tr("Could not determine the current DNS server to ping."))
            self.ui(self.set_status, self.tr("Ping failed: No current DNS found."), "error")
            return
        primary_dns = current_dns_ips[0]
        latency, display_string = self.ping_dns_server(primary_dns)
        if display_string in ["Timeout", "Failed", "Error"]:
            display_string = self.tr(display_string)
        message = self.tr("Ping result for {ip}:\n\n{display}").format(ip=primary_dns, display=display_string)
        ok = "ms" in display_string
        self.ui(self._msg, "success" if ok else "warning", self.tr("Current DNS Ping"), message)
        self.ui(self.set_status, self.tr("Ping for {ip}: {display}").format(ip=primary_dns, display=display_string),
                "success" if ok else "error")

    # ----------------------------------------------------------- misc helpers
    def open_link(self, url):
        try:
            self.log(f"Opening link: {url}")
            webbrowser.open_new(url)
        except Exception as e:
            self.log(f"Failed to open link {url}: {e}")
            self.msg_error(self.tr("Error"), self.tr("Failed to open link:\n{e}").format(e=str(e)))

    def is_admin(self):
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            self.log(f"Administrator check: IsUserAnAdmin() -> {is_admin}")
            return is_admin
        except Exception:
            self.log("Administrator check failed.")
            return False

    def run_as_admin(self):
        """Restarts the app elevated. Returns True when the elevated copy was launched."""
        self.log("Attempting to restart with administrator privileges.")
        try:
            args = sys.argv[1:] if getattr(sys, "frozen", False) else sys.argv
            params = subprocess.list2cmdline([a for a in args if a != "--elevated"] + ["--elevated"])
            result = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
            if result > 32:
                return True
            self.log(f"ShellExecuteW returned {result} (UAC cancelled or failed).")
        except Exception as e:
            self.log(f"Failed to run as administrator: {e}")
        self.msg_error(self.tr("Error"), self.tr("Failed to run as administrator"))
        return False

    def get_network_interface(self):
        """Returns the adapter name. Safe to call from worker threads (dialogs are marshalled)."""
        selected_interface = self.selected_interface
        if selected_interface and selected_interface != "auto":
            self.log(f"Using user-selected interface: '{selected_interface}'")
            return selected_interface

        self.log("Auto-detecting active network interface...")
        try:
            names = run_powershell(ACTIVE_ADAPTER_SCRIPT)
            if names:
                self.log(f"Found active physical interface: '{names[0]}'")
                return names[0]
            self.log("No physical adapter with a default route was found.")
        except Exception as e:
            self.log(f"An error occurred while detecting the network interface: {e}")
        self.msg_warn(self.tr("Network Interface Error"), self.tr(
            "Could not detect the network adapter automatically. Choose it with the 'Network Adapter' button."))
        return None

    def is_valid_ip(self, ip):
        """Checks if the provided string is a valid IPv4 address."""
        pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
        if re.match(pattern, ip):
            parts = ip.split(".")
            if all(0 <= int(part) <= 255 for part in parts):
                return True
        return False

    def is_valid_ipv6(self, ip):
        """Checks if the provided string is a valid IPv6 address."""
        try:
            socket.inet_pton(socket.AF_INET6, ip)
            return True
        except (socket.error, OSError, ValueError):
            return False

    # ------------------------------------------------------- custom DNS dialog
    def open_add_custom_dns_window(self, edit_name=None, category="Custom"):
        """Opens a window to add a custom DNS and manage backups."""
        # a button's clicked signal passes False here, which means "add"
        edit_name = edit_name if isinstance(edit_name, str) else None
        win = getattr(self, "add_dns_window", None)
        if win is not None and edit_name is None:
            try:
                if win.isVisible():
                    win.raise_()
                    win.activateWindow()
                    return
            except RuntimeError:
                pass

        dlg = AppPage(self)
        center = QVBoxLayout(dlg.body)
        center.setContentsMargins(0, 0, 0, 0)
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(580)
        center.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter)
        center.addStretch(1)
        v = QVBoxLayout(card)
        v.setContentsMargins(26, 24, 26, 22)
        v.setSpacing(12)

        head = QLabel(self.tr("Edit DNS:" if edit_name else "Enter Custom DNS Servers:"))
        head.setObjectName("H1")
        head.setWordWrap(True)
        v.addWidget(head)
        v.addSpacing(4)

        def field(placeholder):
            e = SmartLineEdit(self.tr, self.tr(placeholder))
            e.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            return e

        name_entry = field("Custom DNS Name (e.g., My DNS)")
        primary_entry = field("Primary IPv4 (e.g., 8.8.8.8)")
        secondary_entry = field("Secondary IPv4 (Optional)")
        primary_ipv6_entry = field("Primary IPv6 (Optional)")
        secondary_ipv6_entry = field("Secondary IPv6 (Optional)")
        v.addWidget(name_entry)
        v.addWidget(primary_entry)
        v.addWidget(secondary_entry)

        def collapsible(title):
            """A button that shows or hides an optional section (closed by default)."""
            text = self.tr(title).rstrip(":")
            toggle = make_button(f"{text}  ▾", "soft")
            toggle.setCheckable(True)
            toggle.setAutoDefault(False)
            box = QWidget()
            inner = QVBoxLayout(box)
            inner.setContentsMargins(0, 0, 0, 0)
            inner.setSpacing(10)
            box.hide()

            def flip(is_open):
                box.setVisible(is_open)
                toggle.setText(f"{text}  {'▴' if is_open else '▾'}")

            toggle.toggled.connect(flip)
            v.addWidget(toggle)
            v.addWidget(box)
            inner.toggle = toggle
            return inner

        ipv6_box = collapsible("IPv6 addresses (optional)")
        ipv6_box.addWidget(primary_ipv6_entry)
        ipv6_box.addWidget(secondary_ipv6_entry)

        save_btn = make_button(self.tr("Save DNS"), "primary", "check")
        save_btn.setDefault(True)
        save_btn.clicked.connect(lambda: self.add_custom_dns(
            name_entry.text(), primary_entry.text(), secondary_entry.text(),
            primary_ipv6_entry.text(), secondary_ipv6_entry.text(), edit_name, category))
        for e in (name_entry, primary_entry, secondary_entry, primary_ipv6_entry, secondary_ipv6_entry):
            e.returnPressed.connect(save_btn.click)
        v.addSpacing(4)
        v.addWidget(save_btn)

        backup_box = collapsible("Backup & Restore:")
        actions = QHBoxLayout()
        actions.setSpacing(10)
        export_btn = make_button(self.tr("Export JSON"), "soft", "upload")
        import_btn = make_button(self.tr("Import JSON"), "soft", "download")
        export_btn.clicked.connect(self.export_custom_dns)
        import_btn.clicked.connect(self.import_custom_dns)
        actions.addWidget(export_btn, 1)
        actions.addWidget(import_btn, 1)
        backup_box.addLayout(actions)

        if edit_name:
            values = (list(self.dns_servers[category].get(edit_name, [])) + [""] * 4)[:4]
            name_entry.setText(edit_name)
            for entry, value in zip((primary_entry, secondary_entry, primary_ipv6_entry, secondary_ipv6_entry), values):
                entry.setText(value)
            if values[2] or values[3]:
                ipv6_box.toggle.setChecked(True)

        self.add_dns_window = dlg
        dlg.show()
        name_entry.setFocus()

    def export_custom_dns(self):
        """Exports custom DNS servers to a JSON file."""
        parent = getattr(self, "add_dns_window", None)
        if not self.dns_servers.get("Custom"):
            self.msg_info(self.tr("Export"), self.tr("No custom DNS servers found to export."), parent)
            return
        filepath, _ = QFileDialog.getSaveFileName(
            parent, self.tr("Export Custom DNS"), "IranDNSSwitcher_Backup.json", "JSON Files (*.json)")
        if filepath:
            if not filepath.lower().endswith(".json"):
                filepath += ".json"
            try:
                write_json_atomic(filepath, self.dns_servers["Custom"], indent=4)
                self.log(f"Exported custom DNS to: {filepath}")
                self.msg_success(self.tr("Export Successful"),
                                 self.tr("Custom DNS successfully exported to:\n{path}").format(path=filepath), parent)
            except Exception as e:
                self.log(f"Export failed: {e}")
                self.msg_error(self.tr("Export Failed"), self.tr("Failed to export custom DNS:\n{e}").format(e=e), parent)

    def import_custom_dns(self):
        """Imports custom DNS servers from a JSON file."""
        parent = getattr(self, "add_dns_window", None)
        filepath, _ = QFileDialog.getOpenFileName(parent, self.tr("Import Custom DNS"), "", "JSON Files (*.json)")
        if filepath:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    imported_data = json.load(f)
                if not isinstance(imported_data, dict):
                    raise ValueError("Invalid format. Expected a dictionary structure.")
                added_count = skipped = 0
                for name, ips in imported_data.items():
                    try:
                        ips = clean_dns_entry(ips)
                    except ValueError as e:
                        skipped += 1
                        self.log(f"Skipped invalid DNS entry {name!r}: {e}")
                        continue
                    if name not in self.dns_servers["Custom"]:
                        self.dns_servers["Custom"][name] = ips
                        added_count += 1
                        self.log(f"Imported custom DNS: {name} -> {ips}")
                note = "\n\n" + self.tr("Invalid entries skipped: {count}", count=skipped) if skipped else ""
                if added_count > 0:
                    self.save_custom_dns()
                    if self.current_category == "Custom":
                        self.display_dns_for_category("Custom")
                    self.msg_success(self.tr("Import Successful"),
                                     self.tr("Successfully imported {count} new DNS entries.").format(count=added_count) + note, parent)
                elif skipped and skipped == len(imported_data):
                    self.msg_error(self.tr("Import Failed"), note.strip(), parent)
                else:
                    self.msg_info(self.tr("Import Info"),
                                  self.tr("No new DNS entries were found. All entries in the file already exist.") + note, parent)
            except Exception as e:
                self.log(f"Import failed: {e}")
                self.msg_error(self.tr("Import Failed"),
                               self.tr("Failed to import custom DNS. Ensure it's a valid JSON file.\nError: {e}").format(e=e), parent)

    def add_custom_dns(self, custom_name, primary_dns, secondary_dns, primary_ipv6="", secondary_ipv6="", original=None, category="Custom"):
        """Validates and adds the new custom DNS to the list."""
        win = getattr(self, "add_dns_window", None)
        custom_name = custom_name.strip()
        primary_dns = primary_dns.strip()
        secondary_dns = secondary_dns.strip()
        primary_ipv6 = primary_ipv6.strip()
        secondary_ipv6 = secondary_ipv6.strip()

        if not primary_dns and not primary_ipv6:
            self.msg_error(self.tr("Input Error"), self.tr("Primary IP (IPv4 or IPv6) cannot be empty."), win)
            return
        checked = []
        for ip, version, message in (
                (primary_dns, 4, "The primary IPv4 address '{ip}' is not valid."),
                (secondary_dns, 4, "The secondary IPv4 address '{ip}' is not valid."),
                (primary_ipv6, 6, "The primary IPv6 address '{ip}' is not valid."),
                (secondary_ipv6, 6, "The secondary IPv6 address '{ip}' is not valid.")):
            try:
                checked.append(clean_ip(ip, version))
            except ValueError:
                self.msg_error(self.tr("Invalid IP"), self.tr(message).format(ip=ip), win)
                return
        primary_dns, secondary_dns, primary_ipv6, secondary_ipv6 = checked

        for ip in (primary_dns, secondary_dns, primary_ipv6, secondary_ipv6):
            if ip and ipaddress.ip_address(ip).is_unspecified:     # 0.0.0.0 or ::
                self.msg_error(self.tr("Invalid IP"), ip, win)
                return

        if not custom_name:
            ip_for_name = primary_dns if primary_dns else primary_ipv6
            custom_name = f"Custom ({ip_for_name})"

        if custom_name != original and custom_name in self.dns_servers[category]:
            self.msg_warn(self.tr("DNS Exists"),
                          self.tr("A DNS with the name '{name}' already exists in Custom DNS.").format(name=custom_name), win)
            return

        values = [primary_dns, secondary_dns, primary_ipv6, secondary_ipv6]
        custom = self.dns_servers[category]
        if original in custom:
            # keep the card's position, favorite star and recent entry after a rename
            self.dns_servers[category] = {
                (custom_name if n == original else n): (values if n == original else v)
                for n, v in custom.items()}
            self.favorites = [f"{category}/{custom_name}" if k == f"{category}/{original}" else k for k in self.favorites]
            self.recent_dns = [f"{category}/{custom_name}" if k == f"{category}/{original}" else k
                               for k in self.recent_dns]
            self.save_settings()
            smart_dns.dns_changed(self, f"{category}/{original}", f"{category}/{custom_name}")
        else:
            custom[custom_name] = values
        self._save_dns_category(category)
        self.display_dns_for_category(category)
        self.log(f"Custom DNS '{custom_name}' added with values: {primary_dns}, {secondary_dns}, {primary_ipv6}, {secondary_ipv6}")

        if win is not None:
            try:
                win.close()
            except RuntimeError:
                pass
        message = "DNS '{name}' has been updated." if original else "DNS '{name}' has been added to the list."
        self.msg_success(self.tr("Success"), self.tr(message).format(name=custom_name))

    def delete_custom_dns(self, dns_name, category="Custom"):
        """Deletes an entry. "Update DNS List" brings built-in ones back."""
        if self.ask_yes_no(self.tr("Confirm Deletion"),
                           self.tr("Are you sure you want to delete '{name}'?").format(name=dns_name)):
            if dns_name in self.dns_servers[category]:
                del self.dns_servers[category][dns_name]
                if self._is_favorite(category, dns_name):
                    self.favorites.remove(f"{category}/{dns_name}")
                    self.save_settings()
                self._save_dns_category(category)
                key = f"{category}/{dns_name}"
                if key in self.recent_dns:
                    self.recent_dns.remove(key)
                    self.save_settings()
                sites = smart_dns.dns_changed(self, key, None)
                self.display_dns_for_category(category)
                self.log(f"Custom DNS '{dns_name}' has been deleted.")
                if sites:
                    self.msg_warn(self.tr("Smart DNS"), self.tr(
                        "Smart DNS rules for these sites were removed:\n{sites}", sites="\n".join(sites)))

    # ------------------------------------------------------------ DNS file I/O
    def _inject_missing_ipv6(self, dns_dict, category_name):
        """Injects missing IPv6 addresses from DEFAULT_DNS_SERVERS into a loaded DNS dict."""
        injected_count = 0
        for dns_name, ips in dns_dict.items():
            if dns_name in self.DEFAULT_DNS_SERVERS.get(category_name, {}):
                default_ips = self.DEFAULT_DNS_SERVERS[category_name][dns_name]
                if len(default_ips) > 2 and len(ips) <= 2:
                    ips.extend(default_ips[2:])
                    injected_count += 1
        if injected_count > 0:
            self.log(f"IPv6 inject: added missing IPv6 to {injected_count} entries in '{category_name}'.")

    def _keep_damaged_file(self, path):
        backup = f"{path}.damaged-{datetime.now():%Y%m%d-%H%M%S}"
        try:
            os.replace(path, backup)
            self.log(f"Damaged file kept as: {backup}")
            return True
        except OSError as e:
            self.log(f"Could not back up damaged file {path}: {e}")
            return False

    def load_main_dns_list(self):
        """Loads the main DNS list from a local file, or uses defaults if not found."""
        self.log("Loading main DNS list...")
        try:
            if os.path.exists(self.dns_list_file):
                with open(self.dns_list_file, "r") as f:
                    loaded_dns = json.load(f)
                    if "Iranian" in loaded_dns and "Foreign" in loaded_dns:
                        self.dns_servers["Iranian"] = loaded_dns["Iranian"]
                        self.dns_servers["Foreign"] = loaded_dns["Foreign"]
                        marker = self.dns_list_file + ".added4"
                        if not os.path.exists(marker):      # once, so deleting them sticks
                            for name in ("AdGuard", "Cloudflare Family", "CleanBrowsing Family", "DNS.SB"):
                                self.dns_servers["Foreign"].setdefault(name, self.DEFAULT_DNS_SERVERS["Foreign"][name])
                            self.save_main_dns_list()
                            open(marker, "w").close()
                        self._inject_missing_ipv6(self.dns_servers["Iranian"], "Iranian")
                        self._inject_missing_ipv6(self.dns_servers["Foreign"], "Foreign")
                        clean_dns_lists(self.dns_servers["Iranian"], self.dns_servers["Foreign"])
                        self.log(f"Successfully loaded main DNS list from {self.dns_list_file}")
                        return
            self.log("Main DNS list file not found or invalid. Using default list.")
            self.dns_servers["Iranian"] = copy.deepcopy(self.DEFAULT_DNS_SERVERS["Iranian"])
            self.dns_servers["Foreign"] = copy.deepcopy(self.DEFAULT_DNS_SERVERS["Foreign"])
        except (json.JSONDecodeError, IOError) as e:
            self.log(f"Could not load main DNS file, using defaults: {e}")
            self.dns_servers["Iranian"] = copy.deepcopy(self.DEFAULT_DNS_SERVERS["Iranian"])
            self.dns_servers["Foreign"] = copy.deepcopy(self.DEFAULT_DNS_SERVERS["Foreign"])

    def load_custom_dns(self):
        """Loads custom DNS entries from the save file."""
        self.log("Loading custom DNS from file...")
        self.dns_servers["Custom"] = {}
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, "r") as f:
                    custom_dns = json.load(f)
                    if not isinstance(custom_dns, dict):
                        raise ValueError("not a dictionary")
                valid = {}
                for name, ips in custom_dns.items():
                    try:
                        valid[name] = clean_dns_entry(ips)
                    except ValueError as e:
                        self.log(f"Skipped invalid DNS entry {name!r}: {e}")
                self.dns_servers["Custom"] = valid
                self.log(f"Successfully loaded {len(valid)} custom DNS entries.")
                # keep the original file before rewriting it without the bad entries
                if len(valid) < len(custom_dns) and self._keep_damaged_file(self.save_file):
                    self.save_custom_dns()
            else:
                self.log("Custom DNS file does not exist. No entries loaded.")
        except ValueError as e:
            self.log(f"Custom DNS file is damaged: {e}")
            self._keep_damaged_file(self.save_file)
        except OSError as e:
            self.log(f"Could not load custom DNS file: {e}")

    def _save_dns_category(self, category):
        if category == "Custom":
            self.save_custom_dns()
        else:
            self.save_main_dns_list()

    def save_main_dns_list(self):
        """Saves the current Iranian and Foreign DNS lists to a local file."""
        self.log("Saving main DNS list to file...")
        try:
            data_to_save = {"Iranian": self.dns_servers.get("Iranian", {}),
                            "Foreign": self.dns_servers.get("Foreign", {})}
            write_json_atomic(self.dns_list_file, data_to_save, indent=4)
            self.log("Successfully saved main DNS list.")
        except IOError as e:
            self.log(f"Could not save main DNS list file: {e}")

    def save_custom_dns(self):
        """Saves custom DNS entries to the save file."""
        self.log("Saving custom DNS entries to file...")
        try:
            write_json_atomic(self.save_file, self.dns_servers["Custom"], indent=4)
            self.log(f"Successfully saved {len(self.dns_servers['Custom'])} custom DNS entries.")
        except IOError as e:
            self.log(f"Could not save custom DNS file: {e}")

    # ------------------------------------------------------------- apply DNS
    def change_dns(self, category, dns_name):
        if category == "auto":
            dns_servers_list = ["auto"]
        else:
            dns_servers_list = self.dns_servers[category][dns_name]
        self._apply_dns_settings(dns_name, dns_servers_list)

    def _apply_dns_settings(self, dns_name, dns_servers_list):
        """Core logic to apply DNS settings for both predefined and custom DNS."""
        if not self.is_admin():
            response = self.ask_yes_no(
                self.tr("Administrator Access Required"),
                self.tr("This application needs administrator privileges to change DNS settings.\n\nWould you like to restart as administrator?"))
            if response and self.run_as_admin():
                self._quit_app()
            return

        if self.smart.active:
            self.msg_warn(self.tr("Smart DNS"), self.tr("Turn off Smart DNS first."))
            return

        if self._busy:
            self.log("A DNS change is already in progress; ignoring the new request.")
            return
        self._busy = True
        threading.Thread(target=self._apply_dns_worker, args=(dns_name, dns_servers_list), daemon=True).start()

    def _apply_dns_worker(self, dns_name, dns_servers_list):
        # the list object itself tells which category was picked
        key = next((f"{c}/{n}" for c, servers in self.dns_servers.items()
                    for n, values in servers.items() if values is dns_servers_list), None)
        self._applying_key = key
        try:
            interface_name = self.get_network_interface()
            if not interface_name:
                self.ui(self.set_status, self.tr("✗ Error: No active network interface found"), "error")
                return
            self.log(f"Attempting to change DNS to '{dns_name}' for interface '{interface_name}'")
            self.ui(self.set_status,
                    self.tr("Changing to {name} for '{interface}'...").format(name=dns_name, interface=interface_name), "warning")
            self._apply_dns_settings_threaded_logic(dns_name, dns_servers_list, interface_name)
        except Exception as e:
            self.log(f"An unexpected error occurred during DNS change preparation: {e}")
            self.ui(self.msg_error, self.tr("Error"), self.tr("An unexpected error occurred:\n{e}").format(e=str(e)))
            self.ui(self.set_status, self.tr("✗ Unexpected error during DNS change"), "error")
        finally:
            self._busy = False

    def _netsh(self, cmd, log_it=True):
        if log_it:
            self.log(f"Executing command: {cmd}")
        return run_cmd(cmd)

    def _missing_dns(self, family, interface_name, expected):
        """Reads the adapter's DNS back and returns the expected addresses that are not set."""
        output = run_cmd(f'netsh interface {family} show dns name="{interface_name}"', timeout=10).stdout

        def norm(text):
            try:
                return ipaddress.ip_address(text.split("%")[0])
            except ValueError:
                return None

        present = {norm(line.split()[-1]) for line in output.splitlines() if line.split()}
        return [ip for ip in expected if ip and norm(ip) not in present]

    def _enable_doh(self, ips):
        """Turns DoH on where a DoH address is known; returns the note for the success message."""
        known = [ip for ip in ips if ip in self.KNOWN_DOH]
        if not known:
            return self.tr("\n\n⚠️ No DoH address is known for this DNS, so it is not encrypted")
        self.doh_applied = True               # remembered first, so a partial failure is undone later
        self.ui(self.save_settings)
        try:
            run_powershell(doh_enable_script(known), timeout=60)
        except Exception as e:
            self.log(f"DoH failed: {e}")
            return self.tr("\n\n⚠️ DoH could not be enabled")
        if len(known) < len(ips):
            return self.tr("\n\n⚠️ DoH is set for only some of these addresses: {ips}", ips=", ".join(known))
        return self.tr("\n\n🔒 DoH is set, without unencrypted fallback")

    def _release_doh(self):
        if not self.doh_applied:
            return
        try:
            run_powershell(doh_release_script(), timeout=90)
        except Exception as e:                # tried again at the next DNS change
            self.log(f"Could not turn DoH off: {e}")
            return
        self.doh_applied = False
        self.ui(self.save_settings)

    def _report_dns_failure(self, detail):
        self.log(f"DNS change failed: {detail}")
        self.ui(self.set_status, self.tr("✗ DNS was not changed"), "error")
        self.ui(self.msg_error, self.tr("Error"), self.tr(
            "DNS was not applied. Run as administrator and check the selected network adapter.\n\n{detail}"
        ).format(detail=detail))

    def _apply_dns_settings_threaded_logic(self, dns_name, dns_servers_list, interface_name):
        try:
            primary_ipv4 = dns_servers_list[0] if len(dns_servers_list) > 0 else ""
            secondary_ipv4 = dns_servers_list[1] if len(dns_servers_list) > 1 else ""
            primary_ipv6 = dns_servers_list[2] if len(dns_servers_list) > 2 else ""
            secondary_ipv6 = dns_servers_list[3] if len(dns_servers_list) > 3 else ""
            is_ipv6_enabled = self.ipv6_enabled
            doh_enabled = self.doh_enabled

            # Security: these values end up in admin shell commands, so only real IPs may pass
            if primary_ipv4 != "auto":
                try:
                    primary_ipv4, secondary_ipv4 = (clean_ip(x, 4) for x in (primary_ipv4, secondary_ipv4))
                    primary_ipv6, secondary_ipv6 = (clean_ip(x, 6) for x in (primary_ipv6, secondary_ipv6))
                except ValueError as e:
                    self._report_dns_failure(f"Invalid DNS address: {e}")
                    return

            if primary_ipv4 == "auto":
                # Clear IPv4 static and set DHCP
                self._netsh(f'netsh interface ipv4 delete dnsserver "{interface_name}" all')
                result = self._netsh(f'netsh interface ipv4 set dns name="{interface_name}" source=dhcp')
                # netsh can report an error when DHCP is already on, so check the real state too
                if result.returncode != 0 and "DHCP" not in run_cmd(
                        f'netsh interface ipv4 show dns name="{interface_name}"', timeout=10).stdout:
                    self._report_dns_failure(result.stdout.strip())
                    return
                # Clear IPv6 static and set DHCP
                self._netsh(f'netsh interface ipv6 delete dnsserver "{interface_name}" all')
                self._netsh(f'netsh interface ipv6 set dns name="{interface_name}" source=dhcp')
                self._release_doh()

                self.ui(self.set_status,
                        self.tr("✓ DNS for '{interface}' set to Default (DHCP)").format(interface=interface_name), "success")
                self.log(f"DNS for '{interface_name}' successfully set to Default (DHCP).")
                self.ui(self.msg_success, self.tr("Success"),
                        self.tr("DNS successfully set to Default (DHCP) for interface '{interface}'").format(interface=interface_name))
            else:
                # 1. First, clear and apply IPv4
                self._netsh(f'netsh interface ipv4 delete dnsserver "{interface_name}" all', log_it=False)
                if primary_ipv4:
                    self._netsh(f'netsh interface ipv4 set dns name="{interface_name}" static {primary_ipv4}')
                    if secondary_ipv4:
                        self._netsh(f'netsh interface ipv4 add dns name="{interface_name}" addr={secondary_ipv4} index=2')
                else:
                    self._netsh(f'netsh interface ipv4 set dns name="{interface_name}" source=dhcp')

                # 2. Handling IPv6 with Anti-Leak
                if is_ipv6_enabled:
                    self._netsh(f'netsh interface ipv6 delete dnsserver "{interface_name}" all', log_it=False)
                    if primary_ipv6:
                        self._netsh(f'netsh interface ipv6 set dns name="{interface_name}" static {primary_ipv6}')
                        if secondary_ipv6:
                            self._netsh(f'netsh interface ipv6 add dns name="{interface_name}" addr={secondary_ipv6} index=2')
                    else:
                        self.log("Anti-Leak: pointing IPv6 DNS to ::1")
                        self._netsh(f'netsh interface ipv6 set dns name="{interface_name}" static ::1')
                else:
                    # an earlier choice (or ::1) would otherwise stay in use next to the new DNS
                    self._netsh(f'netsh interface ipv6 delete dnsserver "{interface_name}" all', log_it=False)
                    self._netsh(f'netsh interface ipv6 set dns name="{interface_name}" source=dhcp')

                # 4. Verify what the system really has now
                missing_v4 = self._missing_dns("ipv4", interface_name, [primary_ipv4, secondary_ipv4])
                missing_v6 = []
                if is_ipv6_enabled:
                    expected_v6 = [primary_ipv6, secondary_ipv6] if primary_ipv6 else ["::1"]
                    missing_v6 = self._missing_dns("ipv6", interface_name, expected_v6)
                if missing_v4 or (missing_v6 and not primary_ipv4):
                    self._report_dns_failure(", ".join(missing_v4 + missing_v6))
                    return

                # 5. DoH for the addresses that are now in use
                doh_note = ""
                if doh_enabled:
                    used = [primary_ipv4, secondary_ipv4]
                    if is_ipv6_enabled:
                        used += [primary_ipv6, secondary_ipv6]
                    doh_note = self._enable_doh([ip for ip in used if ip])
                else:
                    self._release_doh()

                self._netsh("ipconfig /flushdns")

                self.ui(self.set_status,
                        self.tr("✓ DNS for '{interface}' changed to {name}").format(interface=interface_name, name=dns_name), "success")
                self.log(f"DNS for '{interface_name}' successfully changed to {dns_name}.")

                success_message = self.tr("DNS successfully changed to {name} for interface '{interface}'\n\nIPv4: {ip}").format(
                    name=dns_name, interface=interface_name, ip=primary_ipv4 or "Auto (DHCP)")
                if secondary_ipv4:
                    success_message += f", {secondary_ipv4}"
                if missing_v6:
                    success_message += self.tr("\n⚠️ IPv6 settings were not applied")
                elif is_ipv6_enabled and primary_ipv6:
                    success_message += f"\nIPv6: {primary_ipv6}"
                    if secondary_ipv6:
                        success_message += f", {secondary_ipv6}"
                elif is_ipv6_enabled and not primary_ipv6:
                    success_message += self.tr("\n(IPv6 Blocked to prevent DNS Leak)")
                success_message += doh_note
                if getattr(self, "_applying_key", None):
                    self.ui(self._remember_dns, self._applying_key)
                self.ui(self.msg_success, self.tr("Success"), success_message)

        except Exception as e:
            self.log(f"An unexpected error occurred during DNS change: {e}")
            self.ui(self.msg_error, self.tr("Error"), self.tr("An unexpected error occurred during DNS change:\n{e}").format(e=str(e)))
            self.ui(self.set_status, self.tr("✗ Unexpected error during DNS change"), "error")

    # ------------------------------------------------------- show current DNS
    def show_current_dns(self):
        self.set_status(self.tr("Current DNS Status") + "...", "warning")
        threading.Thread(target=self._show_current_dns_worker, daemon=True).start()

    def _find_dns_names(self, ipv4_servers, ipv6_servers):
        """Names of the listed DNS services that match the system's current servers."""
        def norm(ip):
            try:
                return socket.inet_pton(socket.AF_INET6 if ":" in ip else socket.AF_INET, ip)
            except (OSError, ValueError):
                return ip

        current = [norm(ip) for ip in ipv4_servers + ipv6_servers]
        first = {norm(servers[0]) for servers in (ipv4_servers, ipv6_servers) if servers}
        scores = {}
        for dns_list in self.dns_servers.values():
            for name, values in dns_list.items():
                # The service's primary address must be the system's primary one.
                primaries = [norm(values[i]) for i in (0, 2) if len(values) > i and values[i]]
                if any(ip in first for ip in primaries):
                    scores[name] = sum(norm(v) in current for v in values if v)
        best = max(scores.values(), default=0)
        return [name for name, score in scores.items() if score == best]

    def _show_current_dns_worker(self):
        try:
            interface_name = self.get_network_interface()
            if not interface_name:
                self.ui(self.set_status, self.tr("✗ Error: No active network interface found"), "error")
                return

            ipv4_servers = []
            ipv6_servers = []

            cmd_v4 = f'netsh interface ipv4 show dns name="{interface_name}"'
            self.log(f"Executing command: {cmd_v4}")
            try:
                res_v4 = run_cmd(cmd_v4, timeout=5)
                for line in res_v4.stdout.split("\n"):
                    parts = line.split()
                    if parts:
                        ip_candidate = parts[-1]
                        if self.is_valid_ip(ip_candidate) and ip_candidate not in ipv4_servers:
                            ipv4_servers.append(ip_candidate)
            except subprocess.TimeoutExpired:
                self.log("Command to show IPv4 DNS timed out.")

            cmd_v6 = f'netsh interface ipv6 show dns name="{interface_name}"'
            self.log(f"Executing command: {cmd_v6}")
            try:
                res_v6 = run_cmd(cmd_v6, timeout=5)
                for line in res_v6.stdout.split("\n"):
                    parts = line.split()
                    if parts:
                        ip_candidate = parts[-1]
                        if self.is_valid_ipv6(ip_candidate) and ip_candidate not in ipv6_servers:
                            ipv6_servers.append(ip_candidate)
            except subprocess.TimeoutExpired:
                self.log("Command to show IPv6 DNS timed out.")

            doh = {}                  # address -> may it fall back to plain DNS
            if ipv4_servers or ipv6_servers:
                try:
                    lines = run_powershell(
                        "Get-DnsClientDohServerAddress | ForEach-Object "
                        "{\"$($_.ServerAddress)|$($_.AutoUpgrade)|$($_.AllowFallbackToUdp)\"}")
                    for line in lines:
                        ip, upgrade, fallback = line.split("|")
                        if upgrade == "True":
                            doh[ipaddress.ip_address(ip)] = fallback == "True"
                except Exception as e:        # Windows 10 has no DoH commands
                    self.log(f"Failed to check DoH status: {e}")
            doh_ips = [ip for ip in ipv4_servers + ipv6_servers
                       if ipaddress.ip_address(ip.split("%")[0]) in doh]

            dns_info = self.tr("Current DNS Servers for '{interface}':\n\n").format(interface=interface_name)
            if ipv4_servers or ipv6_servers:
                names = self._find_dns_names(ipv4_servers, ipv6_servers)
                name = " / ".join(names) if names else self.tr("Unknown (not in the list)")
                dns_info += self.tr("DNS name: {name}\n\n").format(name=name)
            if ipv4_servers:
                dns_info += self.tr("IPv4 Servers:\n")
                for i, ip in enumerate(ipv4_servers):
                    label = self.tr("Primary") if i == 0 else self.tr("Secondary") if i == 1 else f"DNS {i+1}"
                    doh_mark = " 🔒 (DoH)" if ip in doh_ips else ""
                    dns_info += self.tr("  • {label}: {ip}{doh}\n").format(label=label, ip=ip, doh=doh_mark)
                dns_info += "\n"
            if ipv6_servers:
                dns_info += self.tr("IPv6 Servers:\n")
                for i, ip in enumerate(ipv6_servers):
                    label = self.tr("Primary") if i == 0 else self.tr("Secondary") if i == 1 else f"DNS {i+1}"
                    doh_mark = " 🔒 (DoH)" if ip in doh_ips else ""
                    dns_info += self.tr("  • {label}: {ip}{doh}\n").format(label=label, ip=ip, doh=doh_mark)
                dns_info += "\n"
            if not ipv4_servers and not ipv6_servers:
                dns_info += self.tr("DNS servers configured automatically through DHCP or no static DNS specified.\n\n")
            if doh_ips:
                dns_info += "-" * 30 + "\n"
                dns_info += self.tr("🔒 Windows is set to use DoH for the marked servers\n")
                if any(doh[ipaddress.ip_address(ip.split("%")[0])] for ip in doh_ips):
                    dns_info += self.tr("It may fall back to unencrypted DNS.\n")

            self.log("Showing current DNS info.")
            self.ui(self.set_status, self.tr("Ready to change DNS"), "success")
            self.ui(self.msg_info, self.tr("Current DNS Status"), dns_info.rstrip())
        except Exception as e:
            self.log(f"Failed to get DNS information: {e}")
            self.ui(self.msg_error, self.tr("Error"), self.tr("Failed to get DNS information:\n{e}").format(e=str(e)))
            self.ui(self.set_status, self.tr("Ready to change DNS"), "success")

    # ============================================================================
    #  SETTINGS, STARTUP, AND TRAY
    # ============================================================================
    def closeEvent(self, event):
        """Handles the window close event based on settings."""
        if self._force_quit:
            event.accept()
            return
        if self.tray_enabled:
            event.ignore()
            self.hide_window_to_tray()
        else:
            if self.ask_yes_no(self.tr("Confirm Exit"), self.tr("Are you sure you want to exit?")):
                self.log("Application closing normally.")
                event.accept()
                self._quit_app()
            else:
                self.log("Exit cancelled by user.")
                event.ignore()

    def stop_smart_mode(self):
        try:
            self.smart.disable()
        except Exception as e:      # the watchdog and the startup task try again
            self.log(f"Smart mode restore failed: {e}")

    def _quit_app(self):
        self._force_quit = True
        self.stop_smart_mode()
        if self.tray is not None:
            self.tray.hide()
        QApplication.instance().quit()

    def load_settings(self):
        """Loads settings from the settings file."""
        self.log("Loading application settings...")
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, "r") as f:
                    settings = json.load(f)
                self.startup_enabled = bool(settings.get("run_on_startup", False))
                self.tray_enabled = bool(settings.get("minimize_to_tray", False))
                recent = settings.get("recent_dns", [])
                self.recent_dns = [n for n in recent if isinstance(n, str)] if isinstance(recent, list) else []
                favorites = settings.get("favorites", [])
                self.favorites = [n for n in favorites if isinstance(n, str)] if isinstance(favorites, list) else []
                if "Irancell" not in self.dns_servers.get("Iranian", {}):
                    self.favorites = ["Foreign/Hurricane Electric" if n == "Iranian/Irancell" else n
                                      for n in self.favorites]
                    recent = ["Hurricane Electric" if n == "Irancell" else n for n in self.recent_dns]
                    self.recent_dns = recent
                keys = []
                for entry in self.recent_dns:
                    if not self._dns_by_key(entry):      # same order the old tray menu used
                        entry = next((f"{c}/{entry}" for c in reversed(CATEGORIES)
                                      if entry in self.dns_servers.get(c, {})), None)
                    if entry:
                        keys.append(entry)
                self.recent_dns = keys
                sites = settings.get("saved_sites", [])
                self.saved_sites = [n for n in sites if isinstance(n, str)] if isinstance(sites, list) else []
                self.admin_enabled = bool(settings.get("run_as_admin", False))
                self.ipv6_enabled = bool(settings.get("enable_ipv6", False))
                self.doh_enabled = bool(settings.get("enable_doh", False))
                self.doh_applied = bool(settings.get("doh_applied", self.doh_enabled))
                theme = settings.get("theme", "Dark")
                self.theme = theme if theme in PALETTES else "Dark"
                lang = settings.get("language", "English")
                self.language = lang if lang in ("English", "Persian") else "English"
                self.log("Settings loaded successfully.")
            else:
                self.log("Settings file not found, using default settings (False).")
        except (ValueError, OSError, AttributeError) as e:
            self.log(f"Could not load settings file, using defaults: {e}")
            if not isinstance(e, OSError):
                self._keep_damaged_file(self.settings_file)
            self.theme = "Dark"
            self.language = "English"

    def save_settings(self):
        """Saves current settings to the file."""
        self.log("Saving application settings...")
        try:
            settings = {
                "run_on_startup": self.startup_enabled,
                "minimize_to_tray": self.tray_enabled,
                "run_as_admin": self.admin_enabled,
                "recent_dns": self.recent_dns,
                "favorites": self.favorites,
                "saved_sites": self.saved_sites,
                "enable_ipv6": self.ipv6_enabled,
                "enable_doh": self.doh_enabled,
                "doh_applied": self.doh_applied,
                "theme": self.theme,
                "language": self.language,
            }
            write_json_atomic(self.settings_file, settings, indent=4)
            self.log("Settings saved successfully.")
        except IOError as e:
            self.log(f"Could not save settings file: {e}")

    def apply_initial_settings(self):
        """Syncs settings on application start."""
        self.log("Applying initial settings...")
        is_in_registry = self._is_in_startup()
        self.startup_enabled = is_in_registry
        self.sw_startup.set_checked_silent(is_in_registry)
        self.save_settings()
        self.log(f"Startup (from registry): {'Enabled' if is_in_registry else 'Disabled'}")
        self._sync_tray_icon()
        self.log(f"Minimize to Tray (from file): {'Enabled' if self.tray_enabled else 'Disabled'}")
        self.update_ui_texts()

    # ---- switch handlers
    def _on_startup_toggled(self, checked):
        self.startup_enabled = checked
        self.toggle_startup()

    def _on_tray_toggled(self, checked):
        self.tray_enabled = checked
        self._sync_tray_icon()
        self.save_settings()

    def _on_admin_toggled(self, checked):
        self.admin_enabled = checked
        self.save_settings()

    def _on_ipv6_toggled(self, checked):
        self.ipv6_enabled = checked
        self.save_settings()

    def _on_doh_toggled(self, checked):
        self.doh_enabled = checked
        if not checked:
            self.doh_applied = True       # also covers entries left by older versions
        self.save_settings()
        if not checked and self.is_admin() and not self._busy:
            self._busy = True
            threading.Thread(target=self._release_doh_worker, daemon=True).start()

    def _release_doh_worker(self):
        try:
            self._release_doh()
        finally:
            self._busy = False

    # ---- startup (registry)
    def _get_app_path(self):
        """Gets the correct path for the executable, works for frozen (.exe) and scripts (.py)."""
        if getattr(sys, "frozen", False):
            return f'"{sys.executable}"'
        return f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}"'

    def add_to_startup(self):
        """Adds the application to Windows startup via registry. No admin required for HKCU."""
        app_name = "IranDNSSwitcher"
        app_path = self._get_app_path()
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as registry_key:
                winreg.SetValueEx(registry_key, app_name, 0, winreg.REG_SZ, app_path)
            self.log(f"Application added to startup: {app_path}")
            return True
        except Exception as e:
            self.log(f"Error adding to startup: {e}")
            self.msg_error(self.tr("Registry Error"), self.tr("Failed to add to startup:\n{e}").format(e=e))
            return False

    def remove_from_startup(self):
        """Removes the application from Windows startup. No admin required for HKCU."""
        app_name = "IranDNSSwitcher"
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as registry_key:
                winreg.DeleteValue(registry_key, app_name)
            self.log("Application removed from startup.")
            return True
        except FileNotFoundError:
            self.log("Startup entry not found, nothing to remove.")
            return True
        except Exception as e:
            self.log(f"Error removing from startup: {e}")
            self.msg_error(self.tr("Registry Error"), self.tr("Failed to remove from startup:\n{e}").format(e=e))
            return False

    def _is_in_startup(self):
        """Checks if the application is already in Windows startup."""
        app_name = "IranDNSSwitcher"
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as registry_key:
                winreg.QueryValueEx(registry_key, app_name)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            self.log(f"Error checking startup status: {e}")
            return False

    def toggle_startup(self):
        """Toggles the application's presence in Windows startup."""
        is_enabled = self.startup_enabled
        if is_enabled:
            self.log("User wants to enable startup.")
            success = self.add_to_startup()
        else:
            self.log("User wants to disable startup.")
            success = self.remove_from_startup()
        if success:
            self.save_settings()
        else:
            self.log("Startup toggle failed, reverting switch state.")
            self.startup_enabled = not is_enabled
            self.sw_startup.set_checked_silent(self.startup_enabled)

    # ---- system tray
    def _init_tray(self):
        self.tray = QSystemTrayIcon(self.app_icon, self)
        self.tray.setToolTip(APP_TITLE)
        self.tray_menu = styled_menu()
        self._fill_tray_menu()
        self.tray_menu.aboutToShow.connect(self._fill_tray_menu)
        self.tray.setContextMenu(self.tray_menu)
        self.tray.activated.connect(
            lambda reason: self.show_window_from_tray()
            if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick) else None)
        self._sync_tray_icon()

    TRAY_DNS_COUNT = 5

    def _remember_dns(self, key):
        self.recent_dns = ([key] + [k for k in self.recent_dns if k != key])[:self.TRAY_DNS_COUNT]
        self.save_settings()

    def _tray_dns_entries(self):
        """Favorites first, then recently used; free places are filled from the lists."""
        keys = list(dict.fromkeys(k for k in self.favorites + self.recent_dns if self._dns_by_key(k)))
        iranian = [f"Iranian/{n}" for n in self.dns_servers.get("Iranian", {})]
        foreign = [f"Foreign/{n}" for n in self.dns_servers.get("Foreign", {})]
        for key in iranian[:3] + foreign[:2] + iranian + foreign:
            if len(keys) >= self.TRAY_DNS_COUNT:
                break
            if key not in keys:
                keys.append(key)
        return [(k, self._dns_by_key(k)) for k in keys[:self.TRAY_DNS_COUNT]]

    def _fill_tray_menu(self):
        """Rebuilt on every opening, so it follows the language and the lists."""
        menu = self.tray_menu
        menu.clear()
        menu.addAction(self.tr("Show App")).triggered.connect(lambda _=False: self.show_window_from_tray())
        menu.addSeparator()
        for key, values in self._tray_dns_entries():
            action = menu.addAction(self._display_name(key))
            action.triggered.connect(
                lambda _=False, n=key.partition("/")[2], v=values: self._apply_dns_settings(n, v))
        menu.addAction(self.tr("Default DNS")).triggered.connect(
            lambda _=False: self.change_dns("auto", "Default (DHCP)"))
        menu.addSeparator()
        menu.addAction(self.tr("Exit")).triggered.connect(lambda _=False: self.exit_app_from_tray())

    def hide_window_to_tray(self):
        """Hides the main window and shows the system tray icon."""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.log("System tray not available; minimizing instead.")
            self.showMinimized()
            return
        self._fill_tray_menu()
        self.hide()
        self.tray.show()
        self.log("Window hidden to system tray.")

    def show_window_from_tray(self):
        """Shows the main window; the icon stays while the tray option is on."""
        self.log("Showing window from tray.")
        if not self.tray_enabled:
            self.tray.hide()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def exit_app_from_tray(self):
        """Exits the application from the tray menu."""
        self.log("Exit command received from tray icon.")
        self._quit_app()

    # ============================================================================
    #  URL SCANNER (SANCTION BYPASS)
    # ============================================================================
    def show_url_scanner_window(self):
        win = getattr(self, "url_scanner_window", None)
        if win is not None:
            try:
                if win.isVisible():
                    win.raise_()
                    win.activateWindow()
                    return
            except RuntimeError:
                pass

        dlg = ScannerDialog(self)
        self.url_scanner_window = dlg
        self.working_dns_combo = dlg.combo
        self.connect_working_btn = dlg.connect_btn
        dlg.scan_btn.clicked.connect(lambda: self.start_url_scan(dlg.url_entry.text(), dlg))
        dlg.url_entry.returnPressed.connect(dlg.scan_btn.click)
        dlg.stop_btn.clicked.connect(self.stop_url_scan)
        dlg.connect_btn.clicked.connect(self.connect_from_scanner)
        dlg.finished.connect(lambda: dlg.stop_flag.set())
        dlg.show(self.url_scanner_btn)
        dlg.url_entry.setFocus()

    def connect_from_scanner(self):
        key = self.working_dns_combo.currentData()
        if not key:
            return
        dns_name = key.partition("/")[2]
        dns_servers_list = self._dns_by_key(key)
        if dns_servers_list:
            win = getattr(self, "url_scanner_window", None)
            if win is not None:
                try:
                    win.close()
                except RuntimeError:
                    pass
            self._apply_dns_settings(dns_name, dns_servers_list)

    def stop_url_scan(self):
        """Sets the flag to stop the scanning process immediately."""
        dlg = getattr(self, "url_scanner_window", None)
        if dlg is not None:
            dlg.stop_flag.set()

    def start_url_scan(self, url, dlg):
        url = url.strip()
        if not url:
            dlg.url_entry.setProperty("invalid", True)
            repolish(dlg.url_entry)
            self.msg_warn(self.tr("Input Error"), self.tr("Please enter a valid URL."), dlg)
            return
        dlg.url_entry.setProperty("invalid", False)
        repolish(dlg.url_entry)

        servers_to_test = {}
        if dlg.chip_iranian.isChecked():
            servers_to_test.update({f"Iranian/{n}": v for n, v in self.dns_servers.get("Iranian", {}).items()})
        if dlg.chip_foreign.isChecked():
            servers_to_test.update({f"Foreign/{n}": v for n, v in self.dns_servers.get("Foreign", {}).items()})
        if dlg.chip_custom.isChecked():
            servers_to_test.update({f"Custom/{n}": v for n, v in self.dns_servers.get("Custom", {}).items()})

        if not servers_to_test:
            self.msg_warn(self.tr("Selection Error"), self.tr("Please select at least one DNS category to scan."), dlg)
            return

        dlg.stop_flag = threading.Event()
        dlg.begin_scan(len(servers_to_test))
        threading.Thread(target=self._scan_url_threaded, args=(url, dlg, servers_to_test), daemon=True).start()

    def _check_ip(self, ip, text_box, dlg):
        """Pings an IP address and checks whether its web ports accept a connection."""
        def show(message):
            self.ui(text_box.insert, "end", message)

        show(self.tr("Target IP: {ip}\n").format(ip=ip))
        if ip.startswith("10.10.34."):
            show(self.tr("❌ Filtered (block page IP: {ip})\n").format(ip=ip))
            return
        show(self.tr("Ping: {ping}\n").format(ping=self.ping_dns_server(ip)[1]))
        for port in (443, 80):
            if dlg.stop_flag.is_set():
                return
            try:
                with socket.create_connection((ip, port), timeout=4):
                    show(self.tr("✅ Port {port} is open\n").format(port=port))
            except OSError:
                show(self.tr("❌ Port {port} did not connect\n").format(port=port))

    def _rank_by_ping(self, names, servers):
        """Returns [(name, ping text)] for the working servers, lowest ping first."""
        if not names:
            return []
        ips = [servers[n][0] or servers[n][2] for n in names]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            pings = list(pool.map(self.ping_dns_server, ips))
        ordered = sorted(zip(names, pings), key=lambda item: item[1][0])
        return [(name, ping[1]) for name, ping in ordered]

    def _scan_url_threaded(self, url, dlg, servers_to_test):
        working_servers = []
        text_box = TextShim(dlg)
        target_ip = parse_ip(url)
        try:
            if target_ip:   # an IP needs no DNS, so test it directly
                self._check_ip(target_ip, text_box, dlg)
                return

            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            parsed_url = urllib.parse.urlparse(url)
            initial_domain = parsed_url.netloc
            if not initial_domain:
                initial_domain = url

            initial_domain = initial_domain.split(":")[0]

            self.ui(lambda: text_box.insert("end", self.tr("Target Domain: {domain}\n").format(domain=initial_domain)))
            self.ui(lambda: text_box.insert("end", "-" * 45 + "\n"))

            for _idx, (name, ips) in enumerate(servers_to_test.items()):
                self.ui(dlg.set_progress, _idx, len(servers_to_test))
                if dlg.stop_flag.is_set():
                    self.ui(lambda: text_box.insert("end", self.tr("⚠️ Scan stopped by user.\n")))
                    break

                primary_ip = ips[0] if ips[0] else (ips[2] if len(ips) > 2 else "")
                if not ips or not primary_ip:
                    continue
                
                self.ui(lambda n=name: text_box.insert("end", self.tr("Testing {name} ... ").format(name=self._display_name(n))))
                self.ui(text_box.see, "end")

                try:
                    current_domain = initial_domain
                    redirect_count = 0
                    max_redirects = 3
                    
                    while redirect_count <= max_redirects:
                        if dlg.stop_flag.is_set():
                            break

                        resolved_ips = resolve_a(current_domain, primary_ip)

                        blocked_ip = next((ip for ip in resolved_ips
                                           if ip.startswith("10.10.34.") or ip in ("0.0.0.0", "127.0.0.1")), None)
                        if blocked_ip:
                            self.ui(lambda ip=blocked_ip: text_box.insert("end", self.tr("❌ Filtered (block page IP: {ip})\n").format(ip=ip)))
                            break

                        if resolved_ips:
                            test_ip = resolved_ips[-1]
                            site_ping = self.ping_dns_server(test_ip)[1]
                            self.ui(lambda ip=test_ip, ms=site_ping: text_box.insert("end", self.tr("[{ip}, ping: {ping}] ").format(ip=ip, ping=ms)))
                            try:
                                if dlg.stop_flag.is_set():
                                    break

                                context = ssl.create_default_context()
                                context.load_verify_locations(certifi.where())
                                
                                with socket.create_connection((test_ip, 443), timeout=4) as sock:
                                    with context.wrap_socket(sock, server_hostname=current_domain) as ssock:
                                        request = (
                                            f"GET / HTTP/1.1\r\n"
                                            f"Host: {current_domain}\r\n"
                                            f"User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36\r\n"
                                            f"Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8\r\n"
                                            f"Accept-Language: en-US,en;q=0.5\r\n"
                                            f"Connection: close\r\n\r\n"
                                        )
                                        ssock.sendall(request.encode())
                                        
                                        responseBytes = b""
                                        while True:
                                            try:
                                                chunk = ssock.recv(4096)
                                            except socket.timeout:
                                                if responseBytes:
                                                    break
                                                raise
                                            if not chunk:
                                                break
                                            responseBytes += chunk
                                            if len(responseBytes) > 8192: 
                                                break
                                                
                                        response = responseBytes.decode(errors='ignore')
                                        status_line = response.split('\r\n')[0] if '\r\n' in response else response
                                        
                                        if "10.10.34." in response:   # the block page itself
                                            self.ui(lambda: text_box.insert("end", self.tr("❌ Filtered (block page IP: {ip})\n").format(ip="10.10.34.x")))
                                            break

                                        if "cf-mitigated: challenge" in response.lower():
                                            self.ui(lambda: text_box.insert("end", self.tr("✅ Works (browser check page)\n")))
                                            working_servers.append(name)
                                            break

                                        if any(code in status_line for code in ["200", "201", "202"]):
                                            if "Access Denied" in response or "403 Forbidden" in response:
                                                 self.ui(lambda: text_box.insert("end", self.tr("❌ Blocked (Access Denied by Firewall)\n")))
                                            else:
                                                 self.ui(lambda sl=status_line: text_box.insert("end", self.tr("✅ Works ({status})\n").format(status=sl)))
                                                 working_servers.append(name)
                                            break 
                                            
                                        elif any(code in status_line for code in ["301", "302", "307", "308"]):
                                            loc_match = re.search(r'(?i)Location:\s*([^\r\n]+)', response)
                                            if loc_match:
                                                loc = loc_match.group(1).strip()
                                                abs_url = urllib.parse.urljoin(f"https://{current_domain}", loc)
                                                new_domain = urllib.parse.urlparse(abs_url).netloc.split(':')[0]
                                                
                                                if new_domain == current_domain:
                                                    self.ui(lambda: text_box.insert("end", self.tr("✅ Works (Internal Redirect)\n")))
                                                    working_servers.append(name)
                                                    break
                                                else:
                                                    self.ui(lambda nd=new_domain: text_box.insert("end", self.tr("-> {domain} ... ").format(domain=nd)))
                                                    current_domain = new_domain
                                                    redirect_count += 1
                                            else:
                                                self.ui(lambda: text_box.insert("end", self.tr("⚠️ Redirected without Location header.\n")))
                                                break
                                        
                                        elif "403" in status_line or "401" in status_line:
                                            self.ui(lambda sl=status_line: text_box.insert("end", self.tr("❌ Blocked ({status})\n").format(status=sl)))
                                            break
                                        else:
                                            self.ui(lambda sl=status_line: text_box.insert("end", self.tr("⚠️ Reached, but: {status}\n").format(status=sl)))
                                            break
                                            
                            except ssl.SSLCertVerificationError:
                                self.ui(lambda: text_box.insert("end", self.tr("❌ Failed (Invalid certificate)\n")))
                                break
                            except socket.timeout:
                                self.ui(lambda: text_box.insert("end", self.tr("❌ Failed (Timeout)\n")))
                                break
                            except Exception:
                                self.ui(lambda: text_box.insert("end", self.tr("❌ Failed (Connection Error)\n")))
                                break
                        else:
                            self.ui(lambda: text_box.insert("end", self.tr("❌ Domain Resolution Failed\n")))
                            break
                            
                    else:
                        if not dlg.stop_flag.is_set():
                            self.ui(lambda: text_box.insert("end", self.tr("❌ Failed (Too many redirects)\n")))
                        
                except socket.timeout:
                    self.ui(lambda: text_box.insert("end", self.tr("❌ Timeout (DNS did not answer)\n")))
                except Exception as e:
                    self.ui(lambda err=e: text_box.insert("end", self.tr("❌ Error: {e}\n").format(e=err)))
                
                self.ui(text_box.see, "end")

            self.ui(dlg.set_progress, len(servers_to_test), len(servers_to_test))
            if not dlg.stop_flag.is_set():
                self.ui(lambda: text_box.insert("end", "-"*45 + "\n" + self.tr("Scan complete.\n")))

        except Exception as e:
            self.ui(lambda err=e: text_box.insert("end", f"\nError: {str(err)}\n"))
        finally:
            ranked = []
            try:
                ranked = self._rank_by_ping(working_servers, servers_to_test)
                self.ui(text_box.insert, "end", self.tr("Working DNS: {count} of {total}\n").format(
                    count=len(ranked), total=len(servers_to_test))) if not target_ip else None
                if ranked:
                    report = self.tr("Ping of working DNS (lowest first):\n")
                    report += "".join(f"  {i}. {self._display_name(name)}: {ping}\n" for i, (name, ping) in enumerate(ranked, 1))
                    self.ui(text_box.insert, "end", report)
            finally:
                self.ui(dlg.end_scan, ranked)
                if target_ip:
                    self.ui(lambda: dlg.combo.setItemText(0, self.tr("An IP address needs no DNS")))


# =============================================================================
#  URL SCANNER DIALOG
# =============================================================================
class ScannerDialog(AppPage):
    """UI of the 'Sanction Bypass Scanner'. The scanning logic lives in IranDNSSwitcher."""
    def __init__(self, app):
        super().__init__(app)

        v = QVBoxLayout(self.body)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14)

        title = QLabel(app.tr("Sanction Bypass Scanner"))
        title.setObjectName("H1")
        sub = QLabel(app.tr("Find Working DNS for Restricted Websites"))
        sub.setObjectName("Muted")
        sub.setWordWrap(True)
        v.addWidget(title)
        v.addWidget(sub)
        v.addSpacing(4)

        cat_label = QLabel(app.tr("Select the categories to scan"))
        cat_label.setObjectName("SectionLabel")
        v.addWidget(cat_label)
        chips = QHBoxLayout()
        chips.setSpacing(8)
        self.chip_iranian = make_chip(app.tr("Iranian DNS"), True)
        self.chip_foreign = make_chip(app.tr("Foreign DNS"), False)
        self.chip_custom = make_chip(app.tr("Custom DNS"), False)
        for c in (self.chip_iranian, self.chip_foreign, self.chip_custom):
            chips.addWidget(c)
        chips.addStretch(1)
        v.addLayout(chips)

        row = QHBoxLayout()
        row.setSpacing(8)
        self.url_entry = SmartLineEdit(app.tr, app.tr("Website or IP (e.g., spotify.com or 1.1.1.1)"))
        self.url_entry.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.scan_btn = make_button(app.tr("Scan"), "primary", "play", size=16)
        self.stop_btn = make_button(app.tr("Stop"), "soft", "stop", ckey="error", size=16)
        self.stop_btn.setEnabled(False)
        row.addWidget(self.url_entry, 1)
        row.addWidget(self.scan_btn)
        self.save_site_btn = make_button(app.tr("Save site"), "soft")
        self.save_site_btn.clicked.connect(lambda _=False: self.save_site())
        row.addWidget(self.save_site_btn)
        row.addWidget(self.stop_btn)
        v.addLayout(row)

        self.sites_label = QLabel(app.tr("Saved sites (click to scan, right-click to delete)"))
        self.sites_label.setObjectName("SectionLabel")
        v.addWidget(self.sites_label)
        self.sites_grid = QGridLayout()
        self.sites_grid.setSpacing(8)
        v.addLayout(self.sites_grid)
        self.show_saved_sites()

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.hide()
        v.addWidget(self.progress)

        self.box = QPlainTextEdit()
        self.box.setReadOnly(True)
        self.box.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.box.setPlaceholderText(app.tr("Waiting for scan..."))
        v.addWidget(self.box, 1)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.combo = QComboBox()
        self.combo.addItem(app.tr("Waiting for scan..."))
        self.combo.setEnabled(False)
        self.combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.connect_btn = make_button(app.tr("Connect to Selected"), "success", "zap")
        self.connect_btn.setEnabled(False)
        actions.addWidget(self.combo, 1)
        actions.addWidget(self.connect_btn)
        v.addLayout(actions)

        self.shim = TextShim(self)
        self.stop_flag = threading.Event()

    # --- saved sites ------------------------------------------------------
    MAX_SITES = 8

    def save_site(self):
        app = self.app
        site = re.sub(r"^https?://", "", self.url_entry.text().strip(), flags=re.I).rstrip("/")
        if not site or site in app.saved_sites:
            return
        if len(app.saved_sites) >= self.MAX_SITES:
            app.msg_warn(app.tr("Input Error"),
                         app.tr("You can save up to {count} sites.").format(count=self.MAX_SITES), self)
            return
        app.saved_sites.append(site)
        app.save_settings()
        self.show_saved_sites()

    def remove_site(self, site):
        if site in self.app.saved_sites:
            self.app.saved_sites.remove(site)
            self.app.save_settings()
            self.show_saved_sites()

    def scan_site(self, site):
        if self.scan_btn.isEnabled():      # ignored while a scan is running
            self.url_entry.setText(site)
            self.scan_btn.click()

    def show_saved_sites(self):
        while self.sites_grid.count():
            old = self.sites_grid.takeAt(0).widget()
            old.hide()
            old.deleteLater()
        for i, site in enumerate(self.app.saved_sites):
            button = make_button(site, "soft")
            button.setAutoDefault(False)
            button.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            button.clicked.connect(lambda _=False, n=site: self.scan_site(n))
            button.customContextMenuRequested.connect(
                lambda pos, b=button, n=site: self.show_site_menu(b.mapToGlobal(pos), n))
            self.sites_grid.addWidget(button, i // 4, i % 4)
        self.sites_label.setVisible(bool(self.app.saved_sites))

    def show_site_menu(self, global_pos, site):
        menu = styled_menu(self)
        action = menu.addAction(self.app.tr("Delete '{name}'").format(name=site))
        action.triggered.connect(lambda _=False: self.remove_site(site))
        menu.aboutToHide.connect(menu.deleteLater)
        menu.popup(global_pos)

    # --- scan state -------------------------------------------------------
    def begin_scan(self, total):
        app = self.app
        self.box.clear()
        self.scan_btn.setEnabled(False)
        self.scan_btn.setText(app.tr("Scanning..."))
        self.stop_btn.setEnabled(True)
        self.combo.clear()
        self.combo.addItem(app.tr("Scanning..."))
        self.combo.setEnabled(False)
        self.connect_btn.setEnabled(False)
        self.progress.setRange(0, max(1, total))
        self.progress.setValue(0)
        self.progress.show()

    def set_progress(self, index, total):
        self.progress.setRange(0, max(1, total))
        self.progress.setValue(index)

    def end_scan(self, working):
        app = self.app
        self.scan_btn.setEnabled(True)
        self.scan_btn.setText(app.tr("Scan"))
        self.stop_btn.setEnabled(False)
        self.progress.hide()
        self.combo.clear()
        if working:
            for name, ping in working:
                self.combo.addItem(f"{app._display_name(name)}  ({ping})", name)
            self.combo.setEnabled(True)
            self.connect_btn.setEnabled(True)
        else:
            self.combo.addItem(app.tr("No working DNS found"))
            self.combo.setEnabled(False)
            self.connect_btn.setEnabled(False)
        self.scroll_to_end()

    # --- output -----------------------------------------------------------
    def append_result(self, text):
        stripped = text.lstrip()
        if stripped.startswith("✅"):
            color = PAL["success"]
        elif stripped.startswith("❌"):
            color = PAL["error"]
        elif stripped.startswith("⚠"):
            color = PAL["warning"]
        elif stripped.startswith("->") or stripped.startswith("-" * 5):
            color = PAL["faint"]
        else:
            color = PAL["text"]
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        self.box.moveCursor(QTextCursor.MoveOperation.End)
        self.box.textCursor().insertText(text, fmt)

    def scroll_to_end(self):
        sb = self.box.verticalScrollBar()
        sb.setValue(sb.maximum())


# =============================================================================
#  SINGLE INSTANCE + ENTRY POINT
# =============================================================================
_MUTEX_HANDLE = None


def acquire_single_instance(wait_seconds=0.0):
    """Windows named mutex. When relaunched elevated, wait for the old copy to exit."""
    import time
    mutex_name = "Global\\IranDNSSwitcher_MehrshadAsgary_Mutex"
    ERROR_ALREADY_EXISTS = 183
    deadline = time.time() + wait_seconds
    while True:
        handle = ctypes.windll.kernel32.CreateMutexW(None, False, mutex_name)
        if ctypes.windll.kernel32.GetLastError() != ERROR_ALREADY_EXISTS:
            return handle
        ctypes.windll.kernel32.CloseHandle(handle)
        if time.time() >= deadline:
            return None
        time.sleep(0.25)


def resolve_a(domain, server, timeout=2.0, attempts=2):
    """Asks one DNS server for a domain's IPv4 addresses with a single UDP query.

    Returns [] if the server has no address; raises socket.timeout if it never answers.
    """
    name = b"".join(bytes([len(p)]) + p for p in domain.strip(".").encode("idna").split(b"."))
    query_id = os.urandom(2)
    query = query_id + b"\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" + name + b"\x00\x00\x01\x00\x01"

    def skip_name(data, pos):
        while data[pos]:
            if data[pos] >= 0xC0:      # compression pointer
                return pos + 2
            pos += data[pos] + 1
        return pos + 1

    family = socket.AF_INET6 if ":" in server else socket.AF_INET
    with socket.socket(family, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.connect((server, 53))
        for attempt in range(attempts):
            try:
                sock.send(query)
                data = sock.recv(4096)
                while data[:2] != query_id:
                    data = sock.recv(4096)
                break
            except socket.timeout:
                if attempt == attempts - 1:
                    raise

    pos = 12
    for _ in range(int.from_bytes(data[4:6], "big")):
        pos = skip_name(data, pos) + 4
    addresses = []
    for _ in range(int.from_bytes(data[6:8], "big")):
        pos = skip_name(data, pos)
        rtype = int.from_bytes(data[pos:pos + 2], "big")
        length = int.from_bytes(data[pos + 8:pos + 10], "big")
        pos += 10
        if rtype == 1 and length == 4:
            addresses.append(socket.inet_ntoa(data[pos:pos + 4]))
        pos += length
    return addresses


def parse_ip(text):
    """Returns the IP address typed by the user (bare or as a URL), or None for a domain."""
    text = text.strip()
    try:
        return str(ipaddress.ip_address(text.strip("[]")))
    except ValueError:
        pass
    try:
        host = urllib.parse.urlparse(text if "://" in text else "//" + text).hostname
        return str(ipaddress.ip_address(host or ""))
    except ValueError:
        return None


def admin_by_default():
    """Reads the "Always run as administrator" setting before the window exists."""
    base = os.getenv("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    try:
        with open(os.path.join(base, "IranDNSSwitcher", "settings.json"), "r") as f:
            return bool(json.load(f).get("run_as_admin", False))
    except (OSError, ValueError, AttributeError):
        return False


def elevate_at_launch():
    """Asks for administrator rights on start. True if an elevated copy was launched."""
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return False
        args = sys.argv[1:]
        if not getattr(sys, "frozen", False):
            args = [os.path.abspath(sys.argv[0])] + args
        params = subprocess.list2cmdline(args + ["--elevated"])
        return ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1) > 32
    except Exception:
        return False


def main():
    global _MUTEX_HANDLE
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(APP_TITLE)

    font = QFont()
    font.setFamilies(["Segoe UI Variable Text", "Segoe UI", "Vazirmatn", "Tahoma", "Arial"])
    font.setPixelSize(13)
    app.setFont(font)
    app.setStyleSheet(build_qss(PAL, THEME_NAME))

    if os.name != "nt":
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.critical(None, "Compatibility Error", "This application is designed for Windows only.")
        sys.exit(1)

    # ==========================================
    # --- SINGLE INSTANCE CHECK (MUTEX) ---
    # ==========================================
    elevated = "--elevated" in sys.argv
    # If the user declines the UAC prompt, the app still opens without admin rights.
    if not elevated and admin_by_default() and elevate_at_launch():
        sys.exit(0)

    _MUTEX_HANDLE = acquire_single_instance(20.0 if "--updated" in sys.argv else 6.0 if elevated else 0.0)
    if _MUTEX_HANDLE is None:
        hwnd = ctypes.windll.user32.FindWindowW(None, APP_TITLE)
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 9)
            ctypes.windll.user32.SetForegroundWindow(hwnd)
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(
            None, "Application Already Running",
            "Iran DNS Switcher is already open!\n\nPlease check if it is minimized or running in the System Tray (near the Windows clock).")
        sys.exit(0)

    updater.cleanup()
    window = IranDNSSwitcher()
    window.show()
    if window.is_admin():      # undo smart mode left over from a crash
        threading.Thread(target=window.stop_smart_mode, daemon=True).start()
    code = app.exec()
    window.stop_smart_mode()
    window.log("Application closing.")
    sys.exit(code)


if __name__ == "__main__":
    main()

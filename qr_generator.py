import re
from pathlib import Path

import qrcode
from PIL import ImageColor
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q
from qrcode.exceptions import DataOverflowError

ERROR_LEVELS = {
    "L": (ERROR_CORRECT_L, "Low, ~7% recovery"),
    "M": (ERROR_CORRECT_M, "Medium, ~15% recovery"),
    "Q": (ERROR_CORRECT_Q, "Quartile, ~25% recovery"),
    "H": (ERROR_CORRECT_H, "High, ~30% recovery"),
}
FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}
SECURITY = {"1": "WPA", "2": "WEP", "3": "nopass"}


def escape(value, special):
    for ch in "\\" + special:
        value = value.replace(ch, "\\" + ch)
    return value


def url_payload(url):
    return url if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url) else "https://" + url


def wifi_payload(ssid, password, security, hidden):
    special = ';,:"'
    parts = [f"T:{security}", f"S:{escape(ssid, special)}"]
    if security != "nopass":
        parts.append(f"P:{escape(password, special)}")
    if hidden:
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def vcard_payload(first, last, phone="", email="", org="", title="", url="", address=""):
    def e(v):
        return escape(v, ",;").replace("\n", "\\n")

    lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{e(last)};{e(first)};;;", f"FN:{e(f'{first} {last}'.strip())}"]
    optional = [("ORG", org), ("TITLE", title), ("TEL;TYPE=CELL", phone), ("EMAIL", email), ("URL", url)]
    lines += [f"{key}:{e(value)}" for key, value in optional if value]
    if address:
        lines.append(f"ADR:;;{e(address)};;;;")
    lines.append("END:VCARD")
    return "\r\n".join(lines)


def luminance(rgb):
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def make_qr(data, fill=(0, 0, 0), back=(255, 255, 255), border=4, error="M", box_size=10):
    qr = qrcode.QRCode(error_correction=ERROR_LEVELS[error][0], box_size=box_size, border=border)
    qr.add_data(data)
    qr.make(fit=True)
    return qr.make_image(fill_color=fill, back_color=back).convert("RGB")


def save(image, path):
    path = Path(path)
    fmt = FORMATS[path.suffix.lower()]
    image.save(path, fmt, **({"quality": 95} if fmt == "JPEG" else {}))
    return path.resolve()


def ask(prompt, default=None, required=True):
    while True:
        value = input(f"{prompt} [{default}]: " if default else f"{prompt}: ").strip()
        if value or not required:
            return value or (default or "")
        if default:
            return default
        print("  This field is required.")


def ask_choice(prompt, options, default=None):
    while True:
        value = ask(prompt, default).upper()
        if value in options:
            return value
        print(f"  Choose one of: {', '.join(options)}.")


def ask_text():
    return ask("Text")


def ask_url():
    while True:
        url = ask("Website URL")
        if " " not in url and "." in url:
            return url_payload(url)
        print("  Enter a valid URL, e.g. example.com or https://example.com/page.")


def ask_wifi():
    ssid = ask("Network name (SSID)")
    security = SECURITY[ask_choice("Security: 1) WPA/WPA2/WPA3  2) WEP  3) None", list(SECURITY), "1")]
    password = ""
    while security != "nopass":
        password = ask("Password")
        if security != "WPA" or 8 <= len(password) <= 63:
            break
        print("  WPA passwords are 8 to 63 characters.")
    hidden = ask_choice("Hidden network? (Y/N)", ["Y", "N"], "N") == "Y"
    return wifi_payload(ssid, password, security, hidden)


def ask_vcard():
    while True:
        first = ask("First name", required=False)
        last = ask("Last name", required=False)
        if first or last:
            break
        print("  Enter a first or last name.")
    while not re.fullmatch(r"[\d\s+()\-]*", phone := ask("Phone (optional)", required=False)):
        print("  Use digits, spaces, +, -, ( and ) only.")
    while (email := ask("Email (optional)", required=False)) and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print("  Enter a valid email, e.g. name@example.com.")
    org = ask("Company (optional)", required=False)
    title = ask("Job title (optional)", required=False)
    url = ask("Website (optional)", required=False)
    address = ask("Address (optional)", required=False)
    return vcard_payload(first, last, phone, email, org, title, url_payload(url) if url else "", address)


def ask_color(prompt, default):
    while True:
        value = ask(prompt, default)
        try:
            return ImageColor.getrgb(value)[:3]
        except ValueError:
            print("  Use a color name (e.g. navy) or hex code (e.g. #1a73e8).")


def ask_colors():
    while True:
        fill = ask_color("QR color", "black")
        back = ask_color("Background color", "white")
        if contrast(fill, back) < 3:
            print("  These colors are too similar to scan reliably. Pick more contrasting colors.")
            continue
        if luminance(fill) > luminance(back):
            print("  Note: light-on-dark codes are not supported by every scanner app.")
        return fill, back


def ask_int(prompt, default, low, high):
    while True:
        value = ask(prompt, str(default))
        if value.isdigit() and low <= int(value) <= high:
            return int(value)
        print(f"  Enter a whole number from {low} to {high}.")


def ask_filename():
    while True:
        path = Path(ask("Save as (.png, .jpg or .jpeg)", "qrcode.png"))
        if path.suffix.lower() not in FORMATS:
            print("  The file name must end in .png, .jpg or .jpeg.")
        elif not path.parent.resolve().is_dir():
            print(f"  Folder not found: {path.parent.resolve()}")
        elif path.exists() and ask_choice(f"  {path.name} exists. Overwrite? (Y/N)", ["Y", "N"], "N") == "N":
            continue
        else:
            return path


def generate():
    kinds = {"1": ask_text, "2": ask_url, "3": ask_wifi, "4": ask_vcard}
    kind = ask_choice("\nQR type: 1) Text  2) Website URL  3) Wi-Fi  4) vCard contact  Q) Quit", [*kinds, "Q"])
    if kind == "Q":
        return False
    data = kinds[kind]()

    print("\nCustomize (press Enter for defaults):")
    fill, back = ask_colors()
    border = ask_int("Border thickness in modules (4 recommended)", 4, 0, 20)
    box_size = ask_int("Module size in pixels", 10, 1, 50)
    for level, (_, label) in ERROR_LEVELS.items():
        print(f"  {level}: {label}")
    error = ask_choice("Error correction level", list(ERROR_LEVELS), "M")

    try:
        image = make_qr(data, fill, back, border, error, box_size)
    except DataOverflowError:
        print("Error: too much data for a QR code. Shorten it or use a lower error correction level.")
        return True
    print(f"Saved {save(image, ask_filename())} ({image.width}x{image.height} px)")
    return True


def main():
    print("=== QR Code Generator ===")
    try:
        while generate():
            pass
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()

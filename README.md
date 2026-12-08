# QR Code Generator

A Python command-line program that makes customized QR codes for text, website links, Wi-Fi networks and contact cards. It saves them as PNG or JPEG images using Pillow.

## Features

- **Four kinds of content:**
  - **Text**: any message, saved exactly as typed.
  - **Website URL**: adds `https://` automatically if you leave it off.
  - **Wi-Fi**: network name, security type, password and hidden-network setting. Scanning the code lets a phone join the network directly.
  - **vCard contact**: name, phone, email, company, job title, website and address. Scanning the code offers to save the contact.
- **Customization:**
  - QR and background colors, using names (`navy`) or hex codes (`#1a73e8`).
  - Border thickness (the quiet zone around the code) and the size of each square in pixels.
  - Error correction level L, M, Q or H.
- **Image export**: saves as `.png`, `.jpg` or `.jpeg`.
- **Input checks**: see [Input checks](#input-checks) below.

## Requirements

- Python 3.8 or later
- The `qrcode` and `Pillow` packages:

```
pip install qrcode pillow
```

## Usage

```
cd qr_code_generator
python qr_generator.py
```

1. Choose a QR type: `1` Text, `2` Website URL, `3` Wi-Fi, `4` vCard contact, or `Q` to quit.
2. Enter the details for that type.
3. Customize the colors, border, square size and error correction level. Press Enter to accept the default shown in brackets.
4. Enter a file name, e.g. `mywifi.png` or `contact.jpg`.

The program then goes back to the menu, so you can make several codes in one session. Press `Ctrl+C` at any time to exit.

### Example

```
QR type: 1) Text  2) Website URL  3) Wi-Fi  4) vCard contact  Q) Quit: 2
Website URL: example.com/page

Customize (press Enter for defaults):
QR color [black]: navy
Background color [white]: #ffffcc
Border thickness in modules (4 recommended) [4]: 2
Module size in pixels [10]: 8
Error correction level [M]: H
Save as (.png, .jpg or .jpeg) [qrcode.png]: website.jpg
Saved C:\...\qr_code_generator\website.jpg (264x264 px)
```

## Customization options

| Option | Default | Allowed values |
|---|---|---|
| QR color | `black` | Color name or hex code |
| Background color | `white` | Color name or hex code |
| Border thickness | `4` | 0–20 modules (4 is the standard minimum for reliable scanning) |
| Module size | `10` | 1–50 pixels per square |
| Error correction | `M` | `L`, `M`, `Q` or `H` |

### Error correction levels

| Level | Can recover from | Use when |
|---|---|---|
| L | ~7% damage | You need to fit the most data |
| M | ~15% damage | General use (default) |
| Q | ~25% damage | Printed codes that may get scuffed |
| H | ~30% damage | Codes that may be partly covered or damaged |

Higher levels make the code denser, so they hold less data.

## Input checks

- Required fields can't be left blank. A contact needs at least a first or last name.
- WPA Wi-Fi passwords must be 8–63 characters.
- Phone numbers may contain only digits, spaces, `+`, `-`, `(` and `)`. Emails must look like `name@example.com`.
- Colors must be valid. If the QR and background colors are too similar to scan, the program asks for new ones. Light-on-dark codes get a warning because some scanner apps can't read them.
- File names must end in `.png`, `.jpg` or `.jpeg`, and the folder must exist. The program asks before overwriting a file.
- If there is too much data to fit in a QR code, the program shows an error instead of crashing.

## Data formats

The program uses the standard formats that phone cameras and scanner apps recognize:

- **Wi-Fi**: `WIFI:T:WPA;S:<network>;P:<password>;;`
- **Contact**: vCard 3.0 (`BEGIN:VCARD` ... `END:VCARD`)

Characters with special meaning in these formats (`;`, `:`, `,`, `"` and `\`) are escaped automatically. For example, a password like `pass:word,123` still scans correctly.

## Files

| File | Description |
|---|---|
| `qr_generator.py` | The application |
| `README.md` | This file |

Generated QR images are saved in the folder you run the program from, unless you give a full path.

# HTML to PDF converter

A simple GUI tool to convert HTML to PDF. Built with Python and PySide6.

This was made for MHPSS newsletters, but can be used for any HTML file.

## Features

- Convert HTML to PDF using wkhtmltopdf
- Supports page dimensions and margins
- Supports pdfcrop for extra whitespace removal
- Uses Qt for the GUI, cross-platform compatible

## Requirements

- wkhtmltopdf
- pdfcrop (optional)

## Formatting

This project uses [black](https://github.com/psf/black) for code formatting.

## License

MIT License

## Development

This assumes you are on a debian/ubuntu system.

### Install dependencies

```bash
sudo apt install wkhtmltopdf pdfcrop
```

### Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the app

```bash
python main_qt.py
```

### Build executable

See [BUILD_WINDOWS.md](BUILD_WINDOWS.md)

## Credits

- [PySide6](https://www.qt.io/qt-for-python)
- [wkhtmltopdf](https://wkhtmltopdf.org/)

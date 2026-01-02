# HTML to PDF converter

A simple GUI tool to convert HTML to PDF. Built with GTK+.

This was made for MHPSS newsletters, but can be used for any HTML file.

## Features

- Convert HTML to PDF using wkhtmltopdf
- Supports page dimensions and margins
- Supports pdfcrop for extra whitespace removal
- Uses GTK+ for the GUI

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

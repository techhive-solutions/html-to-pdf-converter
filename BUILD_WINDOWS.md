# Building Windows Executable

## Prerequisites

1. **Windows machine** (or Windows VM) - PyInstaller creates executables for the OS it runs on
2. **Python 3.9+** installed on Windows
3. **wkhtmltopdf** must be installed on the target Windows machine for the app to work

## Build Steps

### 1. Copy files to Windows

Copy these files to your Windows machine:

- `main_qt.py`
- `requirements.txt`
- `build_windows.spec`

### 2. Install dependencies

Open Command Prompt or PowerShell and run:

```cmd
cd path\to\html-to-pdf-converter
pip install -r requirements.txt
```

### 3. Build the executable

```cmd
pyinstaller build_windows.spec
```

Or for a quick one-liner build:

```cmd
pyinstaller --onefile --windowed --name HTMLtoPDFConverter main_qt.py
```

### 4. Find your executable

The `.exe` file will be in the `dist` folder:

```
dist\HTMLtoPDFConverter.exe
```

## Runtime Requirements

Users running the `.exe` need:

- **wkhtmltopdf** installed and in PATH (download from <https://wkhtmltopdf.org/downloads.html>)
- **pdfcrop** (optional, from TeX Live) if using the pdfcrop feature

## Troubleshooting

### Missing DLLs

If users get DLL errors, they may need to install the Visual C++ Redistributable:
<https://aka.ms/vs/17/release/vc_redist.x64.exe>

### App doesn't start

Build with console enabled to see errors:

```cmd
pyinstaller --onefile --console --name HTMLtoPDFConverter main_qt.py
```

### Reduce executable size

The PySide6 executable will be ~50-80MB. To reduce size:

1. Use a virtual environment with only required packages
2. Consider using `--exclude-module` flags for unused Qt modules

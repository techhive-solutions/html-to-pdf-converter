#!/usr/bin/env python3
"""
PDF Converter GUI - Convert HTML to PDF using wkhtmltopdf
Uses PySide6 (Qt) for the graphical interface - cross-platform compatible.
"""

import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ConversionThread(QThread):
    """Worker thread for PDF conversion to keep UI responsive."""

    finished = Signal(bool, str)  # success, message

    def __init__(
        self,
        html_file,
        output_file,
        width,
        height,
        m_top,
        m_right,
        m_bottom,
        m_left,
        use_pdfcrop,
    ):
        super().__init__()
        self.html_file = html_file
        self.output_file = output_file
        self.width = width
        self.height = height
        self.m_top = m_top
        self.m_right = m_right
        self.m_bottom = m_bottom
        self.m_left = m_left
        self.use_pdfcrop = use_pdfcrop

    def run(self):
        try:
            if self.use_pdfcrop:
                temp_output = Path(self.output_file).parent / "output_temp.pdf"

                cmd = [
                    "wkhtmltopdf",
                    "--page-width",
                    f"{self.width}mm",
                    "--page-height",
                    f"{self.height}mm",
                    "--margin-top",
                    f"{self.m_top}mm",
                    "--margin-right",
                    f"{self.m_right}mm",
                    "--margin-bottom",
                    f"{self.m_bottom}mm",
                    "--margin-left",
                    f"{self.m_left}mm",
                    self.html_file,
                    str(temp_output),
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    self.finished.emit(False, f"wkhtmltopdf failed: {result.stderr}")
                    return

                crop_cmd = [
                    "pdfcrop",
                    "--margins",
                    "0 0 0 0",
                    str(temp_output),
                    self.output_file,
                ]

                result = subprocess.run(crop_cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    self.finished.emit(False, f"pdfcrop failed: {result.stderr}")
                    return

                if temp_output.exists():
                    temp_output.unlink()
            else:
                cmd = [
                    "wkhtmltopdf",
                    "--page-width",
                    f"{self.width}mm",
                    "--page-height",
                    f"{self.height}mm",
                    "--margin-top",
                    f"{self.m_top}mm",
                    "--margin-right",
                    f"{self.m_right}mm",
                    "--margin-bottom",
                    f"{self.m_bottom}mm",
                    "--margin-left",
                    f"{self.m_left}mm",
                    self.html_file,
                    self.output_file,
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    self.finished.emit(False, f"wkhtmltopdf failed: {result.stderr}")
                    return

            self.finished.emit(True, f"PDF created successfully:\n{self.output_file}")

        except FileNotFoundError:
            self.finished.emit(
                False,
                "wkhtmltopdf or pdfcrop not found. Please install them first.",
            )
        except Exception as e:
            self.finished.emit(False, str(e))


class PDFConverterWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HTML to PDF Converter")
        self.setMinimumSize(520, 420)
        self.working_dir = Path(__file__).parent
        self.conversion_thread = None

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # HTML File Selection
        file_layout = QHBoxLayout()
        file_label = QLabel("HTML File:")
        file_label.setFixedWidth(80)
        self.html_entry = QLineEdit()
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.on_browse_clicked)
        file_layout.addWidget(file_label)
        file_layout.addWidget(self.html_entry)
        file_layout.addWidget(browse_btn)
        main_layout.addLayout(file_layout)

        # Output PDF name
        output_layout = QHBoxLayout()
        output_label = QLabel("Output PDF:")
        output_label.setFixedWidth(80)
        self.output_entry = QLineEdit()
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_entry)
        main_layout.addLayout(output_layout)

        # Page Dimensions Frame
        dim_group = QGroupBox("Page Dimensions")
        dim_grid = QGridLayout()
        dim_grid.setSpacing(10)

        dim_grid.addWidget(QLabel("Width:"), 0, 0)
        self.width_entry = QLineEdit("148")
        self.width_entry.setMaximumWidth(80)
        dim_grid.addWidget(self.width_entry, 0, 1)
        dim_grid.addWidget(QLabel("mm"), 0, 2)

        dim_grid.addWidget(QLabel("Height:"), 0, 3)
        self.height_entry = QLineEdit("420")
        self.height_entry.setMaximumWidth(80)
        dim_grid.addWidget(self.height_entry, 0, 4)
        dim_grid.addWidget(QLabel("mm"), 0, 5)

        dim_group.setLayout(dim_grid)
        main_layout.addWidget(dim_group)

        # Margins Frame
        margin_group = QGroupBox("Margins")
        margin_grid = QGridLayout()
        margin_grid.setSpacing(10)

        margin_grid.addWidget(QLabel("Top:"), 0, 0)
        self.margin_top = QLineEdit("0")
        self.margin_top.setMaximumWidth(60)
        margin_grid.addWidget(self.margin_top, 0, 1)
        margin_grid.addWidget(QLabel("mm"), 0, 2)

        margin_grid.addWidget(QLabel("Bottom:"), 0, 3)
        self.margin_bottom = QLineEdit("0")
        self.margin_bottom.setMaximumWidth(60)
        margin_grid.addWidget(self.margin_bottom, 0, 4)
        margin_grid.addWidget(QLabel("mm"), 0, 5)

        margin_grid.addWidget(QLabel("Left:"), 1, 0)
        self.margin_left = QLineEdit("0")
        self.margin_left.setMaximumWidth(60)
        margin_grid.addWidget(self.margin_left, 1, 1)
        margin_grid.addWidget(QLabel("mm"), 1, 2)

        margin_grid.addWidget(QLabel("Right:"), 1, 3)
        self.margin_right = QLineEdit("0")
        self.margin_right.setMaximumWidth(60)
        margin_grid.addWidget(self.margin_right, 1, 4)
        margin_grid.addWidget(QLabel("mm"), 1, 5)

        margin_group.setLayout(margin_grid)
        main_layout.addWidget(margin_group)

        # Options Frame
        options_group = QGroupBox("Options")
        options_layout = QVBoxLayout()
        self.pdfcrop_check = QCheckBox("Use pdfcrop (removes extra whitespace)")
        self.pdfcrop_check.setChecked(True)
        options_layout.addWidget(self.pdfcrop_check)
        options_group.setLayout(options_layout)
        main_layout.addWidget(options_group)

        # Status label
        self.status_label = QLabel("Ready")
        main_layout.addWidget(self.status_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.hide()
        main_layout.addWidget(self.progress_bar)

        # Button box
        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignCenter)

        self.convert_btn = QPushButton("Convert to PDF")
        self.convert_btn.clicked.connect(self.on_convert_clicked)
        button_layout.addWidget(self.convert_btn)

        open_folder_btn = QPushButton("Open Output Folder")
        open_folder_btn.clicked.connect(self.on_open_folder_clicked)
        button_layout.addWidget(open_folder_btn)

        main_layout.addLayout(button_layout)
        main_layout.addStretch()

    def on_browse_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select HTML File",
            str(self.working_dir),
            "HTML files (*.html *.htm);;All files (*)",
        )
        if file_path:
            self.html_entry.setText(file_path)
            base_name = Path(file_path).stem
            output_dir = Path(file_path).parent
            self.output_entry.setText(str(output_dir / f"{base_name}.pdf"))

    def on_open_folder_clicked(self):
        output = self.output_entry.text()
        if output:
            folder = Path(output).parent
            if folder.exists():
                self._open_folder(folder)
        else:
            self._open_folder(self.working_dir)

    def _open_folder(self, folder):
        if sys.platform == "win32":
            subprocess.run(["explorer", str(folder)])
        elif sys.platform == "darwin":
            subprocess.run(["open", str(folder)])
        else:
            subprocess.run(["xdg-open", str(folder)])

    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def on_convert_clicked(self):
        html_file = self.html_entry.text()
        output_file = self.output_entry.text()

        if not html_file:
            self.show_error("Error", "Please select an HTML file.")
            return

        if not output_file:
            self.show_error("Error", "Please specify an output PDF file.")
            return

        if not Path(html_file).exists():
            self.show_error("Error", f"HTML file not found: {html_file}")
            return

        try:
            width = float(self.width_entry.text())
            height = float(self.height_entry.text())
            m_top = float(self.margin_top.text())
            m_right = float(self.margin_right.text())
            m_bottom = float(self.margin_bottom.text())
            m_left = float(self.margin_left.text())
        except ValueError:
            self.show_error(
                "Error", "Please enter valid numeric values for dimensions and margins."
            )
            return

        self.status_label.setText("Converting...")
        self.convert_btn.setEnabled(False)
        self.progress_bar.show()

        self.conversion_thread = ConversionThread(
            html_file,
            output_file,
            width,
            height,
            m_top,
            m_right,
            m_bottom,
            m_left,
            self.pdfcrop_check.isChecked(),
        )
        self.conversion_thread.finished.connect(self.on_conversion_finished)
        self.conversion_thread.start()

    def on_conversion_finished(self, success, message):
        self.convert_btn.setEnabled(True)
        self.progress_bar.hide()

        if success:
            self.status_label.setText(
                f"Success! Created: {Path(self.output_entry.text()).name}"
            )
            self.show_info("Success", message)
        else:
            self.status_label.setText("Error during conversion")
            self.show_error("Error", message)


def main():
    app = QApplication(sys.argv)
    window = PDFConverterWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

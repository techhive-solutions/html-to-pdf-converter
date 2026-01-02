#!/usr/bin/env python3
"""
PDF Converter GUI - Convert HTML to PDF using wkhtmltopdf
Uses GTK3 for the graphical interface.
"""

import gi

gi.require_version("Gtk", "3.0")
import subprocess
from pathlib import Path

from gi.repository import GLib, Gtk


class PDFConverterWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="HTML to PDF Converter")
        self.set_default_size(520, 420)
        self.set_border_width(10)

        # Set working directory
        self.working_dir = Path(__file__).parent

        # Main vertical box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(main_box)

        # HTML File Selection
        file_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        main_box.pack_start(file_box, False, False, 0)

        file_label = Gtk.Label(label="HTML File:")
        file_label.set_xalign(0)
        file_label.set_size_request(80, -1)
        file_box.pack_start(file_label, False, False, 0)

        self.html_entry = Gtk.Entry()
        self.html_entry.set_hexpand(True)
        file_box.pack_start(self.html_entry, True, True, 0)

        browse_btn = Gtk.Button(label="Browse...")
        browse_btn.connect("clicked", self.on_browse_clicked)
        file_box.pack_start(browse_btn, False, False, 0)

        # Output PDF name
        output_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        main_box.pack_start(output_box, False, False, 0)

        output_label = Gtk.Label(label="Output PDF:")
        output_label.set_xalign(0)
        output_label.set_size_request(80, -1)
        output_box.pack_start(output_label, False, False, 0)

        self.output_entry = Gtk.Entry()
        self.output_entry.set_hexpand(True)
        output_box.pack_start(self.output_entry, True, True, 0)

        # Separator
        main_box.pack_start(Gtk.Separator(), False, False, 5)

        # Page Dimensions Frame
        dim_frame = Gtk.Frame(label="Page Dimensions")
        main_box.pack_start(dim_frame, False, False, 0)

        dim_grid = Gtk.Grid()
        dim_grid.set_column_spacing(10)
        dim_grid.set_row_spacing(5)
        dim_grid.set_margin_start(10)
        dim_grid.set_margin_end(10)
        dim_grid.set_margin_top(10)
        dim_grid.set_margin_bottom(10)
        dim_frame.add(dim_grid)

        dim_grid.attach(Gtk.Label(label="Width:"), 0, 0, 1, 1)
        self.width_entry = Gtk.Entry()
        self.width_entry.set_text("148")
        self.width_entry.set_width_chars(8)
        dim_grid.attach(self.width_entry, 1, 0, 1, 1)
        dim_grid.attach(Gtk.Label(label="mm"), 2, 0, 1, 1)

        dim_grid.attach(Gtk.Label(label="Height:"), 3, 0, 1, 1)
        self.height_entry = Gtk.Entry()
        self.height_entry.set_text("420")
        self.height_entry.set_width_chars(8)
        dim_grid.attach(self.height_entry, 4, 0, 1, 1)
        dim_grid.attach(Gtk.Label(label="mm"), 5, 0, 1, 1)

        # Margins Frame
        margin_frame = Gtk.Frame(label="Margins")
        main_box.pack_start(margin_frame, False, False, 0)

        margin_grid = Gtk.Grid()
        margin_grid.set_column_spacing(10)
        margin_grid.set_row_spacing(5)
        margin_grid.set_margin_start(10)
        margin_grid.set_margin_end(10)
        margin_grid.set_margin_top(10)
        margin_grid.set_margin_bottom(10)
        margin_frame.add(margin_grid)

        # Top and Bottom
        margin_grid.attach(Gtk.Label(label="Top:"), 0, 0, 1, 1)
        self.margin_top = Gtk.Entry()
        self.margin_top.set_text("0")
        self.margin_top.set_width_chars(6)
        margin_grid.attach(self.margin_top, 1, 0, 1, 1)
        margin_grid.attach(Gtk.Label(label="mm"), 2, 0, 1, 1)

        margin_grid.attach(Gtk.Label(label="Bottom:"), 3, 0, 1, 1)
        self.margin_bottom = Gtk.Entry()
        self.margin_bottom.set_text("0")
        self.margin_bottom.set_width_chars(6)
        margin_grid.attach(self.margin_bottom, 4, 0, 1, 1)
        margin_grid.attach(Gtk.Label(label="mm"), 5, 0, 1, 1)

        # Left and Right
        margin_grid.attach(Gtk.Label(label="Left:"), 0, 1, 1, 1)
        self.margin_left = Gtk.Entry()
        self.margin_left.set_text("0")
        self.margin_left.set_width_chars(6)
        margin_grid.attach(self.margin_left, 1, 1, 1, 1)
        margin_grid.attach(Gtk.Label(label="mm"), 2, 1, 1, 1)

        margin_grid.attach(Gtk.Label(label="Right:"), 3, 1, 1, 1)
        self.margin_right = Gtk.Entry()
        self.margin_right.set_text("0")
        self.margin_right.set_width_chars(6)
        margin_grid.attach(self.margin_right, 4, 1, 1, 1)
        margin_grid.attach(Gtk.Label(label="mm"), 5, 1, 1, 1)

        # Options Frame
        options_frame = Gtk.Frame(label="Options")
        main_box.pack_start(options_frame, False, False, 0)

        options_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        options_box.set_margin_start(10)
        options_box.set_margin_end(10)
        options_box.set_margin_top(10)
        options_box.set_margin_bottom(10)
        options_frame.add(options_box)

        self.pdfcrop_check = Gtk.CheckButton(
            label="Use pdfcrop (removes extra whitespace)"
        )
        self.pdfcrop_check.set_active(True)
        options_box.pack_start(self.pdfcrop_check, False, False, 0)

        # Status label
        self.status_label = Gtk.Label(label="Ready")
        self.status_label.set_xalign(0)
        main_box.pack_start(self.status_label, False, False, 5)

        # Progress bar
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_no_show_all(True)
        main_box.pack_start(self.progress_bar, False, False, 0)

        # Button box
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        button_box.set_halign(Gtk.Align.CENTER)
        main_box.pack_start(button_box, False, False, 10)

        self.convert_btn = Gtk.Button(label="Convert to PDF")
        self.convert_btn.connect("clicked", self.on_convert_clicked)
        self.convert_btn.get_style_context().add_class("suggested-action")
        button_box.pack_start(self.convert_btn, False, False, 0)

        open_folder_btn = Gtk.Button(label="Open Output Folder")
        open_folder_btn.connect("clicked", self.on_open_folder_clicked)
        button_box.pack_start(open_folder_btn, False, False, 0)

    def on_browse_clicked(self, button):
        dialog = Gtk.FileChooserDialog(
            title="Select HTML File", parent=self, action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN,
            Gtk.ResponseType.OK,
        )

        # Add filters
        html_filter = Gtk.FileFilter()
        html_filter.set_name("HTML files")
        html_filter.add_pattern("*.html")
        html_filter.add_pattern("*.htm")
        dialog.add_filter(html_filter)

        all_filter = Gtk.FileFilter()
        all_filter.set_name("All files")
        all_filter.add_pattern("*")
        dialog.add_filter(all_filter)

        dialog.set_current_folder(str(self.working_dir))

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            self.html_entry.set_text(filename)
            # Auto-set output PDF name
            base_name = Path(filename).stem
            output_dir = Path(filename).parent
            self.output_entry.set_text(str(output_dir / f"{base_name}.pdf"))

        dialog.destroy()

    def on_open_folder_clicked(self, button):
        output = self.output_entry.get_text()
        if output:
            folder = Path(output).parent
            if folder.exists():
                subprocess.run(["xdg-open", str(folder)])
        else:
            subprocess.run(["xdg-open", str(self.working_dir)])

    def show_error(self, title, message):
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text=title,
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def show_info(self, title, message):
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=title,
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def on_convert_clicked(self, button):
        html_file = self.html_entry.get_text()
        output_file = self.output_entry.get_text()

        if not html_file:
            self.show_error("Error", "Please select an HTML file.")
            return

        if not output_file:
            self.show_error("Error", "Please specify an output PDF file.")
            return

        if not Path(html_file).exists():
            self.show_error("Error", f"HTML file not found: {html_file}")
            return

        # Validate numeric inputs
        try:
            width = float(self.width_entry.get_text())
            height = float(self.height_entry.get_text())
            m_top = float(self.margin_top.get_text())
            m_right = float(self.margin_right.get_text())
            m_bottom = float(self.margin_bottom.get_text())
            m_left = float(self.margin_left.get_text())
        except ValueError:
            self.show_error(
                "Error", "Please enter valid numeric values for dimensions and margins."
            )
            return

        self.status_label.set_text("Converting...")
        self.convert_btn.set_sensitive(False)
        self.progress_bar.show()
        self.progress_bar.pulse()

        # Use GLib.idle_add to run conversion in a way that doesn't freeze UI
        GLib.idle_add(
            self.do_conversion,
            html_file,
            output_file,
            width,
            height,
            m_top,
            m_right,
            m_bottom,
            m_left,
        )

    def do_conversion(
        self, html_file, output_file, width, height, m_top, m_right, m_bottom, m_left
    ):
        try:
            use_pdfcrop = self.pdfcrop_check.get_active()

            if use_pdfcrop:
                # Use temporary output, then pdfcrop
                temp_output = Path(output_file).parent / "output_temp.pdf"

                # Run wkhtmltopdf
                cmd = [
                    "wkhtmltopdf",
                    "--page-width",
                    f"{width}mm",
                    "--page-height",
                    f"{height}mm",
                    "--margin-top",
                    f"{m_top}mm",
                    "--margin-right",
                    f"{m_right}mm",
                    "--margin-bottom",
                    f"{m_bottom}mm",
                    "--margin-left",
                    f"{m_left}mm",
                    html_file,
                    str(temp_output),
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    raise Exception(f"wkhtmltopdf failed: {result.stderr}")

                # Run pdfcrop
                crop_cmd = [
                    "pdfcrop",
                    "--margins",
                    "0 0 0 0",
                    str(temp_output),
                    output_file,
                ]

                result = subprocess.run(crop_cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    raise Exception(f"pdfcrop failed: {result.stderr}")

                # Clean up temp file
                if temp_output.exists():
                    temp_output.unlink()
            else:
                # Direct conversion without pdfcrop
                cmd = [
                    "wkhtmltopdf",
                    "--page-width",
                    f"{width}mm",
                    "--page-height",
                    f"{height}mm",
                    "--margin-top",
                    f"{m_top}mm",
                    "--margin-right",
                    f"{m_right}mm",
                    "--margin-bottom",
                    f"{m_bottom}mm",
                    "--margin-left",
                    f"{m_left}mm",
                    html_file,
                    output_file,
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    raise Exception(f"wkhtmltopdf failed: {result.stderr}")

            self.status_label.set_text(f"Success! Created: {Path(output_file).name}")
            self.show_info("Success", f"PDF created successfully:\n{output_file}")

        except FileNotFoundError:
            self.status_label.set_text("Error: Tool not found")
            self.show_error(
                "Error", "wkhtmltopdf or pdfcrop not found. Please install them first."
            )
        except Exception as e:
            self.status_label.set_text("Error during conversion")
            self.show_error("Error", str(e))
        finally:
            self.convert_btn.set_sensitive(True)
            self.progress_bar.hide()

        return False  # Don't repeat


def main():
    win = PDFConverterWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()

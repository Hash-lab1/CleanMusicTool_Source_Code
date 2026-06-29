import queue
import threading
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.app_controller import AppController
from src.logger import write_to_textbox, clear_textbox
from src.settings_manager import load_settings, save_settings


class CleanMusicToolUI:
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()

        self.root.title("Clean Music Tool")
        self.root.geometry(self.settings.get("window_size", "1350x900"))
        self.root.minsize(1150, 760)
        self.root.resizable(True, True)

        self.theme_mode = tk.StringVar(value=self.settings.get("theme", "Light"))
        self.current_theme = "Light"

        self.setup_theme(self.theme_mode.get())

        self.log_queue = queue.Queue()
        self.controller = AppController(log_callback=self.queue_log)
        self.root.after(100, self.process_log_queue)

        self.selected_files = []

        self.input_folder = tk.StringVar(value=self.settings.get("last_input_folder", ""))
        self.output_folder = tk.StringVar(value=self.settings.get("last_output_folder", ""))
        self.include_subfolders = tk.BooleanVar(value=False)
        self.selected_files_text = tk.StringVar(value="No files selected")

        self.rename_mode = tk.StringVar(value="Clean official audio filename")
        self.separator_text = tk.StringVar(value=" - ")
        self.split_keep_mode = tk.StringVar(value="Keep after first separator")
        self.separator_replacement = tk.StringVar()
        self.text_to_remove = tk.StringVar()
        self.find_text = tk.StringVar()
        self.replace_text = tk.StringVar()
        self.prefix_text = tk.StringVar()
        self.suffix_text = tk.StringVar()
        self.number_start = tk.StringVar(value="1")
        self.rename_copy_mode = tk.BooleanVar(value=True)

        self.meta_fields = {
            "Title": tk.BooleanVar(value=True),
            "Artist": tk.BooleanVar(value=False),
            "Album": tk.BooleanVar(value=False),
            "Album Artist": tk.BooleanVar(value=False),
            "Genre": tk.BooleanVar(value=False),
            "Year": tk.BooleanVar(value=False),
            "Track Number": tk.BooleanVar(value=False),
            "Composer": tk.BooleanVar(value=False),
            "Comment": tk.BooleanVar(value=False),
        }

        self.metadata_mode = tk.StringVar(value="Remove specific text")
        self.meta_fixed_value = tk.StringVar()
        self.meta_text_to_remove = tk.StringVar()
        self.meta_find_text = tk.StringVar()
        self.meta_replace_text = tk.StringVar()
        self.meta_separator = tk.StringVar(value=" - ")
        self.meta_split_keep_mode = tk.StringVar(value="Keep after first separator")
        self.copy_from_field = tk.StringVar(value="Artist")
        self.copy_to_field = tk.StringVar(value="Album Artist")

        self.convert_format = tk.StringVar(value=self.settings.get("default_audio_format", "mp3"))
        self.convert_quality = tk.StringVar(value="192k")

        self.folder_tool_mode = tk.StringVar(value="Extract songs from subfolders into one folder")
        self.folder_copy_move = tk.StringVar(value=self.settings.get("default_copy_move_mode", "Copy"))
        self.organise_by = tk.StringVar(value="Artist from filename")

        self.spotify_url = tk.StringVar()
        self.spotdl_format = tk.StringVar(value=self.settings.get("default_spotdl_format", "mp3"))
        self.spotdl_quality = tk.StringVar(value="auto")

        self.default_format = tk.StringVar(value=self.settings.get("default_audio_format", "mp3"))
        self.default_spotdl_format = tk.StringVar(value=self.settings.get("default_spotdl_format", "mp3"))
        self.default_copy_mode = tk.StringVar(value=self.settings.get("default_copy_move_mode", "Copy"))

        self.create_widgets()
        self.apply_theme_to_widgets()

    # ------------------------------------------------------------------
    # Theme / Buttons
    # ------------------------------------------------------------------

    def get_palette(self, theme_name=None):
        theme = theme_name or self.theme_mode.get()

        if theme == "Dark":
            return {
                "bg": "#0f172a",
                "panel": "#111827",
                "text": "#e5e7eb",
                "muted": "#94a3b8",
                "field": "#020617",
                "field_text": "#e5e7eb",
                "border": "#334155",
                "log_bg": "#020617",
                "log_fg": "#d1d5db",
                "tree_bg": "#111827",
                "tree_fg": "#e5e7eb",
                "tree_heading": "#334155",
                "tab_selected": "#1d4ed8",
                "tab_normal": "#1f2937",
            }

        return {
            "bg": "#f4f7fb",
            "panel": "#ffffff",
            "text": "#111827",
            "muted": "#475569",
            "field": "#ffffff",
            "field_text": "#111827",
            "border": "#cbd5e1",
            "log_bg": "#0f172a",
            "log_fg": "#e5e7eb",
            "tree_bg": "#ffffff",
            "tree_fg": "#111827",
            "tree_heading": "#e5e7eb",
            "tab_selected": "#dbeafe",
            "tab_normal": "#f8fafc",
        }

    def setup_theme(self, theme_name="Light"):
        self.current_theme = theme_name
        palette = self.get_palette(theme_name)
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.root.configure(bg=palette["bg"])

        style.configure("TFrame", background=palette["bg"])
        style.configure("TLabelframe", background=palette["bg"], borderwidth=1, relief="solid")
        style.configure(
            "TLabelframe.Label",
            background=palette["bg"],
            foreground=palette["text"],
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("TLabel", background=palette["bg"], foreground=palette["text"], font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=palette["bg"], foreground=palette["text"], font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background=palette["bg"], foreground=palette["muted"], font=("Segoe UI", 10))
        style.configure("TCheckbutton", background=palette["bg"], foreground=palette["text"])
        style.configure("TNotebook", background=palette["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8), font=("Segoe UI", 10), background=palette["tab_normal"])
        style.map(
            "TNotebook.Tab",
            background=[("selected", palette["tab_selected"])],
            foreground=[("selected", "#2563eb" if theme_name != "Dark" else "#ffffff")],
        )

        style.configure(
            "Treeview",
            rowheight=28,
            font=("Segoe UI", 10),
            background=palette["tree_bg"],
            fieldbackground=palette["tree_bg"],
            foreground=palette["tree_fg"],
            bordercolor=palette["border"],
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background=palette["tree_heading"],
            foreground=palette["text"],
        )
        style.configure("Horizontal.TProgressbar", thickness=16)

    def apply_theme_to_widgets(self):
        palette = self.get_palette()
        self.root.configure(bg=palette["bg"])

        if hasattr(self, "log_text"):
            self.log_text.configure(bg=palette["log_bg"], fg=palette["log_fg"], insertbackground=palette["log_fg"])

        self._apply_theme_recursive(self.root)

    def _apply_theme_recursive(self, widget):
        palette = self.get_palette()

        for child in widget.winfo_children():
            try:
                if isinstance(child, tk.Button):
                    kind = getattr(child, "_button_kind", "secondary")
                    self.style_button(child, kind)
                elif isinstance(child, tk.Entry):
                    child.configure(bg=palette["field"], fg=palette["field_text"], insertbackground=palette["field_text"])
            except tk.TclError:
                pass

            self._apply_theme_recursive(child)

    def style_button(self, button, kind="secondary"):
        colors = {
            "primary": ("#2563eb", "#ffffff", "#1d4ed8"),
            "success": ("#16a34a", "#ffffff", "#15803d"),
            "warning": ("#f59e0b", "#111827", "#d97706"),
            "danger": ("#dc2626", "#ffffff", "#b91c1c"),
            "secondary": ("#e2e8f0", "#111827", "#cbd5e1"),
            "dark_secondary": ("#334155", "#e5e7eb", "#475569"),
        }

        if self.theme_mode.get() == "Dark" and kind == "secondary":
            kind = "dark_secondary"

        bg, fg, active_bg = colors.get(kind, colors["secondary"])
        button._button_kind = kind
        button.configure(
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
        )

    def make_button(self, parent, text, command, kind="secondary"):
        button = tk.Button(parent, text=text, command=command)
        self.style_button(button, kind)
        return button

    # ------------------------------------------------------------------
    # Main UI
    # ------------------------------------------------------------------

    def create_widgets(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(title_frame, text="Clean Music Tool", style="Title.TLabel").pack(side="left")
        ttk.Label(
            title_frame,
            text="Rename • Metadata • Convert • Folder Tools • Spotify / spotDL",
            style="Subtitle.TLabel",
        ).pack(side="left", padx=18)

        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky="nsew")

        self.rename_tab = ttk.Frame(self.notebook, padding=10)
        self.metadata_tab = ttk.Frame(self.notebook, padding=10)
        self.converter_tab = ttk.Frame(self.notebook, padding=10)
        self.folder_tools_tab = ttk.Frame(self.notebook, padding=10)
        self.spotdl_tab = ttk.Frame(self.notebook, padding=10)
        self.settings_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.rename_tab, text="Rename Tools")
        self.notebook.add(self.metadata_tab, text="Metadata Editor")
        self.notebook.add(self.converter_tab, text="Format Converter")
        self.notebook.add(self.folder_tools_tab, text="Folder Tools")
        self.notebook.add(self.spotdl_tab, text="Spotify / spotDL")
        self.notebook.add(self.settings_tab, text="Settings")

        self.create_rename_tab()
        self.create_metadata_tab()
        self.create_converter_tab()
        self.create_folder_tools_tab()
        self.create_spotdl_tab()
        self.create_settings_tab()
        self.create_bottom_log(main_frame)

    # ------------------------------------------------------------------
    # Shared folder selection
    # ------------------------------------------------------------------

    def create_folder_selection(self, parent, show_input=True, show_output=True, show_include=True):
        frame = ttk.LabelFrame(parent, text="Folder Selection", padding=10)
        frame.pack(fill="x", pady=(0, 8))
        frame.columnconfigure(1, weight=1)

        row = 0

        if show_input:
            ttk.Label(frame, text="Input Folder").grid(row=row, column=0, sticky="w")
            ttk.Entry(frame, textvariable=self.input_folder).grid(row=row, column=1, sticky="ew", padx=8)
            self.make_button(frame, "Browse", self.browse_input_folder, "secondary").grid(row=row, column=2)
            row += 1

        if show_output:
            ttk.Label(frame, text="Output Folder").grid(row=row, column=0, sticky="w", pady=6)
            ttk.Entry(frame, textvariable=self.output_folder).grid(row=row, column=1, sticky="ew", padx=8, pady=6)
            self.make_button(frame, "Browse", self.browse_output_folder, "secondary").grid(row=row, column=2, pady=6)
            row += 1

        if show_include:
            ttk.Checkbutton(frame, text="Include subfolders", variable=self.include_subfolders).grid(row=row, column=1, sticky="w", padx=8)

    def browse_input_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.input_folder.set(folder)
            self.queue_log(f"Input folder selected: {folder}")

    def browse_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder.set(folder)
            self.queue_log(f"Output folder selected: {folder}")

    def browse_files(self):
        files = filedialog.askopenfilenames(
            title="Select music files",
            filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.m4a *.aac *.ogg"), ("All Files", "*.*")],
        )
        if files:
            self.selected_files = list(files)
            self.selected_files_text.set(f"{len(files)} file(s) selected")
            self.queue_log(f"{len(files)} metadata file(s) selected.")

    # ------------------------------------------------------------------
    # Rename tab
    # ------------------------------------------------------------------

    def create_rename_tab(self):
        self.create_folder_selection(self.rename_tab)

        frame = ttk.LabelFrame(self.rename_tab, text="Rename Options", padding=10)
        frame.pack(fill="x", pady=(0, 8))
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Rename Mode").grid(row=0, column=0, sticky="w")
        modes = [
            "Clean official audio filename",
            "Keep Artist - Title format",
            "Artist - Song Title → Song Title Only",
            "Split filename by custom separator",
            "Remove specific text",
            "Find and replace",
            "Add prefix",
            "Add suffix",
            "Number tracks",
        ]

        combo = ttk.Combobox(frame, textvariable=self.rename_mode, values=modes, state="readonly")
        combo.grid(row=0, column=1, sticky="ew", padx=8)
        combo.bind("<<ComboboxSelected>>", self.update_rename_dynamic_options)

        ttk.Checkbutton(
            frame,
            text="Copy files to output folder instead of modifying original",
            variable=self.rename_copy_mode,
        ).grid(row=1, column=1, sticky="w", padx=8, pady=(8, 0))

        self.rename_dynamic_frame = ttk.LabelFrame(self.rename_tab, text="Selected Rename Mode Settings", padding=10)
        self.rename_dynamic_frame.pack(fill="x", pady=(0, 8))
        self.create_rename_dynamic_options()

        buttons = ttk.Frame(self.rename_tab)
        buttons.pack(fill="x", pady=(0, 8))
        self.make_button(buttons, "Preview Rename", self.preview_rename, "primary").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Start Rename Process", self.start_rename_process, "success").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Clear Preview", self.clear_rename_preview_table, "secondary").pack(side="left")

        self.create_rename_preview_table(self.rename_tab)

    def create_rename_dynamic_options(self):
        for widget in self.rename_dynamic_frame.winfo_children():
            widget.destroy()

        mode = self.rename_mode.get()
        self.rename_dynamic_frame.columnconfigure(1, weight=1)
        self.rename_dynamic_frame.columnconfigure(3, weight=1)

        if mode in ["Split filename by custom separator", "Artist - Song Title → Song Title Only"]:
            ttk.Label(self.rename_dynamic_frame, text="User Defined Separator").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.separator_text).grid(row=0, column=1, sticky="ew", padx=8)

        if mode == "Split filename by custom separator":
            ttk.Label(self.rename_dynamic_frame, text="Keep Option").grid(row=0, column=2, sticky="w")
            ttk.Combobox(
                self.rename_dynamic_frame,
                textvariable=self.split_keep_mode,
                values=[
                    "Keep after first separator",
                    "Keep before first separator",
                    "Keep after last separator",
                    "Keep before last separator",
                    "Replace separator with space",
                    "Replace separator with custom text",
                ],
                state="readonly",
            ).grid(row=0, column=3, sticky="ew", padx=8)

            ttk.Label(self.rename_dynamic_frame, text="Replacement Text").grid(row=1, column=0, sticky="w", pady=(8, 0))
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.separator_replacement).grid(row=1, column=1, sticky="ew", padx=8, pady=(8, 0))

        elif mode == "Remove specific text":
            ttk.Label(self.rename_dynamic_frame, text="Text to Remove").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.text_to_remove).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        elif mode == "Find and replace":
            ttk.Label(self.rename_dynamic_frame, text="Find").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.find_text).grid(row=0, column=1, sticky="ew", padx=8)
            ttk.Label(self.rename_dynamic_frame, text="Replace With").grid(row=0, column=2, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.replace_text).grid(row=0, column=3, sticky="ew", padx=8)

        elif mode == "Add prefix":
            ttk.Label(self.rename_dynamic_frame, text="Prefix Text").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.prefix_text).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        elif mode == "Add suffix":
            ttk.Label(self.rename_dynamic_frame, text="Suffix Text").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.suffix_text).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        elif mode == "Number tracks":
            ttk.Label(self.rename_dynamic_frame, text="Start Number").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.rename_dynamic_frame, textvariable=self.number_start, width=15).grid(row=0, column=1, sticky="w", padx=8)

        else:
            ttk.Label(
                self.rename_dynamic_frame,
                text="Example: 01 - 6th Lane - Amma [Official Audio].mp3 → 6th Lane - Amma.mp3",
            ).grid(row=0, column=0, columnspan=4, sticky="w")

        self.apply_theme_to_widgets()

    def update_rename_dynamic_options(self, event=None):
        self.create_rename_dynamic_options()
        self.queue_log(f"Rename mode selected: {self.rename_mode.get()}")

    def collect_rename_options(self):
        return {
            "rename_mode": self.rename_mode.get(),
            "separator": self.separator_text.get(),
            "split_keep_mode": self.split_keep_mode.get(),
            "separator_replacement": self.separator_replacement.get(),
            "text_to_remove": self.text_to_remove.get(),
            "find_text": self.find_text.get(),
            "replace_text": self.replace_text.get(),
            "prefix_text": self.prefix_text.get(),
            "suffix_text": self.suffix_text.get(),
            "number_start": self.number_start.get(),
        }

    def preview_rename(self):
        self.clear_rename_preview_table()
        if not self.input_folder.get():
            messagebox.showwarning("Missing Input Folder", "Please select input folder first.")
            return

        previews = self.controller.rename_preview(
            self.input_folder.get(),
            self.output_folder.get(),
            self.collect_rename_options(),
            self.include_subfolders.get(),
        )

        for item in previews:
            self.rename_preview_tree.insert("", "end", values=(item["original"], item["new_name"], item["action"], item["status"]))

        self.queue_log(f"Rename preview generated: {len(previews)} item(s).")

    def start_rename_process(self):
        if not self.input_folder.get():
            messagebox.showwarning("Missing Input Folder", "Please select input folder first.")
            return

        if not messagebox.askyesno("Confirm Rename", "Apply rename process now?"):
            return

        count = self.controller.rename_apply(
            self.input_folder.get(),
            self.output_folder.get(),
            self.collect_rename_options(),
            self.include_subfolders.get(),
            self.rename_copy_mode.get(),
        )

        messagebox.showinfo("Completed", f"Rename process completed. Files processed: {count}")
        self.queue_log(f"Rename process completed: {count} file(s).")

    def create_rename_preview_table(self, parent):
        frame = ttk.LabelFrame(parent, text="Rename Preview Before Processing", padding=10)
        frame.pack(fill="both", expand=True, pady=(0, 8))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("original", "new", "action", "status")
        self.rename_preview_tree = ttk.Treeview(frame, columns=columns, show="headings", height=9)

        for col, title, width in [
            ("original", "Original", 390),
            ("new", "New / Output", 390),
            ("action", "Action", 150),
            ("status", "Status", 160),
        ]:
            self.rename_preview_tree.heading(col, text=title)
            self.rename_preview_tree.column(col, width=width)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.rename_preview_tree.yview)
        self.rename_preview_tree.configure(yscrollcommand=y_scroll.set)
        self.rename_preview_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")

    def clear_rename_preview_table(self):
        if hasattr(self, "rename_preview_tree"):
            for item in self.rename_preview_tree.get_children():
                self.rename_preview_tree.delete(item)

    # ------------------------------------------------------------------
    # Metadata tab
    # ------------------------------------------------------------------

    def create_metadata_tab(self):
        self.create_folder_selection(self.metadata_tab)

        file_frame = ttk.LabelFrame(self.metadata_tab, text="Or Select Individual Files", padding=10)
        file_frame.pack(fill="x", pady=(0, 8))
        self.make_button(file_frame, "Select Music Files", self.browse_files, "secondary").pack(side="left")
        ttk.Label(file_frame, textvariable=self.selected_files_text).pack(side="left", padx=10)

        field_frame = ttk.LabelFrame(self.metadata_tab, text="Select Metadata Fields to Edit", padding=10)
        field_frame.pack(fill="x", pady=(0, 8))
        for i, (field, variable) in enumerate(self.meta_fields.items()):
            ttk.Checkbutton(field_frame, text=field, variable=variable).grid(row=i // 5, column=i % 5, sticky="w", padx=8, pady=3)

        mode_frame = ttk.LabelFrame(self.metadata_tab, text="Metadata Edit Mode", padding=10)
        mode_frame.pack(fill="x", pady=(0, 8))
        mode_frame.columnconfigure(1, weight=1)
        ttk.Label(mode_frame, text="Edit Mode").grid(row=0, column=0, sticky="w")

        metadata_modes = [
            "Set fixed value",
            "Remove specific text",
            "Find and replace",
            "Split by custom separator",
            "Copy filename to metadata",
            "Copy metadata field to another field",
            "Clear selected field",
            "Remove all metadata",
        ]

        meta_combo = ttk.Combobox(mode_frame, textvariable=self.metadata_mode, values=metadata_modes, state="readonly")
        meta_combo.grid(row=0, column=1, sticky="ew", padx=8)
        meta_combo.bind("<<ComboboxSelected>>", self.update_metadata_dynamic_options)

        self.metadata_dynamic_frame = ttk.LabelFrame(self.metadata_tab, text="Selected Metadata Mode Settings", padding=10)
        self.metadata_dynamic_frame.pack(fill="x", pady=(0, 8))
        self.create_metadata_dynamic_options()

        button_frame = ttk.Frame(self.metadata_tab)
        button_frame.pack(fill="x", pady=(0, 8))
        self.make_button(button_frame, "Preview Metadata Changes", self.preview_metadata, "primary").pack(side="left", padx=(0, 10))
        self.make_button(button_frame, "Apply Metadata Changes", self.apply_metadata, "success").pack(side="left", padx=(0, 10))
        self.make_button(button_frame, "Clear Metadata Preview", self.clear_metadata_preview_table, "secondary").pack(side="left")

        self.create_metadata_preview_table(self.metadata_tab)

    def create_metadata_dynamic_options(self):
        for widget in self.metadata_dynamic_frame.winfo_children():
            widget.destroy()

        mode = self.metadata_mode.get()
        self.metadata_dynamic_frame.columnconfigure(1, weight=1)
        self.metadata_dynamic_frame.columnconfigure(3, weight=1)

        if mode == "Set fixed value":
            ttk.Label(self.metadata_dynamic_frame, text="New Value").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.metadata_dynamic_frame, textvariable=self.meta_fixed_value).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        elif mode == "Remove specific text":
            ttk.Label(self.metadata_dynamic_frame, text="Text to Remove").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.metadata_dynamic_frame, textvariable=self.meta_text_to_remove).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        elif mode == "Find and replace":
            ttk.Label(self.metadata_dynamic_frame, text="Find").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.metadata_dynamic_frame, textvariable=self.meta_find_text).grid(row=0, column=1, sticky="ew", padx=8)
            ttk.Label(self.metadata_dynamic_frame, text="Replace With").grid(row=0, column=2, sticky="w")
            ttk.Entry(self.metadata_dynamic_frame, textvariable=self.meta_replace_text).grid(row=0, column=3, sticky="ew", padx=8)

        elif mode == "Split by custom separator":
            ttk.Label(self.metadata_dynamic_frame, text="Separator").grid(row=0, column=0, sticky="w")
            ttk.Entry(self.metadata_dynamic_frame, textvariable=self.meta_separator).grid(row=0, column=1, sticky="ew", padx=8)
            ttk.Label(self.metadata_dynamic_frame, text="Keep Option").grid(row=0, column=2, sticky="w")
            ttk.Combobox(
                self.metadata_dynamic_frame,
                textvariable=self.meta_split_keep_mode,
                values=[
                    "Keep after first separator",
                    "Keep before first separator",
                    "Keep after last separator",
                    "Keep before last separator",
                ],
                state="readonly",
            ).grid(row=0, column=3, sticky="ew", padx=8)

        elif mode == "Copy metadata field to another field":
            ttk.Label(self.metadata_dynamic_frame, text="Copy From").grid(row=0, column=0, sticky="w")
            ttk.Combobox(self.metadata_dynamic_frame, textvariable=self.copy_from_field, values=list(self.meta_fields.keys()), state="readonly").grid(row=0, column=1, sticky="ew", padx=8)
            ttk.Label(self.metadata_dynamic_frame, text="Copy To").grid(row=0, column=2, sticky="w")
            ttk.Combobox(self.metadata_dynamic_frame, textvariable=self.copy_to_field, values=list(self.meta_fields.keys()), state="readonly").grid(row=0, column=3, sticky="ew", padx=8)

        elif mode == "Remove all metadata":
            ttk.Label(self.metadata_dynamic_frame, text="Warning: This removes all metadata from selected files. Confirmation required.").grid(row=0, column=0, columnspan=4, sticky="w")

        else:
            ttk.Label(self.metadata_dynamic_frame, text="No extra input required for this mode.").grid(row=0, column=0, columnspan=4, sticky="w")

        self.apply_theme_to_widgets()

    def update_metadata_dynamic_options(self, event=None):
        self.create_metadata_dynamic_options()
        self.queue_log(f"Metadata mode selected: {self.metadata_mode.get()}")

    def collect_metadata_options(self):
        return {
            "metadata_mode": self.metadata_mode.get(),
            "fixed_value": self.meta_fixed_value.get(),
            "meta_text_to_remove": self.meta_text_to_remove.get(),
            "meta_find_text": self.meta_find_text.get(),
            "meta_replace_text": self.meta_replace_text.get(),
            "meta_separator": self.meta_separator.get(),
            "meta_split_keep_mode": self.meta_split_keep_mode.get(),
            "copy_from_field": self.copy_from_field.get(),
            "copy_to_field": self.copy_to_field.get(),
        }

    def selected_metadata_fields(self):
        if self.metadata_mode.get() == "Copy metadata field to another field":
            return [self.copy_to_field.get()]
        return [field for field, variable in self.meta_fields.items() if variable.get()]

    def metadata_paths(self):
        paths = []
        if self.input_folder.get():
            paths.append(self.input_folder.get())
        paths.extend(self.selected_files)
        return paths

    def preview_metadata(self):
        paths = self.metadata_paths()
        fields = self.selected_metadata_fields()

        if not paths:
            messagebox.showwarning("Missing Files", "Please select files or an input folder.")
            return

        if not fields and self.metadata_mode.get() != "Remove all metadata":
            messagebox.showwarning("Missing Fields", "Please select at least one metadata field.")
            return

        self.clear_metadata_preview_table()

        previews = self.controller.metadata_preview(paths, fields, self.collect_metadata_options(), self.include_subfolders.get())

        for item in previews:
            self.metadata_preview_tree.insert(
                "",
                "end",
                values=(item["file"], item["field"], item["original"], item["new"], item["action"], item["status"]),
            )

        self.queue_log(f"Metadata preview generated: {len(previews)} change(s).")

    def apply_metadata(self):
        paths = self.metadata_paths()
        fields = self.selected_metadata_fields()

        if not paths:
            messagebox.showwarning("Missing Files", "Please select files or an input folder.")
            return

        if self.metadata_mode.get() == "Remove all metadata":
            if not messagebox.askyesno("Dangerous Action", "Remove ALL metadata from selected files?"):
                return
            fields = list(self.meta_fields.keys())
        else:
            if not fields:
                messagebox.showwarning("Missing Fields", "Please select at least one metadata field.")
                return
            if not messagebox.askyesno("Confirm Metadata", "Apply metadata changes now?"):
                return

        count = self.controller.metadata_apply(paths, fields, self.collect_metadata_options(), self.include_subfolders.get())

        messagebox.showinfo("Completed", f"Metadata process completed. Changes processed: {count}")
        self.queue_log(f"Metadata process completed: {count} change(s).")

    def create_metadata_preview_table(self, parent):
        frame = ttk.LabelFrame(parent, text="Metadata Preview Before Processing", padding=10)
        frame.pack(fill="both", expand=True, pady=(0, 8))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("file", "field", "original", "new", "action", "status")
        self.metadata_preview_tree = ttk.Treeview(frame, columns=columns, show="headings", height=9)

        for col, title, width in [
            ("file", "File", 290),
            ("field", "Field", 110),
            ("original", "Original Value", 230),
            ("new", "New Value", 230),
            ("action", "Action", 180),
            ("status", "Status", 140),
        ]:
            self.metadata_preview_tree.heading(col, text=title)
            self.metadata_preview_tree.column(col, width=width)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.metadata_preview_tree.yview)
        x_scroll = ttk.Scrollbar(frame, orient="horizontal", command=self.metadata_preview_tree.xview)
        self.metadata_preview_tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.metadata_preview_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

    def clear_metadata_preview_table(self):
        if hasattr(self, "metadata_preview_tree"):
            for item in self.metadata_preview_tree.get_children():
                self.metadata_preview_tree.delete(item)

    # ------------------------------------------------------------------
    # Converter tab
    # ------------------------------------------------------------------

    def create_converter_tab(self):
        self.create_folder_selection(self.converter_tab)

        frame = ttk.LabelFrame(self.converter_tab, text="Audio Conversion Options", padding=10)
        frame.pack(fill="x", pady=(0, 8))

        ttk.Label(frame, text="Convert To").grid(row=0, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.convert_format, values=["mp3", "wav", "flac", "m4a", "aac", "ogg"], state="readonly", width=20).grid(row=0, column=1, sticky="w", padx=8)

        ttk.Label(frame, text="Quality").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Combobox(frame, textvariable=self.convert_quality, values=["128k", "192k", "256k", "320k", "lossless"], state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=8, pady=6)

        buttons = ttk.Frame(self.converter_tab)
        buttons.pack(fill="x", pady=(0, 8))
        self.make_button(buttons, "Preview Conversion", self.preview_conversion, "primary").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Start Conversion", self.start_conversion, "success").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Clear Conversion Preview", self.clear_conversion_preview_table, "secondary").pack(side="left")

        self.create_conversion_preview_table(self.converter_tab)

    def preview_conversion(self):
        if not self.input_folder.get() or not self.output_folder.get():
            messagebox.showwarning("Missing Folder", "Please select input and output folders.")
            return

        self.clear_conversion_preview_table()
        previews = self.controller.conversion_preview(self.input_folder.get(), self.output_folder.get(), self.convert_format.get(), self.include_subfolders.get())

        for item in previews:
            self.conversion_preview_tree.insert("", "end", values=(item["source"], item["destination"], item["action"], item["status"]))

        self.queue_log(f"Conversion preview generated: {len(previews)} item(s).")

    def start_conversion(self):
        if not self.input_folder.get() or not self.output_folder.get():
            messagebox.showwarning("Missing Folder", "Please select input and output folders.")
            return

        if not messagebox.askyesno("Confirm Conversion", "Start real FFmpeg conversion now?"):
            return

        try:
            count = self.controller.conversion_apply(self.input_folder.get(), self.output_folder.get(), self.convert_format.get(), self.convert_quality.get(), self.include_subfolders.get())
            messagebox.showinfo("Completed", f"Conversion completed. Files processed: {count}")
            self.queue_log(f"Conversion completed: {count} file(s).")
        except Exception as error:
            messagebox.showerror("Conversion Error", str(error))
            self.queue_log(f"Conversion error: {error}")

    def create_conversion_preview_table(self, parent):
        frame = ttk.LabelFrame(parent, text="Conversion Preview Before Processing", padding=10)
        frame.pack(fill="both", expand=True, pady=(0, 8))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("source", "destination", "action", "status")
        self.conversion_preview_tree = ttk.Treeview(frame, columns=columns, show="headings", height=9)

        for col, title, width in [
            ("source", "Source", 430),
            ("destination", "Destination", 430),
            ("action", "Action", 150),
            ("status", "Status", 120),
        ]:
            self.conversion_preview_tree.heading(col, text=title)
            self.conversion_preview_tree.column(col, width=width)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.conversion_preview_tree.yview)
        self.conversion_preview_tree.configure(yscrollcommand=y_scroll.set)
        self.conversion_preview_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")

    def clear_conversion_preview_table(self):
        if hasattr(self, "conversion_preview_tree"):
            for item in self.conversion_preview_tree.get_children():
                self.conversion_preview_tree.delete(item)

    # ------------------------------------------------------------------
    # Folder tools tab
    # ------------------------------------------------------------------

    def create_folder_tools_tab(self):
        self.create_folder_selection(self.folder_tools_tab, show_include=False)

        frame = ttk.LabelFrame(self.folder_tools_tab, text="Folder Tool Options", padding=10)
        frame.pack(fill="x", pady=(0, 8))
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Folder Tool Mode").grid(row=0, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.folder_tool_mode, values=["Extract songs from subfolders into one folder", "Organise songs into folders"], state="readonly").grid(row=0, column=1, sticky="ew", padx=8)

        ttk.Label(frame, text="Copy / Move").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Combobox(frame, textvariable=self.folder_copy_move, values=["Copy", "Move"], state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=8, pady=6)

        ttk.Label(frame, text="Organise By").grid(row=2, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.organise_by, values=["Artist from filename", "File extension"], state="readonly").grid(row=2, column=1, sticky="w", padx=8)

        buttons = ttk.Frame(self.folder_tools_tab)
        buttons.pack(fill="x", pady=(0, 8))
        self.make_button(buttons, "Preview Folder Action", self.preview_folder_action, "primary").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Start Folder Action", self.start_folder_action, "success").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Clear Folder Preview", self.clear_folder_preview_table, "secondary").pack(side="left")

        self.create_folder_preview_table(self.folder_tools_tab)

    def preview_folder_action(self):
        if not self.input_folder.get() or not self.output_folder.get():
            messagebox.showwarning("Missing Folder", "Please select input and output folders.")
            return

        self.clear_folder_preview_table()
        previews = self.controller.folder_preview(self.input_folder.get(), self.output_folder.get(), self.folder_tool_mode.get(), self.organise_by.get(), self.separator_text.get())

        for item in previews:
            self.folder_preview_tree.insert("", "end", values=(item["source"], item["destination"], item["action"], item["status"]))

        self.queue_log(f"Folder preview generated: {len(previews)} item(s).")

    def start_folder_action(self):
        if not self.input_folder.get() or not self.output_folder.get():
            messagebox.showwarning("Missing Folder", "Please select input and output folders.")
            return

        if self.folder_copy_move.get() == "Move":
            if not messagebox.askyesno("Move Warning", "Move mode changes original folder. Continue?"):
                return
        else:
            if not messagebox.askyesno("Confirm Folder Action", "Start folder action now?"):
                return

        count = self.controller.folder_apply(self.input_folder.get(), self.output_folder.get(), self.folder_tool_mode.get(), self.folder_copy_move.get(), self.organise_by.get(), self.separator_text.get())

        messagebox.showinfo("Completed", f"Folder action completed. Files processed: {count}")
        self.queue_log(f"Folder action completed: {count} file(s).")

    def create_folder_preview_table(self, parent):
        frame = ttk.LabelFrame(parent, text="Folder Action Preview Before Processing", padding=10)
        frame.pack(fill="both", expand=True, pady=(0, 8))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("source", "destination", "action", "status")
        self.folder_preview_tree = ttk.Treeview(frame, columns=columns, show="headings", height=9)

        for col, title, width in [
            ("source", "Source", 430),
            ("destination", "Destination", 430),
            ("action", "Action", 170),
            ("status", "Status", 120),
        ]:
            self.folder_preview_tree.heading(col, text=title)
            self.folder_preview_tree.column(col, width=width)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.folder_preview_tree.yview)
        self.folder_preview_tree.configure(yscrollcommand=y_scroll.set)
        self.folder_preview_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")

    def clear_folder_preview_table(self):
        if hasattr(self, "folder_preview_tree"):
            for item in self.folder_preview_tree.get_children():
                self.folder_preview_tree.delete(item)

    # ------------------------------------------------------------------
    # spotDL tab
    # ------------------------------------------------------------------

    def create_spotdl_tab(self):
        self.create_folder_selection(self.spotdl_tab, show_input=False, show_output=True, show_include=False)

        frame = ttk.LabelFrame(self.spotdl_tab, text="Spotify / spotDL Download Options", padding=10)
        frame.pack(fill="x", pady=(0, 8))
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Spotify URL").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.spotify_url).grid(row=0, column=1, columnspan=3, sticky="ew", padx=8)

        ttk.Label(frame, text="Audio Type").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Combobox(frame, textvariable=self.spotdl_format, values=["mp3", "m4a", "flac", "wav", "ogg"], state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=8, pady=6)

        ttk.Label(frame, text="Quality").grid(row=1, column=2, sticky="w")
        ttk.Combobox(frame, textvariable=self.spotdl_quality, values=["auto", "128k", "192k", "256k", "320k"], state="readonly", width=20).grid(row=1, column=3, sticky="w", padx=8)

        self.spotdl_button_frame = ttk.Frame(self.spotdl_tab)
        self.spotdl_button_frame.pack(fill="x", pady=(0, 8))

        self.make_button(self.spotdl_button_frame, "Check spotDL", self.check_spotdl_status, "secondary").pack(side="left", padx=(0, 10))
        self.make_button(self.spotdl_button_frame, "Install / Update spotDL", self.install_update_spotdl, "warning").pack(side="left", padx=(0, 10))
        self.make_button(self.spotdl_button_frame, "Check FFmpeg", self.check_ffmpeg, "secondary").pack(side="left", padx=(0, 10))
        self.make_button(self.spotdl_button_frame, "Download", self.download_spotify, "success").pack(side="left")

        progress_frame = ttk.LabelFrame(self.spotdl_tab, text="Download Progress", padding=10)
        progress_frame.pack(fill="x", pady=(0, 8))
        progress_frame.columnconfigure(0, weight=1)

        self.spotdl_status_label = ttk.Label(progress_frame, text="Ready", font=("Segoe UI", 10, "bold"))
        self.spotdl_status_label.grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.spotdl_progress = ttk.Progressbar(progress_frame, mode="indeterminate")
        self.spotdl_progress.grid(row=1, column=0, sticky="ew")

        table_frame = ttk.LabelFrame(self.spotdl_tab, text="spotDL Song Progress", padding=10)
        table_frame.pack(fill="both", expand=True, pady=(0, 8))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("time", "status", "details")
        self.spotdl_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=9)
        self.spotdl_tree.heading("time", text="Time")
        self.spotdl_tree.heading("status", text="Status")
        self.spotdl_tree.heading("details", text="Details")
        self.spotdl_tree.column("time", width=90)
        self.spotdl_tree.column("status", width=160)
        self.spotdl_tree.column("details", width=850)

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.spotdl_tree.yview)
        self.spotdl_tree.configure(yscrollcommand=y_scroll.set)
        self.spotdl_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")

        ttk.Label(
            self.spotdl_tab,
            text="Note: spotDL only needs Spotify URL and Output Folder. Input folder is not required.",
            foreground="gray",
        ).pack(anchor="w")

    def check_spotdl_status(self):
        ok, msg = self.controller.spotdl_check()
        self.queue_log(msg)
        messagebox.showinfo("spotDL Status", msg)

    def install_update_spotdl(self):
        self.queue_log("Installing / updating spotDL in background...")
        self.set_spotdl_buttons_state("disabled")
        thread = threading.Thread(target=self.run_spotdl_install_thread, daemon=True)
        thread.start()

    def run_spotdl_install_thread(self):
        try:
            result = self.controller.spotdl_install_update()
            self.queue_log(f"spotDL install/update finished with code: {result}")
            self.root.after(0, lambda: messagebox.showinfo("Completed", "spotDL install/update finished."))
        except Exception as error:
            error_message = str(error)
            self.queue_log(f"spotDL install/update error: {error_message}")
            self.root.after(0, lambda: messagebox.showerror("spotDL Error", error_message))
        finally:
            self.root.after(0, lambda: self.set_spotdl_buttons_state("normal"))

    def check_ffmpeg(self):
        ok, msg = self.controller.ffmpeg_check()
        self.queue_log(msg)
        messagebox.showinfo("FFmpeg Status", msg)

    def download_spotify(self):
        if not self.spotify_url.get().strip():
            messagebox.showwarning("Missing Spotify URL", "Please enter Spotify URL first.")
            return

        if not self.output_folder.get():
            messagebox.showwarning("Missing Output Folder", "Please select output folder first.")
            return

        self.clear_spotdl_progress_table()
        self.update_spotdl_status("Starting download...")
        self.spotdl_progress.start(10)

        self.queue_log("Starting spotDL download in background...")
        self.set_spotdl_buttons_state("disabled")

        thread = threading.Thread(target=self.run_spotdl_download_thread, daemon=True)
        thread.start()

    def run_spotdl_download_thread(self):
        try:
            self.controller.spotdl_download(self.spotify_url.get().strip(), self.output_folder.get(), self.spotdl_format.get(), self.spotdl_quality.get())
            self.queue_log("spotDL download completed.")
            self.root.after(0, lambda: self.update_spotdl_status("Completed"))
            self.root.after(0, lambda: self.spotdl_progress.stop())
            self.root.after(0, lambda: messagebox.showinfo("Completed", "spotDL download completed."))
        except Exception as error:
            error_message = str(error)
            self.queue_log(f"spotDL error: {error_message}")
            self.root.after(0, lambda: self.update_spotdl_status("Download failed"))
            self.root.after(0, lambda: self.spotdl_progress.stop())
            self.root.after(0, lambda: messagebox.showerror("spotDL Error", error_message))
        finally:
            self.root.after(0, lambda: self.set_spotdl_buttons_state("normal"))

    def set_spotdl_buttons_state(self, state):
        if hasattr(self, "spotdl_button_frame"):
            for widget in self.spotdl_button_frame.winfo_children():
                try:
                    widget.configure(state=state)
                except tk.TclError:
                    pass

    def clear_spotdl_progress_table(self):
        if hasattr(self, "spotdl_tree"):
            for item in self.spotdl_tree.get_children():
                self.spotdl_tree.delete(item)

    def add_spotdl_progress_item(self, status, details):
        if not hasattr(self, "spotdl_tree"):
            return
        current_time = datetime.now().strftime("%H:%M:%S")
        self.spotdl_tree.insert("", "end", values=(current_time, status, details))
        children = self.spotdl_tree.get_children()
        if children:
            self.spotdl_tree.see(children[-1])

    def update_spotdl_status(self, text):
        if hasattr(self, "spotdl_status_label"):
            self.spotdl_status_label.configure(text=text)

    def handle_spotdl_log_line(self, message):
        message_lower = message.lower()

        if "processing query" in message_lower:
            self.add_spotdl_progress_item("Processing", message)
            self.update_spotdl_status("Processing Spotify URL...")
        elif "found" in message_lower and "songs" in message_lower:
            self.add_spotdl_progress_item("Playlist Found", message)
            self.update_spotdl_status(message)
        elif "setting save errors" in message_lower:
            self.add_spotdl_progress_item("Saving", message)
            self.update_spotdl_status("Saving download information...")
        elif "downloading" in message_lower:
            self.add_spotdl_progress_item("Downloading", message)
            self.update_spotdl_status("Downloading song...")
        elif "downloaded" in message_lower:
            self.add_spotdl_progress_item("Downloaded", message)
            self.update_spotdl_status("Song downloaded.")
        elif "skipping" in message_lower or "already exists" in message_lower:
            self.add_spotdl_progress_item("Skipped", message)
            self.update_spotdl_status("Skipped existing song.")
        elif "error" in message_lower or "failed" in message_lower or "traceback" in message_lower:
            self.add_spotdl_progress_item("Error", message)
            self.update_spotdl_status("Error detected.")
        else:
            if (
                "spotdl" in message_lower
                or "song" in message_lower
                or "playlist" in message_lower
                or "youtube" in message_lower
                or "audio" in message_lower
                or "search" in message_lower
            ):
                self.add_spotdl_progress_item("Info", message)

    # ------------------------------------------------------------------
    # Settings tab
    # ------------------------------------------------------------------

    def create_settings_tab(self):
        frame = ttk.LabelFrame(self.settings_tab, text="Default Settings", padding=10)
        frame.pack(fill="x", pady=(0, 8))

        ttk.Label(frame, text="Default Audio Format").grid(row=0, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.default_format, values=["mp3", "wav", "flac", "m4a", "aac", "ogg"], state="readonly", width=20).grid(row=0, column=1, sticky="w", padx=8)

        ttk.Label(frame, text="Default spotDL Format").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Combobox(frame, textvariable=self.default_spotdl_format, values=["mp3", "m4a", "flac", "wav", "ogg"], state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=8, pady=6)

        ttk.Label(frame, text="Default Copy / Move Mode").grid(row=2, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.default_copy_mode, values=["Copy", "Move"], state="readonly", width=20).grid(row=2, column=1, sticky="w", padx=8)

        ttk.Label(frame, text="Theme").grid(row=3, column=0, sticky="w", pady=6)
        self.theme_combo = ttk.Combobox(frame, textvariable=self.theme_mode, values=["Light", "Dark"], state="readonly", width=20)
        self.theme_combo.grid(row=3, column=1, sticky="w", padx=8, pady=6)
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_change)

        buttons = ttk.Frame(self.settings_tab)
        buttons.pack(fill="x", pady=(0, 8))
        self.make_button(buttons, "Save Settings", self.save_settings, "primary").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Reset Settings", self.reset_settings, "secondary").pack(side="left")

    def on_theme_change(self, event=None):
        self.setup_theme(self.theme_mode.get())
        self.apply_theme_to_widgets()
        self.queue_log(f"Theme changed to {self.theme_mode.get()}.")

    def save_settings(self):
        data = {
            "default_audio_format": self.default_format.get(),
            "default_spotdl_format": self.default_spotdl_format.get(),
            "default_copy_move_mode": self.default_copy_mode.get(),
            "last_input_folder": self.input_folder.get(),
            "last_output_folder": self.output_folder.get(),
            "theme": self.theme_mode.get(),
            "window_size": self.root.geometry().split("+")[0],
        }
        save_settings(data)
        self.queue_log("Settings saved.")

    def reset_settings(self):
        self.default_format.set("mp3")
        self.default_spotdl_format.set("mp3")
        self.default_copy_mode.set("Copy")
        self.theme_mode.set("Light")
        self.on_theme_change()
        self.queue_log("Settings reset to default values.")

    # ------------------------------------------------------------------
    # Bottom log
    # ------------------------------------------------------------------

    def create_bottom_log(self, parent):
        frame = ttk.LabelFrame(parent, text="Progress Log / Terminal Output", padding=8)
        frame.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        frame.columnconfigure(0, weight=1)

        self.log_text = tk.Text(frame, height=6, wrap="word", bg="#0f172a", fg="#e5e7eb", insertbackground="#e5e7eb")
        self.log_text.grid(row=0, column=0, sticky="ew")

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=y_scroll.set)
        y_scroll.grid(row=0, column=1, sticky="ns")

        buttons = ttk.Frame(frame)
        buttons.grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.make_button(buttons, "Clear Log", self.clear_log, "secondary").pack(side="left", padx=(0, 10))
        self.make_button(buttons, "Save Log", self.save_log, "secondary").pack(side="left")

    def save_log(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("Log File", "*.log"), ("All Files", "*.*")],
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.log_text.get("1.0", tk.END))
        self.queue_log(f"Log saved: {path}")

    def clear_log(self):
        clear_textbox(self.log_text)

    # ------------------------------------------------------------------
    # Thread-safe logging
    # ------------------------------------------------------------------

    def queue_log(self, message):
        self.log_queue.put(str(message))

    def process_log_queue(self):
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.write_log(message)
                if hasattr(self, "spotdl_tree"):
                    self.handle_spotdl_log_line(message)
        except queue.Empty:
            pass
        self.root.after(100, self.process_log_queue)

    def write_log(self, message):
        if hasattr(self, "log_text"):
            write_to_textbox(self.log_text, message)

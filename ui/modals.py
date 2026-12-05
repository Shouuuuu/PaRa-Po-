import tkinter as tk
from tkinter import ttk, messagebox
import database
import re
import sqlite3


class ModernModalButton(tk.Label):
    def __init__(self, parent, text, command=None, bg="#1D4ED8", hover_bg="#1E40AF",
                 fg="white", font=("Segoe UI", 9, "bold"), padx=14, pady=6,
                 border_color=None, **kwargs):
        super().__init__(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            cursor="hand2",
            **kwargs
        )
        self.command = command
        self.default_bg = bg
        self.hover_bg = hover_bg

        if border_color:
            self.configure(highlightbackground=border_color, highlightthickness=1)

        self.bind("<Enter>", lambda e: self.configure(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.configure(bg=self.default_bg))
        self.bind("<Button-1>", self._on_click)

    def _on_click(self, event):
        if self.command:
            self.command()


class DriverManagerModal(tk.Toplevel):
    def __init__(self, parent, on_update_callback):
        super().__init__(parent)
        self.title("TODA Drivers Management")
        self.geometry("660x530")
        self.resizable(False, False)
        self.on_update_callback = on_update_callback

        self.COLORS = {
            "bg_canvas": "#F1F5F9",
            "bg_card": "#FFFFFF",
            "bg_subcard": "#F8FAFC",
            "navy_dark": "#0F172A",
            "navy_primary": "#1E3A8A",
            "blue_accent": "#2563EB",
            "blue_hover": "#1D4ED8",
            "slate_btn": "#E2E8F0",
            "danger": "#DC2626",
            "border": "#E2E8F0",
            "input_border": "#CBD5E1",
            "text_primary": "#0F172A",
            "text_secondary": "#475569",
            "text_muted": "#64748B",
        }

        self.configure(bg=self.COLORS["bg_canvas"])
        self.create_widgets()
        self.load_drivers()
        self.transient(parent)
        self.grab_set()

    def create_widgets(self):
        header = tk.Frame(self, bg=self.COLORS["navy_dark"], height=52)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        header_inner = tk.Frame(header, bg=self.COLORS["navy_dark"])
        header_inner.pack(side="left", padx=18)

        tk.Label(
            header_inner,
            text="FLEET",
            font=("Segoe UI", 8, "bold"),
            bg=self.COLORS["blue_accent"],
            fg="white",
            padx=7,
            pady=2
        ).pack(side="left", padx=(0, 10))

        tk.Label(
            header_inner,
            text="TODA Drivers Management",
            font=("Segoe UI", 12, "bold"),
            bg=self.COLORS["navy_dark"],
            fg="white"
        ).pack(side="left")

        container = tk.Frame(self, bg=self.COLORS["bg_canvas"])
        container.pack(fill="both", expand=True, padx=16, pady=14)

        form_card = tk.Frame(
            container,
            bg=self.COLORS["bg_card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
            padx=14,
            pady=12
        )
        form_card.pack(fill="x", pady=(0, 12))

        tk.Label(
            form_card,
            text="Register or Edit Driver",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_primary"]
        ).pack(anchor="w")

        tk.Label(
            form_card,
            text="Enter a positive Body # (1, 2, 3...) or click a row below to edit.",
            font=("Segoe UI", 8),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_muted"]
        ).pack(anchor="w", pady=(1, 10))

        inputs_row = tk.Frame(form_card, bg=self.COLORS["bg_card"])
        inputs_row.pack(fill="x")

        body_col = tk.Frame(inputs_row, bg=self.COLORS["bg_card"])
        body_col.pack(side="left", padx=(0, 10))

        tk.Label(
            body_col,
            text="Body #",
            font=("Segoe UI", 8, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 3))

        body_box = tk.Frame(
            body_col,
            bg="white",
            highlightbackground=self.COLORS["input_border"],
            highlightthickness=1
        )
        body_box.pack()

        self.body_entry = tk.Entry(
            body_box,
            width=9,
            font=("Segoe UI", 10),
            bg="white",
            fg=self.COLORS["text_primary"],
            relief="flat",
            bd=5
        )
        self.body_entry.pack()

        name_col = tk.Frame(inputs_row, bg=self.COLORS["bg_card"])
        name_col.pack(side="left", fill="x", expand=True, padx=(0, 12))

        tk.Label(
            name_col,
            text="Driver Full Name",
            font=("Segoe UI", 8, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 3))

        name_box = tk.Frame(
            name_col,
            bg="white",
            highlightbackground=self.COLORS["input_border"],
            highlightthickness=1
        )
        name_box.pack(fill="x")

        self.name_entry = tk.Entry(
            name_box,
            font=("Segoe UI", 10),
            bg="white",
            fg=self.COLORS["text_primary"],
            relief="flat",
            bd=5
        )
        self.name_entry.pack(fill="x")

        btns_col = tk.Frame(inputs_row, bg=self.COLORS["bg_card"])
        btns_col.pack(side="right", anchor="s")

        ModernModalButton(
            btns_col,
            text="+ Add",
            bg=self.COLORS["blue_accent"],
            hover_bg=self.COLORS["blue_hover"],
            fg="white",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=6,
            command=self.handle_add_driver
        ).pack(side="left", padx=(0, 6))

        ModernModalButton(
            btns_col,
            text="Update",
            bg=self.COLORS["navy_primary"],
            hover_bg=self.COLORS["blue_accent"],
            fg="white",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=6,
            command=self.handle_update_driver
        ).pack(side="left")

        table_card = tk.Frame(
            container,
            bg=self.COLORS["bg_card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
            padx=14,
            pady=12
        )
        table_card.pack(fill="both", expand=True)

        footer_bar = tk.Frame(table_card, bg=self.COLORS["bg_card"])
        footer_bar.pack(side="bottom", fill="x", pady=(10, 0))

        ModernModalButton(
            footer_bar,
            text="Toggle Available / Off-Duty",
            bg=self.COLORS["bg_subcard"],
            hover_bg=self.COLORS["slate_btn"],
            fg=self.COLORS["text_primary"],
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=6,
            border_color=self.COLORS["input_border"],
            command=self.handle_toggle_status
        ).pack(side="left")

        ModernModalButton(
            footer_bar,
            text="Delete Driver",
            bg="#FEF2F2",
            hover_bg="#FEE2E2",
            fg=self.COLORS["danger"],
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=6,
            border_color="#FECACA",
            command=self.handle_delete_driver
        ).pack(side="right")

        tree_wrap = tk.Frame(
            table_card,
            bg="white",
            highlightbackground=self.COLORS["border"],
            highlightthickness=1
        )
        tree_wrap.pack(side="top", fill="both", expand=True)

        self.tree = ttk.Treeview(
            tree_wrap,
            columns=("ID", "Body", "Name", "Status"),
            show="headings",
            height=6,
            style="Modern.Treeview"
        )
        self.tree.heading("ID", text="ID")
        self.tree.heading("Body", text="Body #")
        self.tree.heading("Name", text="Driver Name")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=55, anchor="center")
        self.tree.column("Body", width=85, anchor="center")
        self.tree.column("Name", width=270)
        self.tree.column("Status", width=120, anchor="center")

        self.tree.tag_configure("oddrow", background="#FFFFFF")
        self.tree.tag_configure("evenrow", background="#F8FAFC")

        scroll_y = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_driver_select)

    #=============================== IMPORTANT FUNCTIONS(DRIVER MANAGEMENT LOGIC) ==============================

    def load_drivers(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for idx, driver in enumerate(database.get_all_drivers()):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.tree.insert("", "end", values=driver, tags=(tag,))

    def on_driver_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        body_num = str(item["values"][1])
        driver_name = str(item["values"][2])

        self.body_entry.delete(0, tk.END)
        self.body_entry.insert(0, body_num)
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, driver_name)

    def validate_body_number(self, raw_body):
        if not raw_body.isdigit():
            raise ValueError("Body # must be a positive whole number (e.g., 1, 2, 3).")
        body_num = int(raw_body)
        if body_num <= 0:
            raise ValueError("Body # must be 1 or higher (0 and negative numbers are not allowed).")
        return str(body_num)

    def handle_add_driver(self):
        raw_body = self.body_entry.get().strip()
        name = " ".join(self.name_entry.get().strip().split())

        if not raw_body or not name:
            messagebox.showwarning("Input Error", "Please provide both Body # and Driver Name.", parent=self)
            return

        try:
            body = self.validate_body_number(raw_body)
        except ValueError as e:
            messagebox.showwarning("Invalid Body #", str(e), parent=self)
            return

        if len(name) < 2 or not re.fullmatch(r"[A-Za-zÑñ]+(?:[ .'-][A-Za-zÑñ]+)*\.?", name):
            messagebox.showwarning(
                "Invalid Name",
                "Please enter a valid driver name.\n"
                "Only letters, spaces, hyphens (-), apostrophes ('), and middle initials (.) are allowed.",
                parent=self
            )
            return

        existing_drivers = database.get_all_drivers()
        if any(str(d[1]).strip() == body for d in existing_drivers):
            messagebox.showwarning(
                "Duplicate Body #",
                f"Body #{body} is already registered to another driver.",
                parent=self
            )
            return

        try:
            database.add_driver(body, name)
            self.body_entry.delete(0, tk.END)
            self.name_entry.delete(0, tk.END)
            self.load_drivers()
            self.on_update_callback()
        except sqlite3.IntegrityError:
            messagebox.showwarning(
                "Duplicate Body #",
                f"Body #{body} is already registered to another driver.",
                parent=self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add driver:\n{e}", parent=self)

    def handle_update_driver(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection", "Select a driver from the table to update.", parent=self)
            return

        item = self.tree.item(selected[0])
        driver_id = item["values"][0]
        raw_body = self.body_entry.get().strip()
        name = " ".join(self.name_entry.get().strip().split())

        if not raw_body or not name:
            messagebox.showwarning("Input Error", "Please provide both Body # and Driver Name.", parent=self)
            return

        try:
            body = self.validate_body_number(raw_body)
        except ValueError as e:
            messagebox.showwarning("Invalid Body #", str(e), parent=self)
            return

        if len(name) < 2 or not re.fullmatch(r"[A-Za-zÑñ]+(?:[ .'-][A-Za-zÑñ]+)*\.?", name):
            messagebox.showwarning(
                "Invalid Name",
                "Please enter a valid driver name.\n"
                "Only letters, spaces, hyphens (-), apostrophes ('), and middle initials (.) are allowed.",
                parent=self
            )
            return

        existing_drivers = database.get_all_drivers()
        if any(str(d[0]) != str(driver_id) and str(d[1]).strip() == body for d in existing_drivers):
            messagebox.showwarning(
                "Duplicate Body #",
                f"Body #{body} is already assigned to another driver.",
                parent=self
            )
            return

        try:
            database.update_driver(driver_id, body, name)
            self.body_entry.delete(0, tk.END)
            self.name_entry.delete(0, tk.END)
            self.load_drivers()
            self.on_update_callback()
            messagebox.showinfo("Updated", "Driver information updated successfully.", parent=self)
        except sqlite3.IntegrityError:
            messagebox.showwarning(
                "Duplicate Body #",
                f"Body #{body} is already assigned to another driver.",
                parent=self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update driver:\n{e}", parent=self)

    def handle_toggle_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection", "Select a driver to update status.", parent=self)
            return

        item = self.tree.item(selected[0])
        driver_id = item["values"][0]
        current_status = str(item["values"][3])

        new_status = "Off-Duty" if current_status == "Available" else "Available"

        database.update_driver_status_by_id(driver_id, new_status)
        self.load_drivers()
        self.on_update_callback()

    def handle_delete_driver(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection", "Select a driver to delete.", parent=self)
            return

        item = self.tree.item(selected[0])
        driver_id = item["values"][0]
        raw_body = str(item["values"][1]).strip()
        normalized_body = raw_body.lstrip("0") or "0"

        all_trips = database.get_all_trips()
        has_trips = False
        for trip in all_trips:
            trip_driver = str(trip[1]).strip()
            trip_body = trip_driver.split("-")[0].strip()
            normalized_trip_body = trip_body.lstrip("0") or "0"

            if trip_body == raw_body or normalized_trip_body == normalized_body:
                has_trips = True
                break

        if has_trips:
            messagebox.showwarning(
                "Cannot Delete Driver",
                f"Body #{raw_body} already has recorded trips in the log.\n"
                "Please set their status to 'Off-Duty' instead to preserve trip history.",
                parent=self
            )
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to remove this driver?", parent=self):
            database.delete_driver(driver_id)
            self.load_drivers()
            self.on_update_callback()
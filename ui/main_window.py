import tkinter as tk
from tkinter import ttk, messagebox
import config
import database
import api_service
import fare_engine
import exporter
from ui.modals import DriverManagerModal


class ModernButton(tk.Label):
    def __init__(self, parent, text, command=None, bg="#1D4ED8", hover_bg="#1E40AF",
                 fg="white", font=("Segoe UI", 9, "bold"), padx=14, pady=8,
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


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PaRaPo! — Passenger Rate & Point-to-Point TODA Dispatch")
        self.geometry("1120x660")
        self.minsize(1200, 800)

        self.COLORS = {
            "bg_canvas": "#F1F5F9",       
            "bg_card": "#FFFFFF",         
            "bg_subcard": "#F8FAFC",      
            "navy_dark": "#0F172A",      
            "navy_primary": "#1E3A8A",    
            "blue_accent": "#2563EB",     
            "blue_hover": "#1D4ED8",
            "blue_soft": "#EFF6FF",       
            "emerald": "#059669",         
            "emerald_hover": "#047857",
            "danger": "#DC2626",          
            "danger_hover": "#B91C1C",
            "slate_btn": "#E2E8F0",       
            "slate_hover": "#CBD5E1",
            "border": "#E2E8F0",          
            "input_border": "#CBD5E1",
            "text_primary": "#0F172A",
            "text_secondary": "#475569",
            "text_muted": "#64748B",
        }

        self.configure(bg=self.COLORS["bg_canvas"])
        self.current_calculation = None

        self._setup_ttk_styles()
        self.create_layout()
        self.refresh_driver_dropdown()
        self.refresh_trip_table()

    def _setup_ttk_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Modern.TCombobox",
            fieldbackground="white",
            background="white",
            foreground=self.COLORS["text_primary"],
            bordercolor=self.COLORS["input_border"],
            lightcolor=self.COLORS["blue_accent"],
            darkcolor=self.COLORS["input_border"],
            arrowcolor=self.COLORS["navy_primary"],
            padding=6
        )

        style.configure(
            "Modern.Treeview",
            background="white",
            foreground=self.COLORS["text_primary"],
            fieldbackground="white",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F8FAFC",
            foreground=self.COLORS["text_secondary"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(8, 8)
        )
        style.map(
            "Modern.Treeview.Heading",
            background=[("active", "#EFF6FF")]
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", self.COLORS["navy_primary"])]
        )

    def _create_card(self, parent, **pack_kwargs):
        card = tk.Frame(
            parent,
            bg=self.COLORS["bg_card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1
        )
        card.pack(**pack_kwargs)
        return card

    def create_layout(self):
        header = tk.Frame(self, bg=self.COLORS["navy_dark"], height=60)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        brand_frame = tk.Frame(header, bg=self.COLORS["navy_dark"])
        brand_frame.pack(side="left", padx=20)

        badge = tk.Label(
            brand_frame,
            text="ParaPo!",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["blue_accent"],
            fg="white",
            padx=8,
            pady=3
        )
        badge.pack(side="left", padx=(0, 10))

        tk.Label(
            brand_frame,
            text="Passenger Rate & Point-to-Point TODA Dispatch",
            font=("Segoe UI", 13, "bold"),
            bg=self.COLORS["navy_dark"],
            fg="white"
        ).pack(side="left")

        self.header_stats_label = tk.Label(
            header,
            text="Dispatch Console  •  Cabanatuan City",
            font=("Segoe UI", 9),
            bg=self.COLORS["navy_dark"],
            fg="#94A3B8"
        )
        self.header_stats_label.pack(side="right", padx=20)

        workspace = tk.Frame(self, bg=self.COLORS["bg_canvas"])
        workspace.pack(fill="both", expand=True, padx=18, pady=16)

        left_card = self._create_card(workspace, side="left", fill="y", padx=(0, 14))
        left_card.configure(width=355)
        left_card.pack_propagate(False)

        left_inner = tk.Frame(left_card, bg=self.COLORS["bg_card"])
        left_inner.pack(fill="both", expand=True, padx=18, pady=16)

        tk.Label(
            left_inner,
            text="New Dispatch Transaction",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_primary"]
        ).pack(anchor="w")

        tk.Label(
            left_inner,
            text="Calculate route distance and assign an active tricycle.",
            font=("Segoe UI", 8),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_muted"]
        ).pack(anchor="w", pady=(1, 12))

        tk.Label(
            left_inner,
            text="Destination / Landmark",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        entry_wrapper = tk.Frame(
            left_inner,
            bg="white",
            highlightbackground=self.COLORS["input_border"],
            highlightthickness=1
        )
        entry_wrapper.pack(fill="x", pady=(0, 8))

        self.dest_entry = tk.Entry(
            entry_wrapper,
            font=("Segoe UI", 10),
            bg="white",
            fg=self.COLORS["text_primary"],
            relief="flat",
            bd=6
        )
        self.dest_entry.pack(fill="x")
        self.dest_entry.bind("<Return>", lambda e: self.handle_calculate_fare())

        calc_btn = ModernButton(
            left_inner,
            text="Calculate Distance & Fare",
            bg=self.COLORS["navy_primary"],
            hover_bg=self.COLORS["blue_accent"],
            fg="white",
            font=("Segoe UI", 9, "bold"),
            pady=8,
            command=self.handle_calculate_fare
        )
        calc_btn.pack(fill="x", pady=(0, 14))

        tk.Label(
            left_inner,
            text="Passenger Type (20% Discount Eligible)",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 6))

        self.passenger_type_var = tk.StringVar(value="Regular")
        ptype_grid = tk.Frame(left_inner, bg=self.COLORS["bg_card"])
        ptype_grid.pack(fill="x", pady=(0, 12))
        ptype_grid.columnconfigure(0, weight=1)
        ptype_grid.columnconfigure(1, weight=1)

        self.ptype_buttons = {}
        for idx, ptype in enumerate(["Regular", "Student", "Senior", "PWD"]):
            r, c = divmod(idx, 2)
            lbl = tk.Label(
                ptype_grid,
                text=ptype,
                font=("Segoe UI", 9, "bold"),
                pady=6,
                cursor="hand2"
            )
            lbl.grid(row=r, column=c, sticky="ew", padx=(0 if c == 0 else 4, 4 if c == 0 else 0), pady=3)
            lbl.bind("<Button-1>", lambda e, val=ptype: self._select_passenger_type(val))
            self.ptype_buttons[ptype] = lbl

        self._refresh_ptype_pills()

        summary_card = tk.Frame(
            left_inner,
            bg=self.COLORS["blue_soft"],
            highlightbackground="#BFDBFE",
            highlightthickness=1,
            padx=12,
            pady=10
        )
        summary_card.pack(fill="x", pady=(2, 12))

        top_sum_row = tk.Frame(summary_card, bg=self.COLORS["blue_soft"])
        top_sum_row.pack(fill="x")

        tk.Label(
            top_sum_row,
            text="FARE SUMMARY",
            font=("Segoe UI", 8, "bold"),
            bg=self.COLORS["blue_soft"],
            fg=self.COLORS["navy_primary"]
        ).pack(side="left")

        self.dist_label = tk.Label(
            top_sum_row,
            text="Distance: 0.00 km",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["blue_soft"],
            fg=self.COLORS["text_secondary"]
        )
        self.dist_label.pack(side="right")

        self.fare_label = tk.Label(
            summary_card,
            text="₱0.00",
            font=("Segoe UI", 20, "bold"),
            bg=self.COLORS["blue_soft"],
            fg=self.COLORS["navy_primary"]
        )
        self.fare_label.pack(anchor="w", pady=(4, 0))

        tk.Label(
            left_inner,
            text="Assign Active Driver",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.driver_combo = ttk.Combobox(
            left_inner,
            state="readonly",
            font=("Segoe UI", 9),
            style="Modern.TCombobox"
        )
        self.driver_combo.pack(fill="x", pady=(0, 14))

        dispatch_btn = ModernButton(
            left_inner,
            text="Confirm Dispatch",
            bg=self.COLORS["blue_accent"],
            hover_bg=self.COLORS["blue_hover"],
            fg="white",
            font=("Segoe UI", 10, "bold"),
            pady=9,
            command=self.handle_confirm_dispatch
        )
        dispatch_btn.pack(fill="x", pady=(0, 8))

        manage_drivers_btn = ModernButton(
            left_inner,
            text="Manage Drivers Fleet",
            bg=self.COLORS["bg_subcard"],
            hover_bg=self.COLORS["slate_btn"],
            fg=self.COLORS["text_primary"],
            font=("Segoe UI", 9, "bold"),
            pady=7,
            border_color=self.COLORS["input_border"],
            command=self.open_driver_modal
        )
        manage_drivers_btn.pack(fill="x")

        right_col = tk.Frame(workspace, bg=self.COLORS["bg_canvas"])
        right_col.pack(side="right", fill="both", expand=True)

        kpi_row = tk.Frame(right_col, bg=self.COLORS["bg_canvas"])
        kpi_row.pack(fill="x", pady=(0, 12))
        kpi_row.columnconfigure(0, weight=1)
        kpi_row.columnconfigure(1, weight=1)
        kpi_row.columnconfigure(2, weight=1)

        self.kpi_trips_val = self._create_kpi_card(kpi_row, 0, "TOTAL DISPATCHED TRIPS", "0", "Recorded in log")
        self.kpi_rev_val = self._create_kpi_card(kpi_row, 1, "TOTAL FARE COLLECTED", "₱0.00", "Gross terminal fare")
        self.kpi_drivers_val = self._create_kpi_card(kpi_row, 2, "AVAILABLE DRIVERS", "0", "Ready in queue")

        table_card = self._create_card(right_col, fill="both", expand=True)
        table_inner = tk.Frame(table_card, bg=self.COLORS["bg_card"])
        table_inner.pack(fill="both", expand=True, padx=16, pady=14)

        toolbar = tk.Frame(table_inner, bg=self.COLORS["bg_card"])
        toolbar.pack(fill="x", pady=(0, 10))

        tk.Label(
            toolbar,
            text="Dispatched Trips Log",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_primary"]
        ).pack(side="left")

        ModernButton(
            toolbar,
            text="Export CSV",
            bg=self.COLORS["navy_primary"],
            hover_bg=self.COLORS["blue_accent"],
            fg="white",
            font=("Segoe UI", 8, "bold"),
            padx=12,
            pady=5,
            command=exporter.export_trips_to_csv
        ).pack(side="right", padx=(6, 0))

        ModernButton(
            toolbar,
            text="Delete Log",
            bg="#FEF2F2",
            hover_bg="#FEE2E2",
            fg=self.COLORS["danger"],
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=5,
            border_color="#FECACA",
            command=self.handle_delete_trip
        ).pack(side="right", padx=(6, 0))

        search_bar = tk.Frame(table_inner, bg=self.COLORS["bg_subcard"], pady=6, padx=8)
        search_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            search_bar,
            text="Search:",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLORS["bg_subcard"],
            fg=self.COLORS["text_secondary"]
        ).pack(side="left", padx=(2, 6))

        search_box = tk.Frame(
            search_bar,
            bg="white",
            highlightbackground=self.COLORS["input_border"],
            highlightthickness=1
        )
        search_box.pack(side="left", padx=(0, 8))

        self.search_entry = tk.Entry(
            search_box,
            width=26,
            font=("Segoe UI", 9),
            bg="white",
            fg=self.COLORS["text_primary"],
            relief="flat",
            bd=4
        )
        self.search_entry.pack()
        self.search_entry.bind("<Return>", lambda e: self.handle_search())

        ModernButton(
            search_bar,
            text="Filter",
            bg=self.COLORS["blue_accent"],
            hover_bg=self.COLORS["blue_hover"],
            fg="white",
            font=("Segoe UI", 8, "bold"),
            padx=12,
            pady=4,
            command=self.handle_search
        ).pack(side="left", padx=(0, 4))

        ModernButton(
            search_bar,
            text="Reset",
            bg="white",
            hover_bg=self.COLORS["slate_btn"],
            fg=self.COLORS["text_secondary"],
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
            border_color=self.COLORS["input_border"],
            command=self.handle_reset_search
        ).pack(side="left")

        tree_container = tk.Frame(
            table_inner,
            bg="white",
            highlightbackground=self.COLORS["border"],
            highlightthickness=1
        )
        tree_container.pack(fill="both", expand=True)

        columns = ("ID", "Driver", "Destination", "Distance", "Type", "Fare", "Date")
        self.tree = ttk.Treeview(
            tree_container,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="Modern.Treeview"
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Driver", text="Body #")
        self.tree.heading("Destination", text="Destination")
        self.tree.heading("Distance", text="Dist (km)")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Fare", text="Fare (₱)")
        self.tree.heading("Date", text="Timestamp")

        self.tree.column("ID", width=45, anchor="center")
        self.tree.column("Driver", width=70, anchor="center")
        self.tree.column("Destination", width=210)
        self.tree.column("Distance", width=80, anchor="center")
        self.tree.column("Type", width=80, anchor="center")
        self.tree.column("Fare", width=85, anchor="center")
        self.tree.column("Date", width=145, anchor="center")

        self.tree.tag_configure("oddrow", background="#FFFFFF")
        self.tree.tag_configure("evenrow", background="#F8FAFC")

        scroll_y = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

    def _create_kpi_card(self, parent, col, title, initial_val, subtitle):
        card = tk.Frame(
            parent,
            bg=self.COLORS["bg_card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
            padx=14,
            pady=10
        )
        padx = (0, 8) if col == 0 else ((4, 4) if col == 1 else (8, 0))
        card.grid(row=0, column=col, sticky="ew", padx=padx)

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 8, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_muted"]
        ).pack(anchor="w")

        val_lbl = tk.Label(
            card,
            text=initial_val,
            font=("Segoe UI", 16, "bold"),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["navy_primary"]
        )
        val_lbl.pack(anchor="w", pady=(2, 1))

        tk.Label(
            card,
            text=subtitle,
            font=("Segoe UI", 8),
            bg=self.COLORS["bg_card"],
            fg=self.COLORS["text_muted"]
        ).pack(anchor="w")

        return val_lbl

    def _select_passenger_type(self, value):
        self.passenger_type_var.set(value)
        self._refresh_ptype_pills()
        self.handle_recalculate_discount()

    def _refresh_ptype_pills(self):
        selected = self.passenger_type_var.get()
        for ptype, lbl in self.ptype_buttons.items():
            if ptype == selected:
                lbl.configure(
                    bg=self.COLORS["navy_primary"],
                    fg="white",
                    highlightbackground=self.COLORS["navy_primary"],
                    highlightthickness=1
                )
            else:
                lbl.configure(
                    bg=self.COLORS["bg_subcard"],
                    fg=self.COLORS["text_secondary"],
                    highlightbackground=self.COLORS["input_border"],
                    highlightthickness=1
                )

    def handle_calculate_fare(self):
        destination = self.dest_entry.get().strip()
        if not destination:
            messagebox.showwarning("Input Missing", "Please enter a destination landmark or address.")
            return

        try:
            lat, lon, full_name = api_service.geocode_address(destination)
            distance_km = api_service.get_driving_distance((lat, lon))
            ptype = self.passenger_type_var.get()
            fare_data = fare_engine.calculate_fare(distance_km, ptype)

            self.current_calculation = fare_data
            self.current_calculation["raw_destination"] = destination

            self.dist_label.config(text=f"Distance: {fare_data['distance_km']} km")
            self.fare_label.config(text=f"₱{fare_data['total_fare']:.2f}")

        except (ConnectionError, ValueError) as err:
            messagebox.showerror("Routing Error", str(err))

    def handle_recalculate_discount(self):
        if self.current_calculation:
            ptype = self.passenger_type_var.get()
            fare_data = fare_engine.calculate_fare(self.current_calculation["distance_km"], ptype)
            self.current_calculation.update(fare_data)
            self.fare_label.config(text=f"₱{fare_data['total_fare']:.2f}")

    def handle_confirm_dispatch(self):
        if not self.current_calculation:
            messagebox.showwarning("Incomplete", "Please calculate the fare before dispatching.")
            return

        driver_selection = self.driver_combo.get()
        if not driver_selection:
            messagebox.showwarning("Incomplete", "Please select a driver from the active queue.")
            return

        confirm_msg = (
            f"Are you sure you want to log this dispatch?\n\n"
            f"Driver: {driver_selection}\n"
            f"Destination: {self.current_calculation['raw_destination']}\n"
            f"Distance: {self.current_calculation['distance_km']:.2f} km\n"
            f"Passenger Type: {self.current_calculation['passenger_type']}\n"
            f"Total Fare: ₱{self.current_calculation['total_fare']:.2f}"
        )
        if not messagebox.askyesno("Confirm Dispatch", confirm_msg, parent=self):
            return

        body_number = driver_selection.split(" - ")[0]

        database.log_trip(
            body_number=body_number,
            destination=self.current_calculation["raw_destination"],
            distance_km=self.current_calculation["distance_km"],
            passenger_type=self.current_calculation["passenger_type"],
            fare=self.current_calculation["total_fare"]
        )

        messagebox.showinfo("Dispatched", f"Tricycle #{body_number} dispatched successfully!")

        self.dest_entry.delete(0, tk.END)
        self.dist_label.config(text="Distance: 0.00 km")
        self.fare_label.config(text="₱0.00")
        self.current_calculation = None

        self.refresh_trip_table()

    def handle_search(self):
        query = self.search_entry.get().strip()
        self.refresh_trip_table(query)

    def handle_reset_search(self):
        self.search_entry.delete(0, tk.END)
        self.refresh_trip_table()

    def handle_delete_trip(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a trip log to delete.")
            return

        trip_id = self.tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Confirm Deletion", f"Permanently delete trip record #{trip_id}?"):
            database.delete_trip(trip_id)
            self.refresh_trip_table()

    def refresh_driver_dropdown(self):
        available = database.get_available_drivers()
        options = [f"{d[0]} - {d[1]}" for d in available]
        self.driver_combo["values"] = options
        if options:
            self.driver_combo.current(0)
        else:
            self.driver_combo.set("")
        self.kpi_drivers_val.config(text=str(len(available)))

    def refresh_trip_table(self, query=""):
        for row in self.tree.get_children():
            self.tree.delete(row)

        trips = database.get_all_trips(query)
        total_revenue = 0.0

        for idx, trip in enumerate(trips):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            formatted_trip = list(trip)
            try:
                fare_val = float(trip[5])
                total_revenue += fare_val
                formatted_trip[5] = f"₱{fare_val:.2f}"
            except (ValueError, TypeError):
                pass
            self.tree.insert("", "end", values=formatted_trip, tags=(tag,))
        all_trips = database.get_all_trips() if query else trips
        full_rev = sum(float(t[5]) for t in all_trips) if query else total_revenue
        self.kpi_trips_val.config(text=str(len(all_trips)))
        self.kpi_rev_val.config(text=f"₱{full_rev:,.2f}")

    def open_driver_modal(self):
        DriverManagerModal(self, on_update_callback=self.refresh_driver_dropdown)
import customtkinter as ctk
from datetime import date
from tkinter import ttk, messagebox
from .database import add_repair, get_all_repairs, update_repair_status, delete_repair

COLUMNS = ("ID", "Date In", "Customer", "Contact", "Brand", "Model",
           "IMEI", "Chipset", "Problem", "Tools", "Technician",
           "Status", "Cost (Rs)", "Advance", "Date Out", "Notes")

STATUSES = ["Pending", "In Progress", "Success", "Failed", "Delivered"]


class RepairsFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._build_ui()
        self._load_table()

    def _build_ui(self):
        ctk.CTkLabel(
            self, text="🔧  Repair Records",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(14, 4))

        # ── Form Card ──────────────────────────────────────────────────────────
        form_card = ctk.CTkFrame(self, corner_radius=12)
        form_card.pack(fill="x", padx=20, pady=6)

        self.date_in_var  = ctk.StringVar(value=str(date.today()))
        self.date_out_var = ctk.StringVar()
        self.customer_var = ctk.StringVar()
        self.contact_var  = ctk.StringVar()
        self.brand_var    = ctk.StringVar()
        self.model_var    = ctk.StringVar()
        self.imei_var     = ctk.StringVar()
        self.chipset_var  = ctk.StringVar()
        self.problem_var  = ctk.StringVar()
        self.tools_var    = ctk.StringVar()
        self.tech_var     = ctk.StringVar(value="Yara")
        self.status_var   = ctk.StringVar(value="Pending")
        self.cost_var     = ctk.StringVar(value="0")
        self.advance_var  = ctk.StringVar(value="0")
        self.notes_var    = ctk.StringVar()

        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(fill="x", padx=14, pady=(10, 4))

        row1 = [
            ("Date In",   self.date_in_var,  False),
            ("Customer",  self.customer_var, False),
            ("Contact",   self.contact_var,  False),
            ("Brand",     self.brand_var,    False),
            ("Model",     self.model_var,    False),
            ("IMEI",      self.imei_var,     False),
        ]
        row2 = [
            ("Chipset",    self.chipset_var, False),
            ("Problem",    self.problem_var, False),
            ("Tools",      self.tools_var,   False),
            ("Technician", self.tech_var,    False),
            ("Status",     self.status_var,  True, STATUSES),
            ("Cost (Rs)",  self.cost_var,    False),
        ]
        row3 = [
            ("Advance",   self.advance_var,  False),
            ("Date Out",  self.date_out_var, False),
            ("Notes",     self.notes_var,    False),
        ]

        for row in [row1, row2, row3]:
            self._render_row(fields_frame, row)

        btn_row = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_row.pack(pady=(2, 10))
        ctk.CTkButton(btn_row, text="➕  Add Repair Job", command=self._add,
                      fg_color="#6A1B9A", hover_color="#8E24AA", width=160).pack(side="left", padx=6)
        ctk.CTkButton(btn_row, text="✏️  Update Status", command=self._update_status,
                      fg_color="#00695C", hover_color="#00897B", width=160).pack(side="left", padx=6)
        ctk.CTkButton(btn_row, text="🗑  Delete", command=self._delete,
                      fg_color="#B71C1C", hover_color="#E53935", width=100).pack(side="left", padx=6)

        # ── Filter + Search ───────────────────────────────────────────────────
        filter_row = ctk.CTkFrame(self, fg_color="transparent")
        filter_row.pack(fill="x", padx=20, pady=(4, 2))

        ctk.CTkLabel(filter_row, text="Filter:").pack(side="left", padx=4)
        self.filter_var = ctk.StringVar(value="All")
        self.filter_var.trace_add("write", lambda *_: self._load_table())
        ctk.CTkOptionMenu(filter_row, variable=self.filter_var,
                          values=["All"] + STATUSES, width=130).pack(side="left", padx=4)

        ctk.CTkLabel(filter_row, text="  🔍 Search:").pack(side="left", padx=4)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_table())
        ctk.CTkEntry(filter_row, textvariable=self.search_var, width=240).pack(side="left", padx=4)

        # ── Table ──────────────────────────────────────────────────────────────
        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Repairs.Treeview", background="#1e1e2e", foreground="white",
                        fieldbackground="#1e1e2e", rowheight=26, font=("Segoe UI", 10))
        style.configure("Repairs.Treeview.Heading", background="#6A1B9A",
                        foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Repairs.Treeview", background=[("selected", "#8E24AA")])

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS,
                                 show="headings", height=14, style="Repairs.Treeview")
        for col in COLUMNS:
            w = 80
            if col in ("Problem", "Notes", "Tools"): w = 120
            if col == "IMEI": w = 110
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")

    def _render_row(self, parent, fields):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=3)
        for item in fields:
            is_dropdown = len(item) >= 3 and item[2] is True
            lbl, var = item[0], item[1]
            ctk.CTkLabel(frame, text=lbl, width=88, anchor="e").pack(side="left", padx=(8, 2))
            if is_dropdown:
                ctk.CTkOptionMenu(frame, variable=var, values=item[3], width=130).pack(side="left", padx=4)
            else:
                ctk.CTkEntry(frame, textvariable=var, width=130).pack(side="left", padx=4)

    # ── Logic ──────────────────────────────────────────────────────────────────

    def _on_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0])["values"]
        # cols: ID, DateIn, Customer, Contact, Brand, Model, IMEI, Chipset,
        #       Problem, Tools, Technician, Status, Cost, Advance, DateOut, Notes
        self.date_in_var.set(vals[1])
        self.customer_var.set(vals[2])
        self.contact_var.set(vals[3])
        self.brand_var.set(vals[4])
        self.model_var.set(vals[5])
        self.imei_var.set(vals[6])
        self.chipset_var.set(vals[7])
        self.problem_var.set(vals[8])
        self.tools_var.set(vals[9])
        self.tech_var.set(vals[10])
        self.status_var.set(vals[11])
        self.cost_var.set(str(vals[12]))
        self.advance_var.set(str(vals[13]))
        self.date_out_var.set(vals[14] if vals[14] else "")
        self.notes_var.set(vals[15] if vals[15] else "")
        self._selected_id = vals[0]

    def _add(self):
        if not self.customer_var.get() or not self.brand_var.get() or not self.model_var.get():
            messagebox.showwarning("Missing", "Customer, Brand aur Model zaroori hain!")
            return
        try:
            cost    = float(self.cost_var.get() or 0)
            advance = float(self.advance_var.get() or 0)
        except ValueError:
            messagebox.showerror("Error", "Cost aur Advance sirf number hona chahiye.")
            return

        add_repair({
            "date_in": self.date_in_var.get(),
            "date_out": self.date_out_var.get(),
            "customer": self.customer_var.get(),
            "contact": self.contact_var.get(),
            "brand": self.brand_var.get(),
            "model": self.model_var.get(),
            "imei": self.imei_var.get(),
            "chipset": self.chipset_var.get(),
            "problem": self.problem_var.get(),
            "tools": self.tools_var.get(),
            "technician": self.tech_var.get(),
            "status": self.status_var.get(),
            "repair_cost": cost,
            "advance_paid": advance,
            "notes": self.notes_var.get(),
        })
        self._clear_form()
        self._load_table()
        messagebox.showinfo("✅ Done", "Repair job add ho gaya!")

    def _update_status(self):
        if not hasattr(self, "_selected_id"):
            messagebox.showwarning("Select", "Pehle table mein koi record select karein.")
            return
        update_repair_status(
            self._selected_id,
            self.status_var.get(),
            self.date_out_var.get()
        )
        self._load_table()
        messagebox.showinfo("✅ Updated", f"Status update ho gaya: {self.status_var.get()}")

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Pehle koi row select karein.")
            return
        if not messagebox.askyesno("Delete", "Yeh repair record delete karna chahte hain?"):
            return
        for item in sel:
            row_id = self.tree.item(item)["values"][0]
            delete_repair(row_id)
        if hasattr(self, "_selected_id"):
            del self._selected_id
        self._load_table()

    def _load_table(self):
        self.tree.delete(*self.tree.get_children())
        search = self.search_var.get() if hasattr(self, "search_var") else ""
        filt   = self.filter_var.get() if hasattr(self, "filter_var") else "All"
        rows = get_all_repairs(search, filt)

        tag_colors = {
            "Success":     "success",
            "Failed":      "failed",
            "Pending":     "pending",
            "In Progress": "inprog",
            "Delivered":   "delivered",
        }
        self.tree.tag_configure("success",   foreground="#69F0AE")
        self.tree.tag_configure("failed",    foreground="#FF5252")
        self.tree.tag_configure("pending",   foreground="#FFD740")
        self.tree.tag_configure("inprog",    foreground="#40C4FF")
        self.tree.tag_configure("delivered", foreground="#B388FF")

        for r in rows:
            tag = tag_colors.get(r["status"], "")
            self.tree.insert("", "end", tags=(tag,), values=(
                r["id"], r["date_in"], r["customer"], r["contact"],
                r["brand"], r["model"], r["imei"], r["chipset"],
                r["problem"], r["tools"], r["technician"], r["status"],
                f"{r['repair_cost']:,.0f}", f"{r['advance_paid']:,.0f}",
                r["date_out"] or "", r["notes"] or ""
            ))

    def _clear_form(self):
        for var in [self.customer_var, self.contact_var, self.brand_var, self.model_var,
                    self.imei_var, self.chipset_var, self.problem_var, self.tools_var,
                    self.notes_var, self.date_out_var]:
            var.set("")
        self.tech_var.set("Yara")
        self.status_var.set("Pending")
        self.cost_var.set("0")
        self.advance_var.set("0")
        self.date_in_var.set(str(date.today()))
        if hasattr(self, "_selected_id"):
            del self._selected_id

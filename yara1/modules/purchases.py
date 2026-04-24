import customtkinter as ctk
from datetime import date
from tkinter import ttk, messagebox
from .database import add_purchase, get_all_purchases, delete_purchase

COLUMNS = ("ID", "Date", "Brand", "Model", "IMEI", "Color", "Storage",
           "Condition", "Supplier", "Cost (Rs)", "Qty", "Notes")


class PurchasesFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._build_ui()
        self._load_table()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        ctk.CTkLabel(
            self, text="📦  Purchase / Stock In",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(14, 4))

        # ── Form ──────────────────────────────────────────────────────────────
        form_card = ctk.CTkFrame(self, corner_radius=12)
        form_card.pack(fill="x", padx=20, pady=6)

        fields_top = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_top.pack(fill="x", padx=14, pady=(10, 4))

        self.date_var      = ctk.StringVar(value=str(date.today()))
        self.brand_var     = ctk.StringVar()
        self.model_var     = ctk.StringVar()
        self.imei_var      = ctk.StringVar()
        self.color_var     = ctk.StringVar()
        self.storage_var   = ctk.StringVar()
        self.cond_var      = ctk.StringVar(value="New")
        self.supplier_var  = ctk.StringVar()
        self.cost_var      = ctk.StringVar()
        self.qty_var       = ctk.StringVar(value="1")
        self.notes_var     = ctk.StringVar()

        row1 = [
            ("Date",      self.date_var,     False),
            ("Brand",     self.brand_var,    False),
            ("Model",     self.model_var,    False),
            ("IMEI",      self.imei_var,     False),
            ("Color",     self.color_var,    False),
            ("Storage",   self.storage_var,  False),
        ]
        row2 = [
            ("Condition", self.cond_var,     True,  ["New", "Used", "Refurbished"]),
            ("Supplier",  self.supplier_var, False),
            ("Cost (Rs)", self.cost_var,     False),
            ("Qty",       self.qty_var,      False),
            ("Notes",     self.notes_var,    False),
        ]

        self._render_field_row(fields_top, row1, 0)
        self._render_field_row(fields_top, row2, 1)

        btn_row = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_row.pack(pady=(2, 10))

        ctk.CTkButton(btn_row, text="➕  Add Purchase", command=self._add,
                      fg_color="#1565C0", hover_color="#1E88E5", width=160).pack(side="left", padx=6)
        ctk.CTkButton(btn_row, text="🗑  Delete Selected", command=self._delete,
                      fg_color="#B71C1C", hover_color="#E53935", width=160).pack(side="left", padx=6)

        # ── Search ────────────────────────────────────────────────────────────
        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=20, pady=(4, 2))

        ctk.CTkLabel(search_row, text="🔍 Search:").pack(side="left", padx=4)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_table())
        ctk.CTkEntry(search_row, textvariable=self.search_var, width=280).pack(side="left", padx=4)

        # ── Table ─────────────────────────────────────────────────────────────
        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1e1e2e", foreground="white",
                        fieldbackground="#1e1e2e", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#1565C0",
                        foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#1E88E5")])

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=14)
        for col in COLUMNS:
            w = 90 if col not in ("Notes", "IMEI") else 140
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

    def _render_field_row(self, parent, fields, row_idx):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=3)
        for item in fields:
            is_dropdown = len(item) >= 3 and item[2] is True
            lbl, var = item[0], item[1]
            ctk.CTkLabel(frame, text=lbl, width=80, anchor="e").pack(side="left", padx=(8, 2))
            if is_dropdown:
                choices = item[3]
                ctk.CTkOptionMenu(frame, variable=var, values=choices, width=120).pack(side="left", padx=4)
            else:
                ctk.CTkEntry(frame, textvariable=var, width=120).pack(side="left", padx=4)

    # ── Logic ─────────────────────────────────────────────────────────────────

    def _add(self):
        if not self.brand_var.get() or not self.model_var.get() or not self.cost_var.get():
            messagebox.showwarning("Missing", "Brand, Model aur Cost zaroori hain!")
            return
        try:
            cost = float(self.cost_var.get())
            qty  = int(self.qty_var.get() or 1)
        except ValueError:
            messagebox.showerror("Error", "Cost aur Qty sirf number hona chahiye.")
            return

        add_purchase({
            "date": self.date_var.get(),
            "brand": self.brand_var.get(),
            "model": self.model_var.get(),
            "imei": self.imei_var.get(),
            "color": self.color_var.get(),
            "storage": self.storage_var.get(),
            "condition": self.cond_var.get(),
            "supplier": self.supplier_var.get(),
            "cost_price": cost,
            "quantity": qty,
            "notes": self.notes_var.get(),
        })
        self._clear_form()
        self._load_table()
        messagebox.showinfo("✅ Done", "Purchase record add ho gaya!")

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Pehle koi row select karein.")
            return
        if not messagebox.askyesno("Delete", "Yeh record delete karna chahte hain?"):
            return
        for item in sel:
            row_id = self.tree.item(item)["values"][0]
            delete_purchase(row_id)
        self._load_table()

    def _load_table(self):
        self.tree.delete(*self.tree.get_children())
        rows = get_all_purchases(self.search_var.get() if hasattr(self, "search_var") else "")
        for r in rows:
            self.tree.insert("", "end", values=(
                r["id"], r["date"], r["brand"], r["model"],
                r["imei"], r["color"], r["storage"], r["condition"],
                r["supplier"], f"{r['cost_price']:,.0f}", r["quantity"], r["notes"]
            ))

    def _clear_form(self):
        self.brand_var.set("")
        self.model_var.set("")
        self.imei_var.set("")
        self.color_var.set("")
        self.storage_var.set("")
        self.cond_var.set("New")
        self.supplier_var.set("")
        self.cost_var.set("")
        self.qty_var.set("1")
        self.notes_var.set("")
        self.date_var.set(str(date.today()))

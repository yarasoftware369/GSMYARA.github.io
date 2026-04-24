import customtkinter as ctk
from datetime import date
from tkinter import ttk, messagebox
from .database import add_sale, get_all_sales, delete_sale

COLUMNS = ("ID", "Date", "Brand", "Model", "IMEI", "Color", "Storage",
           "Sale Price (Rs)", "Customer", "Contact", "Payment", "Notes")


class SalesFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._build_ui()
        self._load_table()

    def _build_ui(self):
        ctk.CTkLabel(
            self, text="💰  Sales Record",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(14, 4))

        form_card = ctk.CTkFrame(self, corner_radius=12)
        form_card.pack(fill="x", padx=20, pady=6)

        self.date_var     = ctk.StringVar(value=str(date.today()))
        self.brand_var    = ctk.StringVar()
        self.model_var    = ctk.StringVar()
        self.imei_var     = ctk.StringVar()
        self.color_var    = ctk.StringVar()
        self.storage_var  = ctk.StringVar()
        self.price_var    = ctk.StringVar()
        self.customer_var = ctk.StringVar()
        self.contact_var  = ctk.StringVar()
        self.payment_var  = ctk.StringVar(value="Cash")
        self.notes_var    = ctk.StringVar()

        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(fill="x", padx=14, pady=(10, 4))

        row1_items = [
            ("Date",     self.date_var,    False),
            ("Brand",    self.brand_var,   False),
            ("Model",    self.model_var,   False),
            ("IMEI",     self.imei_var,    False),
            ("Color",    self.color_var,   False),
            ("Storage",  self.storage_var, False),
        ]
        row2_items = [
            ("Price (Rs)", self.price_var,    False),
            ("Customer",   self.customer_var, False),
            ("Contact",    self.contact_var,  False),
            ("Payment",    self.payment_var,  True, ["Cash", "Card", "Online", "Installment"]),
            ("Notes",      self.notes_var,    False),
        ]

        self._render_row(fields_frame, row1_items)
        self._render_row(fields_frame, row2_items)

        btn_row = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_row.pack(pady=(2, 10))
        ctk.CTkButton(btn_row, text="➕  Add Sale", command=self._add,
                      fg_color="#2E7D32", hover_color="#43A047", width=150).pack(side="left", padx=6)
        ctk.CTkButton(btn_row, text="🗑  Delete Selected", command=self._delete,
                      fg_color="#B71C1C", hover_color="#E53935", width=150).pack(side="left", padx=6)

        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=20, pady=(4, 2))
        ctk.CTkLabel(search_row, text="🔍 Search:").pack(side="left", padx=4)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_table())
        ctk.CTkEntry(search_row, textvariable=self.search_var, width=280).pack(side="left", padx=4)

        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1e1e2e", foreground="white",
                        fieldbackground="#1e1e2e", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#2E7D32",
                        foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#43A047")])

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=14)
        for col in COLUMNS:
            w = 110 if col in ("Sale Price (Rs)", "Customer") else 90
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

    def _render_row(self, parent, fields):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=3)
        for item in fields:
            is_dropdown = len(item) >= 3 and item[2] is True
            lbl, var = item[0], item[1]
            ctk.CTkLabel(frame, text=lbl, width=80, anchor="e").pack(side="left", padx=(8, 2))
            if is_dropdown:
                ctk.CTkOptionMenu(frame, variable=var, values=item[3], width=130).pack(side="left", padx=4)
            else:
                ctk.CTkEntry(frame, textvariable=var, width=130).pack(side="left", padx=4)

    def _add(self):
        if not self.brand_var.get() or not self.model_var.get() or not self.price_var.get():
            messagebox.showwarning("Missing", "Brand, Model aur Price zaroori hain!")
            return
        try:
            price = float(self.price_var.get())
        except ValueError:
            messagebox.showerror("Error", "Price sirf number hona chahiye.")
            return

        add_sale({
            "date": self.date_var.get(),
            "brand": self.brand_var.get(),
            "model": self.model_var.get(),
            "imei": self.imei_var.get(),
            "color": self.color_var.get(),
            "storage": self.storage_var.get(),
            "sale_price": price,
            "customer": self.customer_var.get(),
            "contact": self.contact_var.get(),
            "payment_mode": self.payment_var.get(),
            "notes": self.notes_var.get(),
        })
        self._clear_form()
        self._load_table()
        messagebox.showinfo("✅ Done", "Sale record add ho gaya!")

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Pehle koi row select karein.")
            return
        if not messagebox.askyesno("Delete", "Yeh sale record delete karna chahte hain?"):
            return
        for item in sel:
            row_id = self.tree.item(item)["values"][0]
            delete_sale(row_id)
        self._load_table()

    def _load_table(self):
        self.tree.delete(*self.tree.get_children())
        rows = get_all_sales(self.search_var.get() if hasattr(self, "search_var") else "")
        for r in rows:
            self.tree.insert("", "end", values=(
                r["id"], r["date"], r["brand"], r["model"],
                r["imei"], r["color"], r["storage"],
                f"{r['sale_price']:,.0f}", r["customer"],
                r["contact"], r["payment_mode"], r["notes"]
            ))

    def _clear_form(self):
        for var in [self.brand_var, self.model_var, self.imei_var, self.color_var,
                    self.storage_var, self.price_var, self.customer_var,
                    self.contact_var, self.notes_var]:
            var.set("")
        self.payment_var.set("Cash")
        self.date_var.set(str(date.today()))

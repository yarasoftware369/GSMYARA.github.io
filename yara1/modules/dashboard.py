import customtkinter as ctk
from .database import get_dashboard_stats


CARD_COLORS = {
    "purchases":     ("#1565C0", "#1E88E5"),
    "sales":         ("#2E7D32", "#43A047"),
    "repairs":       ("#6A1B9A", "#8E24AA"),
    "pending":       ("#E65100", "#FB8C00"),
    "revenue":       ("#00695C", "#00897B"),
    "profit":        ("#AD1457", "#E91E63"),
    "repair_income": ("#4527A0", "#7E57C2"),
}


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._build_ui()

    def _build_ui(self):
        title = ctk.CTkLabel(
            self, text="📊  Dashboard — Yara Smart Mobile Shop",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title.pack(pady=(18, 6))

        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.refresh()

    def refresh(self):
        for w in self.cards_frame.winfo_children():
            w.destroy()

        stats = get_dashboard_stats()
        profit = stats["revenue"] - stats["cost"]

        card_data = [
            ("📦  Total Purchases", stats["total_purchases"], "purchases"),
            ("💰  Total Sales",     stats["total_sales"],     "sales"),
            ("🔧  Total Repairs",   stats["total_repairs"],   "repairs"),
            ("⏳  Pending Repairs", stats["pending_repairs"], "pending"),
            (f"💵  Sales Revenue",  f"Rs {stats['revenue']:,.0f}", "revenue"),
            (f"📈  Net Profit",     f"Rs {profit:,.0f}",      "profit"),
            (f"🛠  Repair Income",  f"Rs {stats['repair_income']:,.0f}", "repair_income"),
        ]

        cols = 4
        for i, (label, value, color_key) in enumerate(card_data):
            row, col = divmod(i, cols)
            dark, light = CARD_COLORS[color_key]
            card = ctk.CTkFrame(
                self.cards_frame,
                corner_radius=16,
                fg_color=dark,
                border_color=light,
                border_width=2,
            )
            card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew", ipadx=10, ipady=10)
            self.cards_frame.columnconfigure(col, weight=1)

            ctk.CTkLabel(
                card, text=str(value),
                font=ctk.CTkFont(size=28, weight="bold"),
                text_color="white"
            ).pack(pady=(16, 4))

            ctk.CTkLabel(
                card, text=label,
                font=ctk.CTkFont(size=13),
                text_color="#DDDDDD"
            ).pack(pady=(0, 14))

        refresh_btn = ctk.CTkButton(
            self, text="🔄  Refresh",
            command=self.refresh,
            width=140,
            fg_color="#37474F",
            hover_color="#546E7A"
        )
        refresh_btn.pack(pady=12)

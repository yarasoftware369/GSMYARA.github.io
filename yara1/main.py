"""
Yara1 – Smart Mobile Shop Management System
============================================
Run:  python main.py
"""

import customtkinter as ctk
from modules.database import initialize_db
from modules.dashboard import DashboardFrame
from modules.purchases import PurchasesFrame
from modules.sales import SalesFrame
from modules.repairs import RepairsFrame

# ── Theme ─────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


NAV_ITEMS = [
    ("🏠  Dashboard",  "dashboard"),
    ("📦  Purchases",  "purchases"),
    ("💰  Sales",      "sales"),
    ("🔧  Repairs",    "repairs"),
]

ACCENT = "#1565C0"
ACCENT_HOVER = "#1E88E5"
SIDEBAR_BG = "#101820"
SIDEBAR_SEL = "#1E3050"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Yara1 – Smart Mobile Shop")
        self.geometry("1280x760")
        self.minsize(900, 600)
        self._current_page = None
        self._nav_buttons = {}

        self._build_layout()
        self._show_page("dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_layout(self):
        # Left sidebar
        self.sidebar = ctk.CTkFrame(self, width=210, corner_radius=0,
                                    fg_color=SIDEBAR_BG)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Shop logo / name
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color=ACCENT,
                                  corner_radius=0, height=70)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)
        ctk.CTkLabel(
            logo_frame,
            text="📱  Yara Shop",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.sidebar,
            text="MENU",
            font=ctk.CTkFont(size=11),
            text_color="#888"
        ).pack(pady=(18, 4))

        for label, key in NAV_ITEMS:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=44,
                corner_radius=8,
                fg_color="transparent",
                hover_color=SIDEBAR_SEL,
                font=ctk.CTkFont(size=14),
                command=lambda k=key: self._show_page(k),
            )
            btn.pack(fill="x", padx=10, pady=3)
            self._nav_buttons[key] = btn

        # Version label at bottom
        ctk.CTkLabel(
            self.sidebar,
            text="v1.0  ·  Yara1",
            font=ctk.CTkFont(size=10),
            text_color="#555"
        ).pack(side="bottom", pady=12)

        # Right content area
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="#181824")
        self.content.pack(side="left", fill="both", expand=True)

    # ── Navigation ────────────────────────────────────────────────────────────

    def _show_page(self, key: str):
        if self._current_page:
            self._current_page.destroy()

        # Highlight active nav button
        for k, btn in self._nav_buttons.items():
            btn.configure(
                fg_color=ACCENT if k == key else "transparent"
            )

        pages = {
            "dashboard": DashboardFrame,
            "purchases": PurchasesFrame,
            "sales":     SalesFrame,
            "repairs":   RepairsFrame,
        }
        frame_cls = pages.get(key, DashboardFrame)
        self._current_page = frame_cls(self.content)
        self._current_page.pack(fill="both", expand=True)


if __name__ == "__main__":
    initialize_db()
    app = App()
    app.mainloop()

"""Incident/team panels, report form and status log. Owner: Developer 2."""

import time

import customtkinter as ctk

CARD, ROW, MUTED = "#111b33", "#1a2646", "#7c8aa5"
SEVERITY = {5: "#f43f5e", 4: "#fb923c", 3: "#facc15",
            2: "#38bdf8", 1: "#94a3b8"}
GREEN, AMBER, RED = "#34d399", "#fbbf24", "#f43f5e"


def font(size=12, bold=False):
    return ctk.CTkFont("Segoe UI", size, "bold" if bold else "normal")


class Panels(ctk.CTkFrame):
    def __init__(self, parent, on_dispatch, on_report):
        super().__init__(parent, fg_color="transparent", width=420)
        self._on_report = on_report
        self._team_rows = []

        self._incidents = self._list("PENDING INCIDENTS", 120)
        self._teams = self._list("RESCUE TEAMS", 190)

        form = self._card("REPORT INCIDENT")
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=(0, 8))
        self._location = ctk.CTkEntry(row, width=80, placeholder_text="A-K")
        self._location.pack(side="left")
        self._severity = ctk.CTkOptionMenu(row, width=60, values=list("54321"))
        self._severity.pack(side="left", padx=6)
        self._type = ctk.CTkEntry(row, width=130, placeholder_text="medical")
        self._type.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Report", width=80, fg_color=ROW,
                      command=self._report).pack(side="left", padx=(6, 0))

        ctk.CTkButton(self, text="🚨  DISPATCH NEXT", height=46,
                      corner_radius=12, font=font(15, True),
                      fg_color="#e11d48", hover_color="#be123c",
                      command=on_dispatch).pack(fill="x", pady=(0, 8))

        log_card = self._card("ACTIVITY LOG", expand=True)
        self._log = ctk.CTkTextbox(log_card, height=60, fg_color=CARD,
                                   font=font(11), wrap="word")
        self._log.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self._log.tag_config("good", foreground=GREEN)
        self._log.tag_config("warn", foreground=AMBER)
        self._log.tag_config("bad", foreground=RED)
        self._log.configure(state="disabled")
        self._tick()

    def refresh(self, incidents: list, teams: list) -> None:
        self._clear(self._incidents)
        for i in sorted(incidents, key=lambda item: -item.severity):
            row = self._row(self._incidents)
            ctk.CTkLabel(row, text=f"SEV {i.severity}", width=56,
                         corner_radius=6, fg_color=SEVERITY[i.severity],
                         text_color="#0b1224",
                         font=font(11, True)).pack(side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f"#{i.id}  {i.type.title()}",
                         font=font(13, True)).pack(side="left")
            ctk.CTkLabel(row, text=f"Location {i.location}", text_color=MUTED,
                         font=font(11)).pack(side="right", padx=10)

        self._clear(self._teams)
        self._team_rows = []
        for team in teams:
            row = self._row(self._teams)
            ctk.CTkLabel(row, text=f"{team.id}  {team.specialization.title()}"
                                   f"  ·  {team.location}",
                         font=font(13, True)).pack(side="left", padx=10, pady=4)
            status = ctk.CTkLabel(row, font=font(11, True), width=90)
            status.pack(side="right", padx=8)
            bar = ctk.CTkProgressBar(row, width=80, height=6,
                                     progress_color=AMBER)
            self._team_rows.append((team, status, bar))
        self._update_teams()

    def log(self, message: str) -> None:
        text = message.lower()
        tag = ("bad" if "blocked" in text or "nothing" in text
               or "unknown" in text else
               "good" if "available" in text or "reopened" in text
               or "->" in text else "warn")
        self._log.configure(state="normal")
        self._log.insert("end", f"{time.strftime('%H:%M:%S')}  {message}\n",
                         tag)
        self._log.see("end")
        self._log.configure(state="disabled")

    def _update_teams(self) -> None:
        for team, status, bar in self._team_rows:
            if team.available:
                status.configure(text="● Ready", text_color=GREEN)
                bar.pack_forget()
                continue
            left = max(0.0, (team.busy_until or 0) - time.monotonic())
            status.configure(text=f"● Busy {left:.0f}s", text_color=AMBER)
            bar.set(left / team.recovery_seconds)
            bar.pack(side="right")

    def _tick(self) -> None:
        self._update_teams()
        self.after(500, self._tick)

    def _card(self, title: str, expand: bool = False):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12)
        card.pack(fill="both", expand=expand, pady=(0, 8))
        ctk.CTkLabel(card, text=title, text_color=MUTED,
                     font=font(11, True)).pack(anchor="w", padx=12, pady=(4, 0))
        return card

    def _list(self, title: str, height: int):
        frame = ctk.CTkScrollableFrame(self._card(title), height=height,
                                       width=390, fg_color=CARD)
        frame.pack(fill="x", padx=4, pady=(0, 4))
        # Without this the scrollbar forces a 200 px minimum height.
        frame._scrollbar.configure(height=0)
        return frame

    def _row(self, parent):
        row = ctk.CTkFrame(parent, fg_color=ROW, corner_radius=8)
        row.pack(fill="x", pady=2)
        return row

    def _clear(self, frame) -> None:
        for child in frame.winfo_children():
            child.destroy()

    def _report(self) -> None:
        location = self._location.get().strip().upper()
        kind = self._type.get().strip().lower()
        if not location or not kind:
            self.log("Enter both a location and a type.")
            return
        self._on_report(location, int(self._severity.get()), kind)
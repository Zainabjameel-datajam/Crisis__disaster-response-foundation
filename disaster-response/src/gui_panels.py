"""Incident/team panels, report form and status log. Owner: Developer 2."""

import customtkinter as ctk


class Panels(ctk.CTkFrame):
    def __init__(self, parent, on_dispatch, on_report):
        super().__init__(parent)
        self._on_report = on_report

        self._incidents = self._box("Pending incidents", 110)
        self._teams = self._box("Teams", 90)

        ctk.CTkLabel(self, text="Report incident").pack(pady=(8, 2))
        self._location = ctk.CTkEntry(self, placeholder_text="Location (A-E)")
        self._location.pack(fill="x", padx=8, pady=2)
        self._severity = ctk.CTkOptionMenu(self, values=list("54321"))
        self._severity.pack(fill="x", padx=8, pady=2)
        self._type = ctk.CTkEntry(self, placeholder_text="Type, e.g. medical")
        self._type.pack(fill="x", padx=8, pady=2)
        ctk.CTkButton(self, text="Report", command=self._report).pack(
            fill="x", padx=8, pady=2)
        ctk.CTkButton(self, text="Dispatch Next", command=on_dispatch).pack(
            fill="x", padx=8, pady=8)

        self._log = self._box("Status log", 120)

    def refresh(self, incidents: list, teams: list) -> None:
        ordered = sorted(incidents, key=lambda i: -i.severity)
        self._write(self._incidents, [
            f"#{i.id}  sev {i.severity}  {i.type} at {i.location}"
            for i in ordered])
        self._write(self._teams, [
            f"{t.id}  {t.specialization} at {t.location}  "
            f"{'available' if t.available else 'busy'}"
            for t in teams])

    def log(self, message: str) -> None:
        self._log.configure(state="normal")
        self._log.insert("end", message + "\n")
        self._log.see("end")
        self._log.configure(state="disabled")

    def _box(self, title: str, height: int):
        ctk.CTkLabel(self, text=title).pack(pady=(8, 2))
        box = ctk.CTkTextbox(self, height=height, width=300)
        box.pack(fill="both", expand=True, padx=8)
        box.configure(state="disabled")
        return box

    def _write(self, box, lines: list) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("end", "\n".join(lines))
        box.configure(state="disabled")

    def _report(self) -> None:
        location = self._location.get().strip().upper()
        kind = self._type.get().strip().lower()
        if not location or not kind:
            self.log("Enter both a location and a type.")
            return
        self._on_report(location, int(self._severity.get()), kind)


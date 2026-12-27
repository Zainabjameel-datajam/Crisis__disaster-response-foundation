"""Entry point and integration. Owner: Developer 1."""

import customtkinter as ctk

from src.data import getData
from src.dispatch import Dispatcher
from src.graph import Graph
from src.gui_map import MapCanvas
from src.gui_panels import Panels
from src.incident import Incident, Team


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ReliefRoute - Disaster Response Coordination")
        self.geometry("1200x760")
        self.minsize(1050, 660)
        self.configure(fg_color="#070d1c")
        self.after(200, lambda: self.state("zoomed"))

        data = getData()  # the only call to the data layer
        self.graph = Graph(data["nodes"], data["edges"])
        self.incidents = [Incident(**item) for item in data["incidents"]]
        self.teams = [Team(**item) for item in data["teams"]]
        self.dispatcher = Dispatcher(self.graph, self.incidents, self.teams)
        self.next_id = max((i.id for i in self.incidents), default=0) + 1
        self.dispatches = 0

        self.stats = self.build_header()

        self.map = MapCanvas(self, self.graph, data["nodes"],
                             self.on_road_click)
        self.panels = Panels(self, self.on_dispatch, self.on_report)
        self.panels.pack(side="right", fill="y", padx=(0, 12), pady=12)
        self.map.pack(side="left", fill="both", expand=True,
                      padx=12, pady=12)

        self.refresh_panels()
        self.panels.log("System ready.")
        self.after(1000, self.check_recovery)

    def build_header(self) -> list:
        """Title bar with three live counters."""
        header = ctk.CTkFrame(self, fg_color="#111b33", corner_radius=0)
        header.pack(side="top", fill="x")
        ctk.CTkLabel(header, text="🛰  ReliefRoute",
                     font=ctk.CTkFont("Segoe UI", 24, "bold")).pack(
            side="left", padx=20, pady=12)
        ctk.CTkLabel(header, text="Disaster Response Command Center",
                     text_color="#7c8aa5").pack(side="left")
        values = []
        for title, color in (("DISPATCHES", "#38bdf8"),
                             ("TEAMS READY", "#34d399"),
                             ("PENDING", "#f43f5e")):
            box = ctk.CTkFrame(header, fg_color="#1a2646", corner_radius=10)
            box.pack(side="right", padx=(0, 12), pady=8)
            value = ctk.CTkLabel(box, text="0", text_color=color,
                                 font=ctk.CTkFont("Segoe UI", 20, "bold"))
            value.pack(side="left", padx=(14, 8), pady=4)
            ctk.CTkLabel(box, text=title, text_color="#7c8aa5",
                         font=ctk.CTkFont("Segoe UI", 10, "bold")).pack(
                side="left", padx=(0, 14))
            values.append(value)
        return values

    def refresh_panels(self) -> None:
        self.panels.refresh(self.incidents, self.teams)
        self.map.update_markers(self.incidents, self.teams)
        dispatched, ready, pending = self.stats
        dispatched.configure(text=str(self.dispatches))
        ready.configure(text=str(sum(t.available for t in self.teams)))
        pending.configure(text=str(len(self.incidents)))

    def on_dispatch(self) -> None:
        result = self.dispatcher.dispatch_next()
        if result is None:
            self.map.refresh([])
            self.panels.log("Nothing can be dispatched right now.")
            return
        incident, team = result["incident"], result["team"]
        self.incidents.remove(incident)
        self.dispatches += 1
        self.map.refresh(result["path"])
        self.panels.log(
            f"{team.id} -> incident #{incident.id}: "
            f"{' > '.join(result['path'])} ({result['distance']:g} km)")
        self.refresh_panels()

    def on_report(self, location: str, severity: int, kind: str) -> None:
        try:
            incident = Incident(self.next_id, location, severity, kind)
            self.dispatcher.add_incident(incident)
        except ValueError as error:
            self.panels.log(str(error))
            return
        self.next_id += 1
        self.incidents.append(incident)
        self.panels.log(f"Reported #{incident.id}: {kind} at {location}")
        self.refresh_panels()

    def on_road_click(self, u: str, v: str) -> None:
        blocked = any({a, b} == {u, v} and is_blocked
                      for a, b, _, is_blocked in self.graph.roads())
        state = "blocked" if blocked else "reopened"
        self.panels.log(f"Road {u}-{v} {state}.")

    def check_recovery(self) -> None:
        released = self.dispatcher.release_recovered_teams()
        for team in released:
            self.panels.log(f"{team.id} is available again.")
        if released:
            self.refresh_panels()
            if all(team.available for team in self.teams):
                self.map.refresh([])
        self.after(1000, self.check_recovery)


def main() -> None:
    ctk.set_appearance_mode("dark")
    App().mainloop()


if __name__ == "__main__":
    main()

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
        self.geometry("1000x720")

        data = getData()  # the only call to the data layer
        self.graph = Graph(data["nodes"], data["edges"])
        self.incidents = [Incident(**item) for item in data["incidents"]]
        self.teams = [Team(**item) for item in data["teams"]]
        self.dispatcher = Dispatcher(self.graph, self.incidents, self.teams)
        self.next_id = max((i.id for i in self.incidents), default=0) + 1

        self.map = MapCanvas(self, self.graph, data["nodes"],
                             self.on_road_click)
        self.map.pack(side="left", expand=True, padx=10, pady=10)
        self.panels = Panels(self, self.on_dispatch, self.on_report)
        self.panels.pack(side="right", fill="y", padx=10, pady=10)

        self.refresh_panels()
        self.panels.log("System ready.")
        self.after(1000, self.check_recovery)

    def refresh_panels(self) -> None:
        self.panels.refresh(self.incidents, self.teams)

    def on_dispatch(self) -> None:
        result = self.dispatcher.dispatch_next()
        if result is None:
            self.map.refresh([])
            self.panels.log("Nothing can be dispatched right now.")
            return
        incident, team = result["incident"], result["team"]
        self.incidents.remove(incident)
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
        self.after(1000, self.check_recovery)


def main() -> None:
    ctk.set_appearance_mode("dark")
    App().mainloop()


if __name__ == "__main__":
    main()
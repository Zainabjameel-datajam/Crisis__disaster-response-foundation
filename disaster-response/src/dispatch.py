"""Priority queue, team matching and dispatch. Owner: Developer 2."""

from src.dijkstra import dijkstra


class Dispatcher:
    def dispatch_next(self) -> dict | None:
        """Success: {incident, team, path, distance}; otherwise None."""
        raise NotImplementedError

    def add_incident(self, incident) -> None:
        """Add a reported Incident to the pending priority queue."""
        raise NotImplementedError

    def release_recovered_teams(self) -> list:
        """Free teams past their recovery deadline and return them."""
        raise NotImplementedError

"""Priority queue, team matching and dispatch. Owner: Developer 2."""

import heapq
import time
from itertools import count

from src.dijkstra import dijkstra


class Dispatcher:
    def __init__(self, graph, incidents: list, teams: list):
        self._graph = graph
        self._teams = list(teams)
        self._queue = []
        self._order = count()  # breaks severity ties: first in, first out
        for incident in incidents:
            self.add_incident(incident)

    def add_incident(self, incident) -> None:
        """Add a reported Incident to the pending priority queue."""
        self._graph.neighbors(incident.location)  # ValueError if unknown
        # heapq is a min-heap, so severity is negated.
        heapq.heappush(self._queue,
                       (-incident.severity, next(self._order), incident))

    def dispatch_next(self) -> dict | None:
        """Success: {incident, team, path, distance}; otherwise None."""
        skipped = []
        result = None
        while self._queue and result is None:
            entry = heapq.heappop(self._queue)
            result = self._assign(entry[2])
            if result is None:
                skipped.append(entry)
        # Incidents that could not be served stay pending, in the same order.
        for entry in skipped:
            heapq.heappush(self._queue, entry)
        return result

    def release_recovered_teams(self) -> list:
        """Free teams past their recovery deadline and return them."""
        now = time.monotonic()
        released = [team for team in self._teams
                    if team.busy_until is not None and team.busy_until <= now]
        for team in released:
            team.busy_until = None
        return released

    def _assign(self, incident) -> dict | None:
        best = None
        for team in self._teams:
            if not team.available or team.specialization != incident.type:
                continue
            distance, path = dijkstra(self._graph, team.location,
                                      incident.location)
            if distance is not None and (best is None or distance < best[0]):
                best = (distance, team, path)
        if best is None:
            return None
        distance, team, path = best
        team.busy_until = time.monotonic() + team.recovery_seconds
        return {"incident": incident, "team": team,
                "path": path, "distance": distance}


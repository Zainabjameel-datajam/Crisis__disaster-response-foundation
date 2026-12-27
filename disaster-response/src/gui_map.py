
"""Receives a Graph and the selected route."""
"""Map canvas and road-click callbacks. Owner: Developer 1."""

import tkinter as tk
BACKGROUND = "#0f172a"
ROAD = "#64748b"
BLOCKED = "#ef4444"
ROUTE = "#22c55e"
NODE = "#38bdf8"
TEXT = "#e2e8f0"


class MapCanvas(tk.Canvas):
    """Draws the city. Clicking a road blocks or unblocks it."""

    def __init__(self, parent, graph, nodes: list, on_road_click):
        super().__init__(parent, width=600, height=420,
                         bg=BACKGROUND, highlightthickness=0)
        self._graph = graph
        self._points = {n["id"]: (n["x"], n["y"]) for n in nodes}
        self._on_road_click = on_road_click
        self._path = []
        self.refresh([])

    def refresh(self, path: list) -> None:
        """Redraw the map and highlight the given route."""
        self._path = list(path)
        self.delete("all")
        route = {frozenset(pair)
                 for pair in zip(self._path, self._path[1:])}
        for index, road in enumerate(self._graph.roads()):
            u, v, distance, blocked = road
            self._draw_road(f"road{index}", u, v, distance, blocked,
                            frozenset((u, v)) in route)
        for name, (x, y) in self._points.items():
            fill = ROUTE if name in self._path else NODE
            self.create_oval(x - 16, y - 16, x + 16, y + 16,
                             fill=fill, outline=TEXT, width=2)
            self.create_text(x, y, text=name, fill=BACKGROUND,
                             font=("Arial", 12, "bold"))
        self.create_text(10, 10, anchor="nw", fill=TEXT,
                         text="Click a road to block or unblock it")

    def _draw_road(self, tag, u, v, distance, blocked, on_route):
        x1, y1 = self._points[u]
        x2, y2 = self._points[v]
        middle_x, middle_y = (x1 + x2) / 2, (y1 + y2) / 2
        color = BLOCKED if blocked else ROUTE if on_route else ROAD
        self.create_line(x1, y1, x2, y2, fill=color, tags=tag,
                         width=8 if on_route and not blocked else 5,
                         dash=(8, 6) if blocked else "")
        label = f"✕ {distance:g} km" if blocked else f"{distance:g} km"
        self.create_text(middle_x, middle_y - 14, text=label, tags=tag,
                         fill=BLOCKED if blocked else TEXT)
        self.tag_bind(tag, "<Button-1>",
                      lambda event: self._toggle(u, v, blocked))

    def _toggle(self, u: str, v: str, blocked: bool) -> None:
        if blocked:
            self._graph.unblock_road(u, v)
        else:
            self._graph.block_road(u, v)
        self.refresh([])  # the old route may no longer be valid
        self._on_road_click(u, v)
"""Map canvas and road-click callbacks. Owner: Developer 1."""

import base64
import struct
import time
import tkinter as tk
import zlib

BACKGROUND, GRID = "#0b1224", "#141e38"
ROAD, ROAD_EDGE, HOVER = "#475569", "#1e293b", "#94a3b8"
BLOCKED, ROUTE, GLOW, NODE = "#f43f5e", "#34d399", "#0f5c4a", "#38bdf8"
TEXT, MUTED, PILL = "#e2e8f0", "#7c8aa5", "#111b33"
FONT = "Segoe UI"
SEVERITY = {5: "#f43f5e", 4: "#fb923c", 3: "#facc15",
            2: "#38bdf8", 1: "#94a3b8"}


def _png(size: int, pixel) -> bytes:
    """Encode an RGBA image; pixel(dx, dy) gives colour relative to centre."""
    centre = size / 2
    rows = bytearray()
    for row in range(size):
        rows.append(0)  # PNG filter type: none
        for column in range(size):
            rows.extend(pixel(column + 0.5 - centre, row + 0.5 - centre))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b""))


def _rgb(color: str) -> tuple:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


class MapCanvas(tk.Canvas):
    """Draws the city. Clicking a road blocks or unblocks it."""

    def __init__(self, parent, graph, nodes: list, on_road_click):
        super().__init__(parent, width=640, height=480,
                         bg=BACKGROUND, highlightthickness=0)
        self._graph = graph
        self._raw = {n["id"]: (n["x"], n["y"]) for n in nodes}
        self._points = dict(self._raw)
        self._on_road_click = on_road_click
        self._path = []
        self._incidents, self._teams = [], []
        self._sprites = {}  # also keeps Tk images from being garbage-collected
        self._pulses = []
        self._frame = 0
        self._travel_start = self._arrived = None
        self._tick()
        self.bind("<Configure>", lambda event: self._draw())

    def refresh(self, path: list) -> None:
        """Redraw the map, highlight the route and drive a marker along it."""
        self._path = list(path)
        self._travel_start = time.monotonic() if len(path) > 1 else None
        self._arrived = None
        self._draw()

    def _sprite(self, radius, color, fill=None, ring=3, glow=0, alpha=1.0):
        """A cached, anti-aliased disc or ring with an optional soft glow."""
        key = (radius, color, fill, ring, glow, alpha)
        if key not in self._sprites:
            edge, inside = _rgb(color), _rgb(fill or color)

            def pixel(dx, dy):
                distance = (dx * dx + dy * dy) ** 0.5
                cover = _clamp(radius - distance + 0.5)
                inner = _clamp(radius - ring - distance + 0.5)
                if fill is None:  # hollow ring
                    a, rgb = (cover - inner) * alpha, edge
                else:
                    mix = inner / cover if cover else 0
                    rgb = [round(e + (i - e) * mix)
                           for e, i in zip(edge, inside)]
                    a = cover * alpha
                if glow and distance > radius - 0.5:
                    halo = 0.45 * _clamp(1 - (distance - radius) / glow) ** 2
                    if halo > a:
                        a, rgb = halo, edge
                return (*rgb, round(a * 255))

            data = _png(int(radius + glow + 2) * 2, pixel)
            self._sprites[key] = tk.PhotoImage(
                master=self, data=base64.b64encode(data))
        return self._sprites[key]

    def _place(self, x, y, image, tags):
        return self.create_image(x, y, image=image, tags=tags)

    def update_markers(self, incidents: list, teams: list) -> None:
        """Show pending incidents and teams at their locations."""
        self._incidents, self._teams = list(incidents), list(teams)
        self._draw_markers()

    def _draw_markers(self) -> None:
        self.delete("marker")
        self._pulses = []
        for name, (x, y) in self._points.items():
            here = [i for i in self._incidents if i.location == name]
            if here:
                worst = max(i.severity for i in here)
                color = SEVERITY[worst]
                bx, by = x + 32, y - 32
                ring = self._place(bx, by, self._sprite(14, color), "marker")
                self._pulses.append((ring, color))
                self._place(bx, by, self._sprite(14, color, fill=color,
                                                 glow=8), "marker")
                self.create_text(bx, by, text=f"!{worst}", fill=BACKGROUND,
                                 font=(FONT, 10, "bold"), tags="marker")
                if len(here) > 1:
                    self.create_text(bx + 26, by, text=f"x{len(here)}",
                                     fill=color, font=(FONT, 10, "bold"),
                                     tags="marker")
            units = [t for t in self._teams if t.location == name]
            for index, team in enumerate(units):
                tx = x + (index - (len(units) - 1) / 2) * 40
                color = ROUTE if team.available else MUTED
                self.create_line(tx - 8, y + 42, tx + 8, y + 42, width=20,
                                 capstyle="round", fill=color, tags="marker")
                self.create_line(tx - 8, y + 42, tx + 8, y + 42, width=17,
                                 capstyle="round", fill=PILL, tags="marker")
                self.create_text(tx, y + 42, text=team.id, fill=color,
                                 font=(FONT, 9, "bold"), tags="marker")
        self.tag_raise("team")  # keep the moving dot on top

    def _along(self, progress: float) -> tuple:
        """Point at a fraction (0-1) of the way along the route."""
        points = [self._points[name] for name in self._path]
        legs = list(zip(points, points[1:]))
        lengths = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
                   for a, b in legs]
        remaining = progress * sum(lengths)
        for (a, b), length in zip(legs, lengths):
            if remaining <= length:
                break
            remaining -= length
        part = _clamp(remaining / length) if length else 0
        return a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part

    def _tick(self) -> None:
        """One animation loop: pulses, route flow, team travel and arrival."""
        self._frame += 1
        now = time.monotonic()
        for index, (item, color) in enumerate(self._pulses):
            step = (self._frame // 2 + index * 5) % 16
            self.itemconfigure(item, image=self._sprite(
                14 + step, color, ring=2, alpha=round(1 - step / 16, 2)))
        self.delete("flow", "team")
        if len(self._path) > 1:
            for dot in range(8):
                x, y = self._along((self._frame * 0.006 + dot / 8) % 1)
                self._place(x, y, self._sprite(3, "#d1fae5", fill="#d1fae5",
                                               glow=5), "flow")
            if self.find_withtag("node"):
                self.tag_lower("flow", "node")
            self._draw_team(now)
        self.after(33, self._tick)

    def _draw_team(self, now: float) -> None:
        if self._travel_start is not None:
            part = _clamp((now - self._travel_start) / 1.8)
            eased = part * part * (3 - 2 * part)  # slow start and stop
            for trail in (3, 2, 1):
                x, y = self._along(max(0.0, eased - trail * 0.035))
                self._place(x, y, self._sprite(
                    9 - trail * 2, "#fbbf24", fill="#fbbf24",
                    alpha=round(0.6 - trail * 0.15, 2)), "team")
            x, y = self._along(eased)
            self._place(x, y, self._sprite(10, "#ffffff", fill="#fbbf24",
                                           glow=10), "team")
            if part == 1:
                self._travel_start, self._arrived = None, now
        elif self._arrived is not None:
            age = (now - self._arrived) / 0.9
            if age >= 1:
                self._arrived = None
                return
            x, y = self._points[self._path[-1]]
            for delay in (0, 0.25):
                wave = age - delay
                if wave > 0:
                    radius = 22 + int(wave * 14) * 3
                    self._place(x, y, self._sprite(
                        radius, "#fbbf24", ring=3,
                        alpha=round(1 - wave, 1)), "team")

    def _fit(self, width: int, height: int) -> None:
        """Scale node positions so the city fills the canvas."""
        xs, ys = zip(*self._raw.values())
        span_x, span_y = max(xs) - min(xs) or 1, max(ys) - min(ys) or 1
        scale = min((width - 140) / span_x, (height - 160) / span_y)
        left = (width - span_x * scale) / 2
        top = (height - span_y * scale) / 2
        self._points = {
            name: (left + (x - min(xs)) * scale, top + (y - min(ys)) * scale)
            for name, (x, y) in self._raw.items()}

    def _draw(self) -> None:
        width = max(self.winfo_width(), 320)
        height = max(self.winfo_height(), 240)
        self._fit(width, height)
        self.delete("all")
        for x in range(0, width, 40):
            self.create_line(x, 0, x, height, fill=GRID)
        for y in range(0, height, 40):
            self.create_line(0, y, width, y, fill=GRID)

        route = {frozenset(p) for p in zip(self._path, self._path[1:])}
        roads = self._graph.roads()
        for index, (u, v, distance, blocked) in enumerate(roads):
            self._road(f"road{index}", u, v, blocked,
                       frozenset((u, v)) in route)
        for index, (u, v, distance, blocked) in enumerate(roads):
            self._label(f"road{index}", u, v, distance, blocked)
        for name, (x, y) in self._points.items():
            color = ROUTE if name in self._path else NODE
            self._place(x, y, self._sprite(27, color, ring=1.5), "node")
            self._place(x, y, self._sprite(20, color, fill=PILL, glow=12),
                        "node")
            self.create_text(x, y, text=name, fill=TEXT,
                             font=(FONT, 13, "bold"))

        self.create_text(20, 18, anchor="nw", text="LIVE CITY MAP",
                         fill=TEXT, font=(FONT, 13, "bold"))
        self.create_text(20, 44, anchor="nw", fill=MUTED, font=(FONT, 10),
                         text="Click a road to block or reopen it")
        for i, (color, label) in enumerate(
                ((ROAD, "Open"), (ROUTE, "Route"), (BLOCKED, "Blocked"))):
            x = 20 + i * 100
            self.create_line(x, height - 24, x + 24, height - 24,
                             fill=color, width=5)
            self.create_text(x + 32, height - 24, anchor="w", text=label,
                             fill=MUTED, font=(FONT, 10))
        self._draw_markers()

    def _road(self, tag, u, v, blocked, on_route):
        (x1, y1), (x2, y2) = self._points[u], self._points[v]
        line = (x1, y1, x2, y2)
        if on_route and not blocked:
            self.create_line(*line, fill=GLOW, width=18, capstyle="round",
                             tags=tag)
        self.create_line(*line, fill=ROAD_EDGE, width=12, tags=tag)
        if blocked:
            # Drawn as segments: wide dashed lines are unreliable on Windows.
            for i in range(0, 14, 2):
                a, b = i / 14, (i + 1) / 14
                self.create_line(
                    x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                    x1 + (x2 - x1) * b, y1 + (y2 - y1) * b,
                    fill=BLOCKED, width=5, tags=tag)
        else:
            color = ROUTE if on_route else ROAD
            core = self.create_line(*line, fill=color, width=6, tags=tag)
            if not on_route:
                self.tag_bind(tag, "<Enter>", lambda e: (
                    self.itemconfigure(core, fill=HOVER),
                    self.configure(cursor="hand2")))
                self.tag_bind(tag, "<Leave>", lambda e: (
                    self.itemconfigure(core, fill=ROAD),
                    self.configure(cursor="")))
        self.tag_bind(tag, "<Button-1>",
                      lambda event: self._toggle(u, v, blocked))

    def _label(self, tag, u, v, distance, blocked):
        (x1, y1), (x2, y2) = self._points[u], self._points[v]
        x, y = (x1 + x2) / 2, (y1 + y2) / 2
        self.create_rectangle(x - 30, y - 12, x + 30, y + 12, fill=PILL,
                              outline=BLOCKED if blocked else ROAD, tags=tag)
        self.create_text(
            x, y, text=f"✕ {distance:g} km" if blocked else f"{distance:g} km",
            fill=BLOCKED if blocked else TEXT, font=(FONT, 9, "bold"),
            tags=tag)

    def _toggle(self, u: str, v: str, blocked: bool) -> None:
        if blocked:
            self._graph.unblock_road(u, v)
        else:
            self._graph.block_road(u, v)
        self.configure(cursor="")
        self.refresh([])  # the old route may no longer be valid
        self._on_road_click(u, v)
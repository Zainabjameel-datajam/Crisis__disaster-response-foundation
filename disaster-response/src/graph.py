"""City graph (adjacency list). Owner: Developer 1."""

class Graph:
    """Undirected road network built from getData() nodes and edges."""

    def __init__(self, nodes: list, edges: list):
        self._adj = {node["id"]: {} for node in nodes}
        for edge in edges:
            u, v = edge["from"], edge["to"]
            if u not in self._adj or v not in self._adj:
                raise ValueError(f"Edge uses unknown node: {u}-{v}")
            road = {"distance": edge["distance"], "blocked": edge["blocked"]}
            # Both directions share one record, so blocking affects both.
            self._adj[u][v] = road
            self._adj[v][u] = road

    def block_road(self, u: str, v: str) -> None:
        self._road(u, v)["blocked"] = True

    def unblock_road(self, u: str, v: str) -> None:
        self._road(u, v)["blocked"] = False

    def neighbors(self, node: str) -> list:
        """Return (neighbor, distance) pairs reachable by unblocked roads."""
        if node not in self._adj:
            raise ValueError(f"Unknown node: {node}")
        return [(other, road["distance"])
                for other, road in self._adj[node].items()
                if not road["blocked"]]

    def roads(self) -> list:
        """Return every road once as (u, v, distance, blocked), for the map."""
        seen = set()
        result = []
        for u, linked in self._adj.items():
            for v, road in linked.items():
                if (v, u) not in seen:
                    seen.add((u, v))
                    result.append((u, v, road["distance"], road["blocked"]))
        return result

    def _road(self, u: str, v: str) -> dict:
        if u not in self._adj or v not in self._adj[u]:
            raise ValueError(f"Unknown road: {u}-{v}")
        return self._adj[u][v] 

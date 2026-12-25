"""Shortest safe route. Owner: Developer 1."""
import heapq

def dijkstra(graph, start: str, end: str) -> tuple:
    """Return (distance, path); unreachable => (None, [])."""
    graph.neighbors(start)  # raises ValueError for unknown nodes
    graph.neighbors(end)

    queue = [(0.0, start, [start])]
    visited = set()
    while queue:
        distance, node, path = heapq.heappop(queue)
        if node == end:
            return distance, path
        if node in visited:
            continue
        visited.add(node)
        for other, weight in graph.neighbors(node):
            if other not in visited and weight > 0:
                heapq.heappush(queue,
                               (distance + weight, other, path + [other]))
    return None, []
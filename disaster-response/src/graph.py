"""City graph (adjacency list). Owner: Developer 1."""


class Graph:
    def block_road(self, u: str, v: str) -> None:
        raise NotImplementedError

    def unblock_road(self, u: str, v: str) -> None:
        raise NotImplementedError

    def neighbors(self, node: str) -> list:
        raise NotImplementedError

"""Fake data layer. Owner: Developer 2. No external sources."""


def getData() -> dict:
    """Return a fresh fake city, incident and team dataset."""
    # A new dict is built on every call, so callers never share state.
    data = {
        "nodes": [
            {"id": "A", "x": 100, "y": 200},
            {"id": "B", "x": 300, "y": 100},
            {"id": "C", "x": 500, "y": 200},
            {"id": "D", "x": 300, "y": 300},
            {"id": "E", "x": 60, "y": 340},
            {"id": "F", "x": 180, "y": 40},
            {"id": "G", "x": 420, "y": 40},
            {"id": "H", "x": 620, "y": 300},
            {"id": "I", "x": 460, "y": 420},
            {"id": "J", "x": 200, "y": 420},
            {"id": "K", "x": 680, "y": 160},
        ],
        "edges": [
            {"from": "A", "to": "B", "distance": 3.0, "blocked": False},
            {"from": "B", "to": "C", "distance": 3.0, "blocked": False},
            # Alternate A -> C route, used when A-B is blocked.
            {"from": "A", "to": "D", "distance": 4.0, "blocked": False},
            {"from": "D", "to": "C", "distance": 4.0, "blocked": False},
            {"from": "E", "to": "A", "distance": 2.0, "blocked": False},
            {"from": "A", "to": "F", "distance": 3.0, "blocked": False},
            {"from": "F", "to": "B", "distance": 2.0, "blocked": False},
            {"from": "F", "to": "G", "distance": 4.0, "blocked": False},
            {"from": "B", "to": "G", "distance": 2.0, "blocked": False},
            {"from": "G", "to": "K", "distance": 5.0, "blocked": False},
            {"from": "K", "to": "H", "distance": 2.0, "blocked": False},
            {"from": "D", "to": "H", "distance": 5.0, "blocked": False},
            {"from": "H", "to": "I", "distance": 3.0, "blocked": False},
            {"from": "D", "to": "I", "distance": 3.0, "blocked": False},
            {"from": "D", "to": "J", "distance": 2.0, "blocked": False},
            {"from": "E", "to": "J", "distance": 3.0, "blocked": False},
        ],
        "incidents": [
            {"id": 1, "location": "C", "severity": 5, "type": "medical"},
            {"id": 2, "location": "C", "severity": 4, "type": "medical"},
            {"id": 3, "location": "D", "severity": 3, "type": "fire"},
            {"id": 4, "location": "B", "severity": 2, "type": "hazmat"},
            {"id": 5, "location": "H", "severity": 4, "type": "rescue"},
            {"id": 6, "location": "K", "severity": 3, "type": "fire"},
            # No team has this specialization: it must stay pending.
            {"id": 7, "location": "I", "severity": 2, "type": "flood"},
        ],
        "teams": [
            {"id": "T1", "location": "A", "specialization": "medical",
             "recovery_seconds": 30},
            {"id": "T2", "location": "B", "specialization": "fire",
             "recovery_seconds": 30},
            {"id": "T3", "location": "E", "specialization": "medical",
             "recovery_seconds": 30},
            {"id": "T4", "location": "J", "specialization": "rescue",
             "recovery_seconds": 30},
            {"id": "T5", "location": "G", "specialization": "hazmat",
             "recovery_seconds": 30},
        ],
    }
    _validate(data)
    return data


def _validate(data: dict) -> None:
    """Raise ValueError if the internal data breaks the contract."""
    def check(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)

    nodes = set()
    for node in data["nodes"]:
        check(isinstance(node["id"], str) and node["id"] not in nodes,
              f"bad node id: {node['id']!r}")
        check(type(node["x"]) is int and type(node["y"]) is int,
              f"bad coordinates: {node['id']}")
        nodes.add(node["id"])

    for edge in data["edges"]:
        check(edge["from"] in nodes and edge["to"] in nodes,
              f"edge uses unknown node: {edge}")
        check(type(edge["distance"]) is float and edge["distance"] > 0,
              f"bad distance: {edge}")
        check(type(edge["blocked"]) is bool, f"bad blocked flag: {edge}")

    for incident in data["incidents"]:
        check(type(incident["id"]) is int, f"bad incident id: {incident}")
        check(incident["location"] in nodes, f"unknown location: {incident}")
        check(type(incident["severity"]) is int
              and 1 <= incident["severity"] <= 5, f"bad severity: {incident}")
        check(isinstance(incident["type"], str), f"bad type: {incident}")
        
    for team in data["teams"]:
        check(isinstance(team["id"], str), f"bad team id: {team}")
        check(team["location"] in nodes, f"unknown location: {team}")
        check(isinstance(team["specialization"], str),
              f"bad specialization: {team}")
        check(type(team["recovery_seconds"]) is int
              and team["recovery_seconds"] > 0, f"bad recovery: {team}")
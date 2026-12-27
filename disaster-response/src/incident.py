"""Incident and Team models. Owner: Developer 2."""

from dataclasses import dataclass, field


@dataclass
class Incident:
    id: int
    location: str
    severity: int
    type: str

    def __post_init__(self):
        if type(self.severity) is not int or not 1 <= self.severity <= 5:
            raise ValueError(f"Severity must be 1-5, got {self.severity!r}")


@dataclass
class Team:
    id: str
    location: str
    specialization: str
    recovery_seconds: int
    # Recovery deadline; None means the team is available.
    busy_until: float | None = field(default=None, init=False)

    @property
    def available(self) -> bool:
        return self.busy_until is None


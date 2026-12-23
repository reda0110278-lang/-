from dataclasses import dataclass, field
from typing import Any

@dataclass
class RouteEntry:
    name: str
    params: dict[str, Any] = field(default_factory=dict)

class NavigationController:
    def __init__(self, initial: str = "home") -> None:
        self._stack: list[RouteEntry] = [RouteEntry(name=initial)]

    @property
    def current(self) -> RouteEntry:
        return self._stack[-1]

    @property
    def can_pop(self) -> bool:
        return len(self._stack) > 1

    def push(self, name: str, params: dict[str, Any] | None = None) -> RouteEntry:
        data = dict(params or {})
        if self._stack[-1].name == name and self._stack[-1].params == data:
            return self._stack[-1]
        entry = RouteEntry(name=name, params=data)
        self._stack.append(entry)
        return entry

    def replace(self, name: str, params: dict[str, Any] | None = None) -> RouteEntry:
        entry = RouteEntry(name=name, params=dict(params or {}))
        self._stack[-1] = entry
        return entry

    def pop(self) -> RouteEntry | None:
        if not self.can_pop:
            return None
        self._stack.pop()
        return self._stack[-1]

    def stack_names(self) -> list[str]:
        return [r.name for r in self._stack]

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Dict, Any
import json


@dataclass
class GameState:
    money: int = 100
    day: int = 1
    time_minutes: int = 8 * 60  # 08:00
    inventory: Dict[str, int] = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @staticmethod
    def from_json(data: str) -> "GameState":
        obj: Any = json.loads(data)
        return GameState(**obj)

from dataclasses import dataclass
from datetime import datetime

DONE = "done"
PENDING = "pending"


@dataclass(frozen=True)
class Status:
    status: str
    filename: str
    timestamp: datetime
    explanation: list | None

    @classmethod
    def from_json(cls, data: dict) -> "Status":
        return cls(
            status=data["status"],
            filename=data["filename"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            explanation=data["explanation"],
        )

    def is_done(self) -> bool:
        return self.status == DONE

    def is_pending(self) -> bool:
        return self.status == PENDING

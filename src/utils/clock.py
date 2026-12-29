"""The service's own clock, in one class so that a test can set the time."""

from datetime import UTC, datetime


class Clock:
    def now(self) -> datetime:
        return datetime.now(UTC)

    def server_time(self) -> str:
        """The time as CTR-01 writes `server_time`: RFC 3339 in UTC with `Z`."""
        return self.now().isoformat(timespec="seconds").replace("+00:00", "Z")

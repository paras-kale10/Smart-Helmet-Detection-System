"""
Violation Tracker Module
Tracks violations per vehicle and identifies repeat offenders.
"""
from collections import defaultdict
from database.models import count_violations_by_plate
from config import REPEAT_OFFENDER_THRESHOLD


class ViolationTracker:
    """
    In-memory tracker for repeat offender detection.
    Combines in-memory counts (for speed) with DB queries (for persistence).
    """

    def __init__(self):
        self._session_counts = defaultdict(int)

    def record(self, plate: str):
        """Record a new violation for a plate."""
        self._session_counts[plate] += 1

    def is_repeat_offender(self, plate: str) -> bool:
        """
        Check if this plate is a repeat offender.
        Queries DB count + session count.
        """
        db_count = count_violations_by_plate(plate)
        total = db_count + self._session_counts.get(plate, 0)
        return total >= REPEAT_OFFENDER_THRESHOLD

    def get_count(self, plate: str) -> int:
        """Get total violation count for a plate."""
        db_count = count_violations_by_plate(plate)
        return db_count + self._session_counts.get(plate, 0)

    def get_session_stats(self) -> dict:
        """Return in-session violation counts."""
        return dict(self._session_counts)


# Singleton tracker instance
tracker = ViolationTracker()

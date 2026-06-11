import time
import threading
from datetime import datetime, timedelta
try:
    from zoneinfo import ZoneInfo
except ImportError:
    # Fallback for Python versions < 3.9 (though 3.10+ is required by constraints)
    raise ImportError("zoneinfo module is required (Python 3.9+)")

from typing import Callable, Optional

class AlarmManager:
    """
    Manages the temporal logic and concurrency of the alarm.
    Resilient against OS-level NTP clock skew by using time.monotonic().
    Uses daemon threads and threading.Event for clean, non-blocking termination.
    """

    def __init__(self, target_time_str: str, tz_str: Optional[str] = None) -> None:
        """
        Initializes the AlarmManager.
        
        Args:
            target_time_str: The target time in HH:MM format.
            tz_str: Optional timezone string (e.g., 'UTC', 'America/New_York').
        """
        self.target_time_str = target_time_str
        # Determine the timezone. If none provided, use local system timezone
        # localized to UTC internally to avoid naive datetime comparisons.
        if tz_str:
            self.tz = ZoneInfo(tz_str)
        else:
            # Fallback to local timezone by getting current time's tzinfo
            self.tz = datetime.now().astimezone().tzinfo or ZoneInfo("UTC")

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        
        self.target_datetime = self._calculate_target_datetime()

    def _calculate_target_datetime(self) -> datetime:
        """
        Calculates the exact, timezone-aware datetime for the alarm to ring.
        If the target time has already passed today, schedules for tomorrow.
        """
        now = datetime.now(self.tz)
        target_time = datetime.strptime(self.target_time_str, "%H:%M").time()
        
        target_dt = datetime.combine(now.date(), target_time, tzinfo=self.tz)
        
        # If target time is earlier than now, assume it's for tomorrow
        if target_dt <= now:
            target_dt += timedelta(days=1)
            
        return target_dt

    def start(self, on_complete: Callable[[], None]) -> None:
        """
        Starts the countdown in a background daemon thread.
        
        Args:
            on_complete: A callback function to execute when the alarm finishes.
        """
        # Calculate the absolute delta in seconds from now to the target time
        now = datetime.now(self.tz)
        delta_seconds = (self.target_datetime - now).total_seconds()
        
        print(f"Alarm set for {self.target_datetime.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print("Press Ctrl+C to cancel.")

        self._thread = threading.Thread(
            target=self._wait_loop, 
            args=(delta_seconds, on_complete),
            daemon=True
        )
        self._thread.start()

    def _wait_loop(self, target_delta: float, on_complete: Callable[[], None]) -> None:
        """
        The background wait loop.
        Uses time.monotonic() to ensure resilience against system clock changes.
        """
        start_monotonic = time.monotonic()
        
        while not self._stop_event.is_set():
            elapsed = time.monotonic() - start_monotonic
            remaining = target_delta - elapsed
            
            if remaining <= 0:
                # Alarm finished!
                on_complete()
                break
                
            # Sleep for max 1 second intervals to keep the thread responsive
            # to the stop_event trigger from the main thread.
            sleep_time = min(1.0, remaining)
            self._stop_event.wait(timeout=sleep_time)

    def stop(self) -> None:
        """
        Gracefully terminates the wait loop immediately.
        """
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

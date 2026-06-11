import platform
import sys
import time

class AudioNotifier:
    """
    Platform-agnostic audio notification system.
    Uses the Python Standard Library to generate an audible alert
    without relying on external dependencies like PyAudio or simpleaudio.
    """

    def __init__(self) -> None:
        self.os_type: str = platform.system()

    def _play_windows_sound(self) -> None:
        """Plays the default system beep on Windows."""
        try:
            import winsound
            # MessageBeep(-1) plays the default system sound
            winsound.MessageBeep(-1)
        except ImportError:
            # Fallback if winsound is somehow missing on Windows
            self._play_posix_sound()

    def _play_posix_sound(self) -> None:
        """
        Plays the ASCII Bell character (\a) on POSIX systems (macOS/Linux).
        Requires a TTY terminal to produce sound reliably.
        """
        # Ensure we are attached to a real terminal, otherwise the bell
        # character might just be written to a file stream silently.
        if sys.stdout.isatty():
            sys.stdout.write('\a')
            sys.stdout.flush()
        else:
            # If not a TTY, we log a visual indicator since audio is unavailable
            print("\n[ALARM ALERT] (Audio unavailable: not attached to a TTY)")

    def play(self, repeat: int = 5, interval: float = 1.0) -> None:
        """
        Triggers the audio notification.

        Args:
            repeat: Number of times to beep.
            interval: Seconds between beeps.
        """
        for _ in range(repeat):
            if self.os_type == "Windows":
                self._play_windows_sound()
            else:
                self._play_posix_sound()
            
            # Simple sleep between beeps. Since this is executed at the end
            # of the alarm countdown, a brief blocking sleep is acceptable here.
            time.sleep(interval)

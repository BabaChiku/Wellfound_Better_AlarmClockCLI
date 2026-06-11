import argparse
import sys
from datetime import datetime
from typing import Tuple, Optional

class CLIParser:
    """
    Handles command-line argument parsing and input validation.
    Ensures input is strictly typed and prevents messy stack traces on invalid input.
    """

    def __init__(self) -> None:
        self.parser = argparse.ArgumentParser(
            description="A resilient, zero-dependency Python CLI Alarm Clock.",
            epilog="Example: python main.py --time 14:30 --message 'Standup Meeting'"
        )
        self._setup_arguments()

    def _setup_arguments(self) -> None:
        self.parser.add_argument(
            "--time",
            type=str,
            required=True,
            help="Target alarm time in 24-hour format (HH:MM)"
        )
        self.parser.add_argument(
            "--message",
            type=str,
            default="Alarm completed!",
            help="Optional message to display when the alarm rings"
        )
        self.parser.add_argument(
            "--timezone",
            type=str,
            default=None,
            help="Optional timezone (e.g., 'Asia/Kolkata'). Defaults to system local time."
        )

    def parse_and_validate(self) -> Tuple[str, str, Optional[str]]:
        """
        Parses sys.argv and validates the time format.
        Exits cleanly with a human-readable message if the input is malformed.

        Returns:
            Tuple containing (time_str, message, timezone_str)
        """
        args = self.parser.parse_args()

        # Validate time format (HH:MM)
        try:
            datetime.strptime(args.time, "%H:%M")
        except ValueError:
            print(f"Error: Invalid time format '{args.time}'. Please use 24-hour HH:MM format (e.g., 14:30).", file=sys.stderr)
            sys.exit(1)

        return args.time, args.message, args.timezone

import sys
import time
from alarm.cli_parser import CLIParser
from alarm.alarm_manager import AlarmManager
from alarm.audio_notifier import AudioNotifier

def main() -> None:
    # 1. Parse command line arguments
    parser = CLIParser()
    time_str, message, timezone_str = parser.parse_and_validate()

    # 2. Initialize components
    notifier = AudioNotifier()
    
    try:
        manager = AlarmManager(target_time_str=time_str, tz_str=timezone_str)
    except Exception as e:
        print(f"Error initializing alarm: {e}", file=sys.stderr)
        sys.exit(1)

    # Callback executed when the daemon thread finishes waiting
    def on_alarm_complete() -> None:
        print(f"\n[ALARM] {message}")
        notifier.play()

    # 3. Start the background thread
    manager.start(on_complete=on_alarm_complete)

    # 4. Main thread wait loop with signal handling
    try:
        # Keep the main thread alive so it can catch KeyboardInterrupt
        while manager._thread and manager._thread.is_alive():
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        # Graceful degradation on Ctrl+C
        print("\n[INFO] Alarm cancelled by user. Shutting down gracefully...")
        manager.stop()
        sys.exit(0)

if __name__ == "__main__":
    main()

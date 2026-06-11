# Walkthrough: Better CLI Alarm Clock

The Python CLI Alarm Clock is now fully implemented according to the rigorous requirements of the Senior Engineer Build Exercise Playbook. 

## What Was Built

We have created a highly resilient, zero-dependency CLI application with a strict separation of concerns.

### 1. Robust CLI Parsing ([`alarm/cli_parser.py`](../alarm/cli_parser.py))
- Utilizes the standard `argparse` library to automatically generate help menus and strictly enforce the `HH:MM` time format.
- Gracefully handles invalid input by returning a human-readable error (e.g., "Invalid time format") instead of a raw Python `ValueError` stack trace.

### 2. Temporal Logic & Concurrency ([`alarm/alarm_manager.py`](../alarm/alarm_manager.py))
- **Clock Skew Protection:** Calculates the total seconds until the alarm rings and uses `time.monotonic()` in the wait loop to track time exactly, preventing the alarm from failing if the system's NTP daemon updates the OS clock.
- **Daemon Threads:** Spawns a background thread to handle the countdown, leaving the main thread unblocked.
- **CPU Efficiency:** Uses `threading.Event().wait()` instead of a blocking `time.sleep()`. This allows the background thread to be interrupted and killed instantly.
- **Timezone Awareness:** Uses `zoneinfo` to ensure all temporal math relies on UTC-localized timezone-aware objects.

### 3. OS-Agnostic Audio ([`alarm/audio_notifier.py`](../alarm/audio_notifier.py))
- Detects the operating system using the `platform` module.
- Executes `winsound.MessageBeep(-1)` seamlessly on Windows.
- Defaults to the standard POSIX ASCII Bell (`\a`) on macOS/Linux, including a `.isatty()` check to ensure the terminal can actually play the sound.

### 4. Unit Testing ([`tests/test_cli.py`](../tests/test_cli.py))
- Implemented BDD-style unit tests verifying that the CLI parsing behaves correctly, simulating `sys.argv` inputs and `sys.stderr` outputs.

### 5. Documentation ([`README.md`](../README.md))
- Overwrote the repository `README.md` with the exact blueprint provided by the playbook, clearly explaining the architectural design decisions and trade-offs.

## Validation Results

Automated unit tests were successfully executed:
```
Ran 3 tests in 0.007s
OK
```

## How to Test Manually

To complete the validation phase, please test the script in your local terminal. Make sure you have your system volume up!

> [!TIP]
> Run these exact commands in your PowerShell/Terminal to verify the edge cases.

1. **The Standard Path** (Set the time to 1 minute from now):
   ```bash
   python main.py --time 14:30
   ```
2. **The Interruption Path** (Set the time far in the future, then hit `Ctrl+C`):
   ```bash
   python main.py --time 23:59
   ```
   *Verify that hitting `Ctrl+C` prints "Alarm cancelled by user" and exits cleanly without hanging.*
3. **The Invalid Input Path** (Pass an invalid time):
   ```bash
   python main.py --time 99:99
   ```
   *Verify that it prints a clean error message and exits.*

# Python CLI Alarm Clock Implementation Plan

A production-grade, zero-dependency Python CLI alarm clock built strictly according to the "Better" assessment guidelines.

## Goal Description
Build a CLI Alarm Clock in Python that highlights senior-level engineering practices:
1. Zero third-party dependencies (strictly Python Standard Library).
2. Robust concurrency handling using daemon threads and `threading.Event()` to avoid zombie threads.
3. Resilience against system clock skew using `time.monotonic()`.
4. Timezone awareness using `zoneinfo`.
5. Cross-platform, zero-dependency audio execution.

## Requirements

### Functional Requirements (FRs)
- **Time Input:** The application must accept a target time (e.g., 24-hour format `HH:MM`) via command-line arguments.
- **Message Input:** The user must be able to specify an optional message to be displayed when the alarm rings.
- **Timezone Support:** The user must be able to optionally pass a specific timezone via CLI. If none is provided, it should fall back to the system's local timezone.
- **Alarm Notification:** The system must produce an audible alert and display the specified message when the target time is reached.
- **Graceful Termination:** The user must be able to cleanly cancel a running alarm at any time by pressing `Ctrl+C` (KeyboardInterrupt).
- **Validation & Feedback:** The application must cleanly validate incorrect time formats and present human-readable error messages without raw stack traces.

### Non-Functional Requirements (NFRs)
- **Zero Dependencies:** The application must run out of the box using only the Python Standard Library (Python 3.10+). No `pip install` required.
- **Clock Skew Resilience:** The underlying time comparison must be resilient to OS-level NTP clock jumps (time drift) by leveraging monotonic clocks.
- **Resource Management:** The wait loop must not block the main thread and must utilize CPU-efficient waits (`threading.Event().wait()`) rather than blocking sleeps (`time.sleep()`).
- **Portability:** The audio notification mechanism must detect the host OS and execute native sounds reliably across Windows, macOS, and Linux systems.
- **Maintainability:** The codebase must adhere to SOLID principles (distinct CLI, Manager, and Notifier classes) and enforce strict Python 3.10+ type hints.

## High-Level Design (HLD)

While a traditional HLD (involving load balancers and databases) isn't necessary for a CLI tool, a **Component Architecture Diagram** is highly valuable. It visualizes the concurrency model and separation of concerns, which is exactly what senior interviewers look for.

```mermaid
sequenceDiagram
    participant User
    participant MainThread as Main Thread (main.py)
    participant CLIParser
    participant AlarmManager
    participant DaemonThread as Daemon Thread
    participant AudioNotifier

    User->>MainThread: Run `python main.py --time 14:30`
    MainThread->>CLIParser: Parse arguments
    CLIParser-->>MainThread: Validated Time & Timezone
    MainThread->>AlarmManager: start_alarm(target_time)
    AlarmManager->>DaemonThread: Spawn background thread
    DaemonThread->>DaemonThread: Calculate time delta
    
    loop Wait Loop
        DaemonThread->>DaemonThread: threading.Event().wait(timeout)
        Note over DaemonThread: Uses time.monotonic() to check<br/>drift against target delta
    end

    alt User interrupts
        User-xMainThread: Ctrl+C (KeyboardInterrupt)
        MainThread->>AlarmManager: stop_alarm()
        AlarmManager->>DaemonThread: trigger Event flag
        DaemonThread-->>MainThread: Clean exit
    else Target time reached
        DaemonThread->>AudioNotifier: play_sound()
        AudioNotifier-->>User: *BEEP* + Message
        DaemonThread-->>MainThread: Clean exit
    end
```

## Proposed Changes

We will create a modular, SOLID-compliant structure:

### CLI and Core Architecture

#### [NEW] [main.py](../main.py)
The entry point of the application. It will instantiate the `CLIParser`, `AudioNotifier`, and `AlarmManager`, and handle top-level graceful shutdowns (`KeyboardInterrupt`).

#### [NEW] [alarm/__init__.py](../alarm/__init__.py)
Package marker.

#### [NEW] [alarm/cli_parser.py](../alarm/cli_parser.py)
Will contain the `CLIParser` class.
- Uses `argparse` to parse `--time`, `--message`, and `--timezone`.
- Handles input validation (ensuring valid time format) and returns clean errors.

#### [NEW] [alarm/alarm_manager.py](../alarm/alarm_manager.py)
Will contain the `AlarmManager` class.
- Responsible for the temporal logic.
- Uses `zoneinfo` for timezone handling.
- Executes the wait loop in a daemon thread.
- Uses `time.monotonic()` for skew-resistant time tracking.
- Uses `threading.Event().wait()` for non-blocking sleep that can be interrupted cleanly.

#### [NEW] [alarm/audio_notifier.py](../alarm/audio_notifier.py)
Will contain the `AudioNotifier` class.
- Uses `platform` to detect OS.
- Implements `winsound.MessageBeep(-1)` for Windows.
- Implements `sys.stdout.write('\a')` with `sys.stdout.flush()` and `sys.stdout.isatty()` validation for macOS/Linux.

### Documentation and Testing

#### [MODIFY] [README.md](../README.md)
Update the README with the exact template provided in the "Senior Engineer Build Exercise Playbook" to document design decisions, trade-offs, and running instructions.

#### [NEW] [tests/__init__.py](../tests/__init__.py)
Package marker.

#### [NEW] [tests/test_cli.py](../tests/test_cli.py)
BDD-style unit tests using `unittest` to validate time parsing and validation.

## Verification Plan

### Automated Tests
Run standard library `unittest` suite:
`python -m unittest discover tests`

### Manual Verification
1. **Standard Path**: Run `python main.py --time <TIME_IN_5_SECONDS>` and ensure audio triggers and main thread stays unblocked.
2. **Interruption Path**: Run `python main.py --time <TIME_IN_1_HOUR>`, then press `Ctrl+C` immediately. Verify the app exits with code 0 and no zombie threads remain.
3. **Invalid Input Path**: Run `python main.py --time 25:99` and verify that a helpful, human-readable error is displayed instead of a stack trace.

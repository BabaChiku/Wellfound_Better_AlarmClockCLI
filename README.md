# **Better Assessment: Python CLI Alarm Clock**

A production-grade, zero-dependency Python CLI alarm clock. Architected for resilience, cross-platform compatibility, and graceful concurrency.

## **🚀 How to Run (Zero Dependencies)**

This application strictly utilizes the Python Standard Library. No virtual environments, Pipfile configurations, or pip install commands are required.  
**Prerequisites:** Python 3.10+ (requires the zoneinfo standard library module).

```bash
# **Clone the repository**
git clone https://github.com/BabaChiku/Wellfound_Better_AlarmClockCLI.git  
cd Wellfound_Better_AlarmClockCLI

# **Run the alarm clock (24-hour format)**
python main.py --time 14:30

# **Optional arguments:**
python main.py --time 14:30 --message "Standup Meeting" --timezone "Asia/Kolkata"
```

## 🧠 Design Decisions & Architecture

In alignment with pragmatic engineering principles, this application prioritizes stability, edge-case resilience, and clean resource management over feature bloat. The objective was to build a tool that executes perfectly in any terminal without causing friction for the user.

* **Standard Library Exclusivity**: Decided against frameworks like `click` (CLI routing) or `schedule` (cron logic) to ensure instant local execution. This demonstrates deep knowledge of Python internals (`argparse`, `threading`) and respects the reviewer's time.  
* **Non-Blocking Daemon Threads**: The countdown logic is isolated in a background daemon thread (`threading.Thread`). The main thread remains responsive to POSIX signals, catching `KeyboardInterrupt` to trigger a `threading.Event()` for a zero-latency, graceful shutdown.  
* **Monotonic Time vs. System Time**: A naive `target - time.time()` calculation is vulnerable to OS-level NTP clock jumps. If the system clock syncs backward, the alarm fails. The `AlarmManager` calculates the absolute delta but uses a continuous validation loop utilizing `time.monotonic()` to ensure absolute immunity against system clock skew.  
* **Timezone Safety**: Utilized Python's `zoneinfo` module. All internal temporal logic relies on timezone-aware datetime objects localized to UTC to prevent `TypeError` crashes during cross-timezone comparisons.  
* **Cross-Platform Audio Strategy**:   
  * **Windows**: Dynamically invokes `winsound.MessageBeep(-1)` from the standard library.  
  * **UNIX/macOS**: Defaults to the standard POSIX ASCII Bell (`\a`) via `sys.stdout.write` and buffer flushing.

## 🤖 AI Usage & Orchestration Strategy

AI tools were utilized strictly for boilerplate acceleration, while architectural guardrails were enforced manually. 

* **Prompts Used**: I directed the AI using constraint-based, multi-shot prompting. I enforced SOLID principles, requested standard-library-only implementations, and mandated `threading.Event` over `time.sleep()`. *(See `prompts_used.md` for exact transcripts).*  
* **Judgment & Review**: The AI initially generated a blocking `time.sleep()` algorithm and utilized naive `datetime.now()` objects. I manually refactored the sleep logic to a non-blocking event loop to prevent zombie threads, and I localized all datetime objects to prevent DST/Timezone transition bugs.

## ⚖️ Trade-offs Made for Time

* **Audio Playback on Headless Terminals**: The ASCII Bell (`\a`) is elegant and dependency-free, but relies on the terminal emulator supporting audio. If the process is piped (`>`), it fails. In a full production scenario, I would implement `subprocess` to trigger native OS audio binaries (`afplay` on macOS, `aplay` on Linux) as a secondary fallback.  
* **Date Parsing**: The CLI currently accepts strict ISO-formatted time inputs. Supporting NLP parsing (e.g., "in 10 minutes") was omitted to focus on structural concurrency and reliability, maintaining a strict MVP scope.  
* **Persisted Storage**: The application operates entirely in memory. If the terminal closes, the alarm is lost. Future iterations would utilize a lightweight `sqlite3` database (also standard library) to persist state across reboots.

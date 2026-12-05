# Weekly Study Time Tracker

A menu-driven Python console application for tracking weekly study sessions, storing records in CSV format, computing summary statistics with NumPy and Pandas, and visualizing weekly study patterns with Matplotlib and Seaborn.

## Program Plan

### Record Structure (`study_log.csv`)
Each study session is represented by a `StudySession` object with three validated fields:

| Field | Type | Constraints | Example |
| :--- | :--- | :--- | :--- |
| `day` | `int` | Whole number from `1` (Monday) to `7` (Sunday) | `1` |
| `subject` | `str` | Non-empty subject name | `Python` |
| `minutes` | `int` | Positive whole number (`> 0`) | `45` |

### Menu & Architecture
A `while True` loop in `main()` displays a 5-option console menu and dispatches each selection to a dedicated function:

1. **Add a study session (`add_session`)**: Validates `day`, `subject`, and `minutes` using `try`/`except`, constructs a `StudySession`, and appends it to `study_log.csv`.
2. **View saved sessions (`view_sessions`)**: Reads `study_log.csv` and prints all saved sessions in a formatted table.
3. **Show study time summary (`show_summary`)**: Loads the CSV into Pandas, converts `minutes` to a NumPy array for total, average, and longest session metrics, and groups total minutes by subject and by day order.
4. **Display charts (`display_charts`)**: Generates and saves a subject bar chart (`subject_study_time.png`) and a daily line chart (`daily_study_time.png`).
5. **Exit**: Cleanly terminates the menu loop.

## Repository Files

- `study_tracker.py` — Main runnable Python application
- `study_log.csv` — Sample dataset (12 sessions across 3 subjects and 6 days)
- `subject_study_time.png` — Bar chart of total study minutes by subject
- `daily_study_time.png` — Line chart of total study minutes by recorded day
- `README.md` — Project documentation, run instructions, test results, and observations

## Setup and Run Instructions

### Prerequisites
- Python 3.10 or higher
- Required packages: `numpy`, `pandas`, `matplotlib`, `seaborn`

### Installation
```bash
pip install numpy pandas matplotlib seaborn
```

### Running the Application
Place `study_tracker.py` and `study_log.csv` in the same folder, then run:
```bash
python study_tracker.py
```

Follow the on-screen prompts (`1`–`5`) to add sessions, inspect saved logs, view the NumPy/Pandas summary, generate charts, or exit.

## Sample Output (Summary)

```text
--- Weekly Study Time Summary ---
Total Study Time       : 590 minutes (9.83 hours)
Average per Session    : 49.17 minutes
Longest Single Session : 75 minutes

Total Minutes by Subject:
  Python            :  285 min (48.3%)
  Web Development   :  170 min (28.8%)
  Linear Algebra    :  135 min (22.9%)

Total Minutes by Day (in day order):
  Day 1 (Monday   ):   75 min
  Day 2 (Tuesday  ):  110 min
  Day 3 (Wednesday):   95 min
  Day 4 (Thursday ):   80 min
  Day 5 (Friday   ):  115 min
  Day 6 (Saturday ):  115 min
```

## Charts

### Total Study Time by Subject


### Total Study Time by Recorded Day


## Test Results

| Test Case | Input / Scenario | Expected Behavior | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. Valid Entry** | Option `1` -> Day `7`, Subject `Python`, Minutes `50` | Creates `StudySession`, appends `7,Python,50` to `study_log.csv`, confirms save | Printed `Saved session: Day 7 (Sunday   ) \| Python \| 50 min` and persisted record | PASS |
| **2. Invalid Minutes Entry** | Option `1` -> Minutes `-25` and Minutes `forty` | Catches `ValueError` via `try`/`except`, rejects input without modifying CSV | Printed `Error: Minutes studied must be greater than 0.` and `Error: Minutes studied must be a positive whole number.` | PASS |
| **3. Missing CSV File** | Option `2` (`view_sessions`) and Option `3` (`show_summary`) when `study_log.csv` does not exist | Catches `FileNotFoundError` via `try`/`except` and prints a clear recovery message | Printed `Error: File 'study_log.csv' not found. Add a session first to create it.` without crashing | PASS |

## Observations Based on the Charts

1. **Python Dominates Weekly Study Time**: Python accounts for **285 minutes (48.3%)** of the 590 total minutes studied—more than double the time spent on Linear Algebra (135 minutes, 22.9%) and 67.6% more than Web Development (170 minutes, 28.8%). Balancing future weeks by adding one extra Linear Algebra session would distribute effort more evenly across subjects.
2. **Study Volume Peaks Late in the Week**: Daily study time climbs to its highest levels on **Friday (115 minutes)** and **Saturday (115 minutes)**, whereas **Monday (75 minutes)** and **Thursday (80 minutes)** are the lightest recorded days and Sunday has no logged sessions. Front-loading a slightly longer session on Monday or Thursday would smooth out the weekly workload.

"""Weekly Study Time Tracker — Capstone Project.

A menu-driven Python console application for logging weekly study sessions,
persisting records to CSV, analyzing study time with NumPy and Pandas, and
visualizing trends with Matplotlib and Seaborn.
"""

import csv
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

CSV_FILE = "study_log.csv"
CSV_HEADERS = ["day", "subject", "minutes"]

DAY_NAMES = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday",
}


class StudySession:
    """Represents a single study session record."""

    def __init__(self, day: int, subject: str, minutes: int) -> None:
        self.day = day
        self.subject = subject
        self.minutes = minutes

    def to_row(self) -> list:
        """Returns session fields as a list ready for CSV writing."""
        return [self.day, self.subject, self.minutes]

    def __str__(self) -> str:
        day_label = DAY_NAMES.get(self.day, f"Day {self.day}")
        return f"Day {self.day} ({day_label:<9}) | {self.subject:<18} | {self.minutes:>3} min"


def parse_day(raw_day: str) -> int:
    """Validates and returns a day number between 1 (Monday) and 7 (Sunday)."""
    try:
        day = int(raw_day.strip())
    except ValueError as exc:
        raise ValueError("Day must be a whole number between 1 and 7.") from exc
    if day < 1 or day > 7:
        raise ValueError("Day must be between 1 (Monday) and 7 (Sunday).")
    return day


def parse_subject(raw_subject: str) -> str:
    """Validates and returns a non-empty subject name."""
    subject = raw_subject.strip()
    if not subject:
        raise ValueError("Subject name cannot be empty.")
    return subject


def parse_minutes(raw_minutes: str) -> int:
    """Validates and returns a positive whole number of minutes studied."""
    try:
        minutes = int(raw_minutes.strip())
    except ValueError as exc:
        raise ValueError("Minutes studied must be a positive whole number.") from exc
    if minutes <= 0:
        raise ValueError("Minutes studied must be greater than 0.")
    return minutes


def save_session(session: StudySession, csv_path: str = CSV_FILE) -> None:
    """Appends a StudySession record to the CSV file, creating headers if needed."""
    file_exists = os.path.isfile(csv_path)
    needs_header = (not file_exists) or (os.path.getsize(csv_path) == 0)

    with open(csv_path, mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if needs_header:
            writer.writerow(CSV_HEADERS)
        writer.writerow(session.to_row())


def add_session(csv_path: str = CSV_FILE) -> None:
    """Prompts the user for session details, validates input, and saves to CSV."""
    print("\n--- Add a New Study Session ---")
    try:
        day = parse_day(input("Enter day (1=Mon to 7=Sun): "))
        subject = parse_subject(input("Enter subject name: "))
        minutes = parse_minutes(input("Enter minutes studied (positive whole number): "))
    except ValueError as err:
        print(f"Error: {err}")
        return

    session = StudySession(day, subject, minutes)
    try:
        save_session(session, csv_path)
        print(f"Saved session: {session}")
    except OSError as err:
        print(f"Error: Could not write to '{csv_path}': {err}")


def view_sessions(csv_path: str = CSV_FILE) -> None:
    """Reads and displays all saved study sessions from the CSV file."""
    print("\n--- Saved Study Sessions ---")
    try:
        with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            sessions = []
            for row in reader:
                sessions.append(
                    StudySession(
                        int(row["day"]),
                        row["subject"].strip(),
                        int(row["minutes"]),
                    )
                )
    except FileNotFoundError:
        print(f"Error: File '{csv_path}' not found. Add a session first to create it.")
        return
    except (KeyError, ValueError) as err:
        print(f"Error: Could not parse '{csv_path}': {err}")
        return

    if not sessions:
        print("No study sessions recorded yet.")
        return

    print(f"{'#':<4} {'Day':<17} | {'Subject':<18} | {'Minutes'}")
    print("-" * 52)
    for idx, session in enumerate(sessions, start=1):
        print(f"{idx:<4} {session}")
    print(f"\nTotal records displayed: {len(sessions)}")


def load_dataframe(csv_path: str = CSV_FILE) -> pd.DataFrame | None:
    """Loads study_log.csv into a Pandas DataFrame with error handling."""
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: File '{csv_path}' not found. Please add sessions or check the file path.")
        return None
    except pd.errors.EmptyDataError:
        print(f"Error: File '{csv_path}' is empty.")
        return None
    except Exception as err:  # pylint: disable=broad-except
        print(f"Error: Could not read '{csv_path}': {err}")
        return None

    if df.empty or not set(CSV_HEADERS).issubset(df.columns):
        print(f"Error: '{csv_path}' must contain non-empty columns: {', '.join(CSV_HEADERS)}.")
        return None

    return df


def show_summary(csv_path: str = CSV_FILE) -> None:
    """Computes NumPy statistics and Pandas grouped summaries."""
    print("\n--- Weekly Study Time Summary ---")
    df = load_dataframe(csv_path)
    if df is None:
        return

    minutes_arr = df["minutes"].to_numpy(dtype=float)
    total_minutes = int(np.sum(minutes_arr))
    avg_minutes = float(np.mean(minutes_arr))
    longest_session = int(np.max(minutes_arr))

    print(f"Total Study Time       : {total_minutes} minutes ({total_minutes / 60:.2f} hours)")
    print(f"Average per Session    : {avg_minutes:.2f} minutes")
    print(f"Longest Single Session : {longest_session} minutes")

    subject_totals = df.groupby("subject")["minutes"].sum().sort_values(ascending=False)
    print("\nTotal Minutes by Subject:")
    for subject, mins in subject_totals.items():
        pct = (mins / total_minutes) * 100
        print(f"  {subject:<18}: {int(mins):>4} min ({pct:.1f}%)")

    day_totals = df.groupby("day")["minutes"].sum().sort_index()
    print("\nTotal Minutes by Day (in day order):")
    for day_num, mins in day_totals.items():
        day_name = DAY_NAMES.get(int(day_num), f"Day {day_num}")
        print(f"  Day {int(day_num)} ({day_name:<9}): {int(mins):>4} min")


def display_charts(
    csv_path: str = CSV_FILE,
    output_dir: str = ".",
    show_windows: bool = True,
) -> tuple[str, str] | None:
    """Generates bar and line charts from the CSV and saves them as PNG files."""
    print("\n--- Generating Study Time Charts ---")
    df = load_dataframe(csv_path)
    if df is None:
        return None

    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    # 1. Bar chart: Total minutes by subject (Seaborn + Matplotlib)
    subject_df = (
        df.groupby("subject", as_index=False)["minutes"]
        .sum()
        .sort_values("minutes", ascending=False)
    )
    bar_path = os.path.join(output_dir, "subject_study_time.png")

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=220)
    palette = ["#1E3A5F", "#2A7B88", "#D97706"]
    bars = sns.barplot(
        data=subject_df,
        x="subject",
        y="minutes",
        hue="subject",
        palette=palette[: len(subject_df)],
        legend=False,
        width=0.55,
        ax=ax,
    )
    ax.set_title("Total Weekly Study Time by Subject", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Subject", fontsize=11, labelpad=8)
    ax.set_ylabel("Total Minutes Studied", fontsize=11, labelpad=8)
    ax.set_ylim(0, subject_df["minutes"].max() * 1.18)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for patch in bars.patches:
        height = patch.get_height()
        ax.annotate(
            f"{int(height)} min",
            xy=(patch.get_x() + patch.get_width() / 2, height),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#1F2937",
        )

    fig.tight_layout()
    fig.savefig(bar_path, dpi=220, bbox_inches="tight")

    # 2. Line chart: Total minutes by recorded day in day order (Matplotlib)
    day_totals = df.groupby("day")["minutes"].sum().sort_index()
    day_labels = [f"Day {int(d)}\n({DAY_NAMES.get(int(d), '')[:3]})" for d in day_totals.index]
    line_path = os.path.join(output_dir, "daily_study_time.png")

    fig2, ax2 = plt.subplots(figsize=(7.2, 4.4), dpi=220)
    ax2.plot(
        day_labels,
        day_totals.values,
        marker="o",
        markersize=8,
        linewidth=2.6,
        color="#1E3A5F",
        markerfacecolor="#D97706",
        markeredgecolor="#1E3A5F",
        markeredgewidth=1.5,
    )
    ax2.fill_between(range(len(day_labels)), day_totals.values, alpha=0.10, color="#2A7B88")
    ax2.set_title("Total Study Time by Recorded Day", fontsize=13, fontweight="bold", pad=12)
    ax2.set_xlabel("Recorded Day (Monday = 1 to Sunday = 7)", fontsize=11, labelpad=8)
    ax2.set_ylabel("Total Minutes Studied", fontsize=11, labelpad=8)
    ax2.set_ylim(0, day_totals.max() * 1.22)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    for idx, val in enumerate(day_totals.values):
        ax2.annotate(
            f"{int(val)} min",
            xy=(idx, val),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#1F2937",
        )

    fig2.tight_layout()
    fig2.savefig(line_path, dpi=220, bbox_inches="tight")

    print(f"Saved bar chart : {bar_path}")
    print(f"Saved line chart: {line_path}")

    if show_windows and matplotlib.get_backend().lower() != "agg":
        plt.show()
    else:
        plt.close(fig)
        plt.close(fig2)

    return bar_path, line_path


def print_menu() -> None:
    """Displays the main console menu."""
    print("\n========================================")
    print("       WEEKLY STUDY TIME TRACKER        ")
    print("========================================")
    print("1. Add a study session")
    print("2. View saved sessions")
    print("3. Show study time summary")
    print("4. Display charts")
    print("5. Exit")
    print("========================================")


def main() -> None:
    """Runs the main menu loop."""
    while True:
        print_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            add_session()
        elif choice == "2":
            view_sessions()
        elif choice == "3":
            show_summary()
        elif choice == "4":
            display_charts()
        elif choice == "5":
            print("Goodbye! Keep up the great study habits.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
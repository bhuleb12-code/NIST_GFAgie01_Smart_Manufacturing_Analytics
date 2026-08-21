from pathlib import Path
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FAULT RECURRENCE & TEMPORAL PATTERN ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT RECURRENCE & TEMPORAL PATTERN ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

INPUT_FILE = (
    BASE_DIR
    / "03_Analysis_Data"
    / "GFAgie01_diagnostic_events.csv"
)

OUTPUT_DIR = BASE_DIR / "03_Analysis_Data"

RECURRENCE_FILE = (
    OUTPUT_DIR
    / "GFAgie01_fault_recurrence_analysis.csv"
)

CODE_RECURRENCE_FILE = (
    OUTPUT_DIR
    / "GFAgie01_fault_code_recurrence.csv"
)

EPISODE_FILE = (
    OUTPUT_DIR
    / "GFAgie01_fault_episode_analysis.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD EVENTS
# ----------------------------------------------------------------------

print()
print("LOADING DIAGNOSTIC EVENTS")
print("-" * 70)

events = pd.read_csv(INPUT_FILE)

print(f"Event records : {len(events):,}")


# ----------------------------------------------------------------------
# 3. IDENTIFY TIMESTAMP COLUMN
# ----------------------------------------------------------------------

timestamp_candidates = [
    "event_timestamp",
    "timestamp",
    "event_time",
    "datetime"
]

timestamp_column = None

for column in timestamp_candidates:
    if column in events.columns:
        timestamp_column = column
        break

if timestamp_column is None:
    raise ValueError(
        "No timestamp column found in diagnostic event dataset."
    )

print(f"Timestamp column : {timestamp_column}")


# ----------------------------------------------------------------------
# 4. PREPARE FAULT DATASET
# ----------------------------------------------------------------------

events[timestamp_column] = pd.to_datetime(
    events[timestamp_column],
    errors="coerce",
    utc=True
)

events["severity"] = (
    events["severity"]
    .astype(str)
    .str.upper()
    .str.strip()
)

faults = (
    events[
        events["severity"] == "FAULT"
    ]
    .copy()
    .sort_values(timestamp_column)
    .reset_index(drop=True)
)

print(f"Fault events : {len(faults):,}")


# ----------------------------------------------------------------------
# 5. CALCULATE TIME BETWEEN FAULTS
# ----------------------------------------------------------------------

print()
print("CALCULATING FAULT INTERVALS")
print("-" * 70)

faults["previous_fault_timestamp"] = (
    faults[timestamp_column].shift(1)
)

faults["time_since_previous_fault_minutes"] = (
    faults[timestamp_column]
    - faults["previous_fault_timestamp"]
).dt.total_seconds() / 60


faults["time_since_previous_fault_hours"] = (
    faults["time_since_previous_fault_minutes"] / 60
)


# ----------------------------------------------------------------------
# 6. CLASSIFY RECURRENCE WINDOWS
# ----------------------------------------------------------------------

def classify_interval(minutes):

    if pd.isna(minutes):
        return "FIRST_FAULT"

    if minutes <= 5:
        return "WITHIN_5_MINUTES"

    if minutes <= 15:
        return "WITHIN_15_MINUTES"

    if minutes <= 30:
        return "WITHIN_30_MINUTES"

    if minutes <= 60:
        return "WITHIN_1_HOUR"

    if minutes <= 240:
        return "WITHIN_4_HOURS"

    if minutes <= 1440:
        return "WITHIN_24_HOURS"

    return "MORE_THAN_24_HOURS"


faults["recurrence_window"] = (
    faults["time_since_previous_fault_minutes"]
    .apply(classify_interval)
)


# ----------------------------------------------------------------------
# 7. RECURRENCE PROFILE
# ----------------------------------------------------------------------

recurrence_profile = (
    faults["recurrence_window"]
    .value_counts()
    .rename_axis("recurrence_window")
    .reset_index(name="fault_count")
)

recurrence_profile["fault_share_percent"] = (
    recurrence_profile["fault_count"]
    / len(faults)
    * 100
)

window_order = [
    "FIRST_FAULT",
    "WITHIN_5_MINUTES",
    "WITHIN_15_MINUTES",
    "WITHIN_30_MINUTES",
    "WITHIN_1_HOUR",
    "WITHIN_4_HOURS",
    "WITHIN_24_HOURS",
    "MORE_THAN_24_HOURS"
]

recurrence_profile["sort_order"] = (
    recurrence_profile["recurrence_window"]
    .map({v: i for i, v in enumerate(window_order)})
)

recurrence_profile = (
    recurrence_profile
    .sort_values("sort_order")
    .drop(columns="sort_order")
)


print()
print("FAULT RECURRENCE PROFILE")
print("-" * 70)

print(
    recurrence_profile.to_string(index=False)
)


# ----------------------------------------------------------------------
# 8. REPEATED FAULT CODE ANALYSIS
# ----------------------------------------------------------------------

print()
print("FAULT CODE RECURRENCE")
print("-" * 70)

faults["diagnostic_code"] = (
    faults["diagnostic_code"]
    .astype(str)
    .str.strip()
)

code_intervals = []

for code, group in faults.groupby("diagnostic_code"):

    group = group.sort_values(timestamp_column)

    intervals = (
        group[timestamp_column]
        .diff()
        .dt.total_seconds()
        / 60
    )

    repeated_events = len(group) - 1

    if repeated_events > 0:

        valid_intervals = intervals.dropna()

        code_intervals.append(
            {
                "diagnostic_code": code,
                "fault_count": len(group),
                "repeat_count": repeated_events,
                "mean_minutes_between_same_fault": (
                    valid_intervals.mean()
                    if len(valid_intervals) > 0
                    else np.nan
                ),
                "median_minutes_between_same_fault": (
                    valid_intervals.median()
                    if len(valid_intervals) > 0
                    else np.nan
                ),
                "minimum_minutes_between_same_fault": (
                    valid_intervals.min()
                    if len(valid_intervals) > 0
                    else np.nan
                )
            }
        )


code_recurrence = pd.DataFrame(code_intervals)

if not code_recurrence.empty:

    code_recurrence = (
        code_recurrence
        .sort_values(
            "fault_count",
            ascending=False
        )
        .reset_index(drop=True)
    )

    print(
        code_recurrence.head(30).to_string(index=False)
    )

else:

    print("No repeated diagnostic codes identified.")


# ----------------------------------------------------------------------
# 9. FAULT EPISODES
# ----------------------------------------------------------------------

print()
print("IDENTIFYING FAULT EPISODES")
print("-" * 70)

# A new episode begins when more than 30 minutes
# have elapsed since the previous fault.

faults["new_episode"] = (
    faults["time_since_previous_fault_minutes"]
    .isna()
    |
    (
        faults["time_since_previous_fault_minutes"] > 30
    )
)

faults["episode_id"] = (
    faults["new_episode"]
    .cumsum()
)


episodes = (
    faults
    .groupby("episode_id")
    .agg(
        episode_start=(timestamp_column, "min"),
        episode_end=(timestamp_column, "max"),
        fault_count=(timestamp_column, "count"),
        unique_fault_codes=("diagnostic_code", "nunique")
    )
    .reset_index()
)


episodes["episode_duration_minutes"] = (
    episodes["episode_end"]
    - episodes["episode_start"]
).dt.total_seconds() / 60


episodes["episode_type"] = np.where(
    episodes["fault_count"] == 1,
    "ISOLATED_FAULT",
    "RECURRING_FAULT_EPISODE"
)


print(f"Fault episodes : {len(episodes):,}")

print()
print("FAULT EPISODE PROFILE")
print("-" * 70)

episode_profile = (
    episodes["episode_type"]
    .value_counts()
    .rename_axis("episode_type")
    .reset_index(name="episode_count")
)

episode_profile["episode_share_percent"] = (
    episode_profile["episode_count"]
    / len(episodes)
    * 100
)

print(
    episode_profile.to_string(index=False)
)


# ----------------------------------------------------------------------
# 10. LARGEST FAULT EPISODES
# ----------------------------------------------------------------------

print()
print("LARGEST FAULT EPISODES")
print("-" * 70)

largest_episodes = (
    episodes
    .sort_values(
        ["fault_count", "episode_duration_minutes"],
        ascending=False
    )
    .head(20)
)

print(
    largest_episodes.to_string(index=False)
)


# ----------------------------------------------------------------------
# 11. KEY FINDINGS
# ----------------------------------------------------------------------

total_faults = len(faults)

repeated_faults = (
    faults["time_since_previous_fault_minutes"]
    .le(30)
    .sum()
)

repeated_fault_share = (
    repeated_faults
    / total_faults
    * 100
)

isolated_episodes = (
    episodes["fault_count"] == 1
).sum()

recurring_episodes = (
    episodes["fault_count"] > 1
).sum()

if not code_recurrence.empty:

    most_recurrent_code = (
        code_recurrence.iloc[0]["diagnostic_code"]
    )

    most_recurrent_code_count = (
        code_recurrence.iloc[0]["fault_count"]
    )

else:

    most_recurrent_code = "NONE"
    most_recurrent_code_count = 0


print()
print("KEY FINDINGS")
print("-" * 70)

print(f"1. Total fault events : {total_faults:,}")
print(
    f"2. Faults occurring within 30 minutes "
    f"of previous fault : {repeated_faults:,}"
)
print(
    f"3. Share of faults within 30 minutes "
    f"of previous fault : {repeated_fault_share:.2f}%"
)
print(
    f"4. Total fault episodes : {len(episodes):,}"
)
print(
    f"5. Isolated fault episodes : {isolated_episodes:,}"
)
print(
    f"6. Recurring fault episodes : {recurring_episodes:,}"
)
print(
    f"7. Most recurrent fault code : "
    f"{most_recurrent_code}"
)
print(
    f"8. Occurrences of that code : "
    f"{most_recurrent_code_count:,}"
)


# ----------------------------------------------------------------------
# 12. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)

# Detailed recurrence dataset
faults.to_csv(
    RECURRENCE_FILE,
    index=False
)

# Fault-code recurrence
code_recurrence.to_csv(
    CODE_RECURRENCE_FILE,
    index=False
)

# Episode analysis
episodes.to_csv(
    EPISODE_FILE,
    index=False
)


print(f"Fault recurrence : {RECURRENCE_FILE}")
print(f"Code recurrence  : {CODE_RECURRENCE_FILE}")
print(f"Fault episodes   : {EPISODE_FILE}")


print()
print("=" * 70)
print("FAULT RECURRENCE ANALYSIS COMPLETE")
print("=" * 70)
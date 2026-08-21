from pathlib import Path
import pandas as pd


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FAULT SEQUENCE & EPISODE PATTERN ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT SEQUENCE & EPISODE PATTERN ANALYSIS")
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
    / "GFAgie01_fault_recurrence_analysis.csv"
)

OUTPUT_DIR = BASE_DIR / "03_Analysis_Data"

SEQUENCE_FILE = (
    OUTPUT_DIR
    / "GFAgie01_fault_sequence_analysis.csv"
)

FIRST_FAULT_FILE = (
    OUTPUT_DIR
    / "GFAgie01_episode_first_fault_analysis.csv"
)

TRANSITION_FILE = (
    OUTPUT_DIR
    / "GFAgie01_fault_transition_analysis.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print()
print("LOADING FAULT RECURRENCE DATA")
print("-" * 70)

faults = pd.read_csv(INPUT_FILE)

print(f"Fault records : {len(faults):,}")


# ----------------------------------------------------------------------
# 3. IDENTIFY TIMESTAMP
# ----------------------------------------------------------------------

timestamp_candidates = [
    "event_timestamp",
    "timestamp",
    "event_time",
    "datetime"
]

timestamp_column = None

for column in timestamp_candidates:

    if column in faults.columns:
        timestamp_column = column
        break

if timestamp_column is None:

    raise ValueError(
        "No timestamp column found."
    )


faults[timestamp_column] = pd.to_datetime(
    faults[timestamp_column],
    errors="coerce",
    utc=True
)


# ----------------------------------------------------------------------
# 4. SORT EVENTS
# ----------------------------------------------------------------------

faults = (
    faults
    .sort_values(timestamp_column)
    .reset_index(drop=True)
)


# ----------------------------------------------------------------------
# 5. VERIFY EPISODE STRUCTURE
# ----------------------------------------------------------------------

if "episode_id" not in faults.columns:

    raise ValueError(
        "episode_id column not found."
    )

if "diagnostic_code" not in faults.columns:

    raise ValueError(
        "diagnostic_code column not found."
    )


faults["diagnostic_code"] = (
    faults["diagnostic_code"]
    .astype(str)
    .str.strip()
)


# ----------------------------------------------------------------------
# 6. ADD SEQUENCE POSITION
# ----------------------------------------------------------------------

faults["sequence_position"] = (
    faults
    .groupby("episode_id")
    .cumcount()
    + 1
)


faults["episode_fault_count"] = (
    faults
    .groupby("episode_id")["episode_id"]
    .transform("count")
)


# ----------------------------------------------------------------------
# 7. IDENTIFY FIRST FAULT OF EACH EPISODE
# ----------------------------------------------------------------------

print()
print("IDENTIFYING FIRST FAULTS")
print("-" * 70)

first_faults = (
    faults[
        faults["sequence_position"] == 1
    ]
    .copy()
)


first_fault_profile = (
    first_faults
    .groupby("diagnostic_code")
    .size()
    .reset_index(name="episode_start_count")
    .sort_values(
        "episode_start_count",
        ascending=False
    )
)


first_fault_profile["episode_start_share_percent"] = (
    first_fault_profile["episode_start_count"]
    / len(first_faults)
    * 100
)


print(
    first_fault_profile.head(30).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 8. BUILD FAULT-TO-FAULT TRANSITIONS
# ----------------------------------------------------------------------

print()
print("BUILDING FAULT TRANSITIONS")
print("-" * 70)


faults["previous_fault_code"] = (
    faults
    .groupby("episode_id")["diagnostic_code"]
    .shift(1)
)


transitions = (
    faults[
        faults["previous_fault_code"].notna()
    ]
    .groupby(
        [
            "previous_fault_code",
            "diagnostic_code"
        ]
    )
    .size()
    .reset_index(
        name="transition_count"
    )
)


# ----------------------------------------------------------------------
# 9. TRANSITION PROBABILITIES
# ----------------------------------------------------------------------

transition_totals = (
    transitions
    .groupby("previous_fault_code")[
        "transition_count"
    ]
    .sum()
    .reset_index(
        name="previous_fault_total"
    )
)


transitions = transitions.merge(
    transition_totals,
    on="previous_fault_code",
    how="left"
)


transitions["transition_probability_percent"] = (
    transitions["transition_count"]
    / transitions["previous_fault_total"]
    * 100
)


transitions = (
    transitions
    .sort_values(
        "transition_count",
        ascending=False
    )
    .reset_index(drop=True)
)


print()
print("TOP FAULT TRANSITIONS")
print("-" * 70)

print(
    transitions.head(40).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 10. SEQUENCE SUMMARY
# ----------------------------------------------------------------------

print()
print("FAULT EPISODE SEQUENCE SUMMARY")
print("-" * 70)


sequence_summary = (
    faults
    .groupby("episode_id")
    .agg(
        episode_start=(
            timestamp_column,
            "min"
        ),

        episode_end=(
            timestamp_column,
            "max"
        ),

        fault_count=(
            "diagnostic_code",
            "count"
        ),

        unique_fault_codes=(
            "diagnostic_code",
            "nunique"
        ),

        first_fault=(
            "diagnostic_code",
            "first"
        ),

        last_fault=(
            "diagnostic_code",
            "last"
        )
    )
    .reset_index()
)


sequence_summary["episode_duration_minutes"] = (
    sequence_summary["episode_end"]
    - sequence_summary["episode_start"]
).dt.total_seconds() / 60


sequence_summary["episode_type"] = (
    sequence_summary["fault_count"]
    .apply(
        lambda x:
        "ISOLATED"
        if x == 1
        else "RECURRING"
    )
)


# ----------------------------------------------------------------------
# 11. MIXED-CODE EPISODES
# ----------------------------------------------------------------------

sequence_summary["multi_code_episode"] = (
    sequence_summary["unique_fault_codes"] > 1
)


mixed_code_count = (
    sequence_summary["multi_code_episode"]
    .sum()
)


# ----------------------------------------------------------------------
# 12. KEY FINDINGS
# ----------------------------------------------------------------------

print()
print("KEY FINDINGS")
print("-" * 70)


total_episodes = len(sequence_summary)

recurring_episodes = (
    sequence_summary["fault_count"] > 1
).sum()


multi_code_episodes = (
    sequence_summary["multi_code_episode"]
    .sum()
)


most_common_first_fault = (
    first_fault_profile.iloc[0]
    if not first_fault_profile.empty
    else None
)


if most_common_first_fault is not None:

    first_code = (
        most_common_first_fault["diagnostic_code"]
    )

    first_count = (
        most_common_first_fault["episode_start_count"]
    )

    first_share = (
        most_common_first_fault[
            "episode_start_share_percent"
        ]
    )

else:

    first_code = "NONE"
    first_count = 0
    first_share = 0


print(
    f"1. Total fault episodes : "
    f"{total_episodes:,}"
)

print(
    f"2. Recurring fault episodes : "
    f"{recurring_episodes:,}"
)

print(
    f"3. Multi-code fault episodes : "
    f"{multi_code_episodes:,}"
)

print(
    f"4. Most common first fault code : "
    f"{first_code}"
)

print(
    f"5. Episodes beginning with that code : "
    f"{first_count:,}"
)

print(
    f"6. Share of episode starts : "
    f"{first_share:.2f}%"
)


# ----------------------------------------------------------------------
# 13. SAVE OUTPUTS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)


faults.to_csv(
    SEQUENCE_FILE,
    index=False
)


first_fault_profile.to_csv(
    FIRST_FAULT_FILE,
    index=False
)


transitions.to_csv(
    TRANSITION_FILE,
    index=False
)


print(
    f"Sequence data   : {SEQUENCE_FILE}"
)

print(
    f"First faults    : {FIRST_FAULT_FILE}"
)

print(
    f"Transitions     : {TRANSITION_FILE}"
)


print()
print("=" * 70)
print("FAULT SEQUENCE ANALYSIS COMPLETE")
print("=" * 70)
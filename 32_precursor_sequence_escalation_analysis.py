import os
import sys
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR SEQUENCE & ESCALATION ANALYSIS
# STEP 32
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRECURSOR SEQUENCE & ESCALATION ANALYSIS")
print("STEP 32")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------------------------------------

BASE_DIR = (
    r"C:\Users\Hp\Desktop\NM"
    r"\NIST_Smart_Manufacturing_Test_Bed"
)

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

INPUT_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)


# ----------------------------------------------------------------------
# OUTPUT FILES
# ----------------------------------------------------------------------

OUTPUT_SEQUENCE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_analysis.csv"
)

OUTPUT_TRANSITIONS = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_transitions.csv"
)

OUTPUT_FIRST = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_first_precursor_signal_analysis.csv"
)

OUTPUT_LAST = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_last_precursor_signal_analysis.csv"
)

OUTPUT_ESCALATION = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_escalation_paths.csv"
)

OUTPUT_INTEGRITY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_integrity.csv"
)

OUTPUT_SUMMARY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_summary.txt"
)


# ----------------------------------------------------------------------
# 2. VERIFY INPUT
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 30 INPUT")
print("-" * 70)

if not os.path.exists(INPUT_FILE):
    print("ERROR")
    print("-" * 70)
    print("Could not locate:")
    print(INPUT_FILE)
    print()
    print("Please verify that Step 30 has been completed.")
    sys.exit(1)

print("Found: GFAgie01_availability_loss_precursors.csv")


# ----------------------------------------------------------------------
# 3. LOAD DATA
# ----------------------------------------------------------------------

print()
print("LOADING STEP 30 PRECURSOR DATA")
print("-" * 70)

df = pd.read_csv(INPUT_FILE)

print(f"Precursor records loaded : {len(df):,}")

print("Columns:")
for column in df.columns:
    print(column)


# ----------------------------------------------------------------------
# 4. IDENTIFY REQUIRED COLUMNS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING ANALYTICAL COLUMNS")
print("-" * 70)

required_columns = [
    "availability_episode_id",
    "loss_event_id",
    "loss_timestamp",
    "raw_event_id",
    "event_timestamp",
    "signal",
    "value",
    "signal_type",
    "seconds_before_loss",
    "precursor_window_seconds"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    print("ERROR")
    print("-" * 70)
    print("Missing required columns:")
    for column in missing_columns:
        print(f" - {column}")
    sys.exit(1)

print("LOSS identifier      : loss_event_id")
print("Signal column        : signal")
print("Event timestamp      : event_timestamp")
print("Temporal column      : seconds_before_loss")
print("Raw event identifier : raw_event_id")
print("Window column        : precursor_window_seconds")


# ----------------------------------------------------------------------
# 5. NORMALISE TIMESTAMPS
# ----------------------------------------------------------------------

print()
print("NORMALISING PRECURSOR TIMESTAMPS")
print("-" * 70)

df["loss_timestamp"] = pd.to_datetime(
    df["loss_timestamp"],
    errors="coerce",
    utc=True
)

df["event_timestamp"] = pd.to_datetime(
    df["event_timestamp"],
    errors="coerce",
    utc=True
)

invalid_loss_timestamps = df["loss_timestamp"].isna().sum()
invalid_event_timestamps = df["event_timestamp"].isna().sum()

print(
    f"Invalid LOSS timestamps  : "
    f"{invalid_loss_timestamps:,}"
)

print(
    f"Invalid event timestamps : "
    f"{invalid_event_timestamps:,}"
)


# ----------------------------------------------------------------------
# 6. NORMALISE NUMERIC FIELDS
# ----------------------------------------------------------------------

print()
print("NORMALISING NUMERIC FIELDS")
print("-" * 70)

numeric_columns = [
    "availability_episode_id",
    "loss_event_id",
    "raw_event_id",
    "seconds_before_loss",
    "precursor_window_seconds"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

print("Numeric fields normalised.")


# ----------------------------------------------------------------------
# 7. REMOVE INVALID RECORDS FOR SEQUENCE ANALYSIS
# ----------------------------------------------------------------------

print()
print("PREPARING VALID PRECURSOR RECORDS")
print("-" * 70)

initial_count = len(df)

valid_mask = (
    df["loss_event_id"].notna()
    & df["signal"].notna()
    & df["event_timestamp"].notna()
    & df["loss_timestamp"].notna()
    & df["seconds_before_loss"].notna()
)

sequence_df = df.loc[valid_mask].copy()

removed_count = initial_count - len(sequence_df)

print(
    f"Input precursor records      : "
    f"{initial_count:,}"
)

print(
    f"Valid sequence records        : "
    f"{len(sequence_df):,}"
)

print(
    f"Records excluded              : "
    f"{removed_count:,}"
)


# ----------------------------------------------------------------------
# 8. EXCLUDE AVAILABILITY TARGET
# ----------------------------------------------------------------------

print()
print("EXCLUDING TARGET AVAILABILITY SIGNAL")
print("-" * 70)

before_exclusion = len(sequence_df)

sequence_df = sequence_df[
    sequence_df["signal"].astype(str).str.lower() != "avail"
].copy()

excluded_availability = (
    before_exclusion - len(sequence_df)
)

print(
    f"Availability records excluded : "
    f"{excluded_availability:,}"
)


# ----------------------------------------------------------------------
# 9. BASIC POPULATION PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR POPULATION PROFILE")
print("-" * 70)

unique_losses = (
    sequence_df["loss_event_id"]
    .nunique()
)

unique_signals = (
    sequence_df["signal"]
    .nunique()
)

unique_windows = (
    sequence_df["precursor_window_seconds"]
    .nunique()
)

print(
    f"Unique LOSS events represented : "
    f"{unique_losses:,}"
)

print(
    f"Unique precursor signals       : "
    f"{unique_signals:,}"
)

print(
    f"Unique precursor windows       : "
    f"{unique_windows:,}"
)


# ----------------------------------------------------------------------
# 10. SORT PRECURSORS CHRONOLOGICALLY
# ----------------------------------------------------------------------

print()
print("SORTING PRECURSOR EVENTS CHRONOLOGICALLY")
print("-" * 70)

sequence_df = sequence_df.sort_values(
    [
        "loss_event_id",
        "event_timestamp",
        "raw_event_id"
    ]
).reset_index(drop=True)

print("Chronological ordering complete.")


# ----------------------------------------------------------------------
# 11. CREATE SEQUENCE POSITION
# ----------------------------------------------------------------------

print()
print("CREATING WITHIN-LOSS SEQUENCE POSITIONS")
print("-" * 70)

sequence_df["sequence_position"] = (
    sequence_df
    .groupby("loss_event_id")
    .cumcount()
    + 1
)

sequence_df["sequence_length"] = (
    sequence_df
    .groupby("loss_event_id")["loss_event_id"]
    .transform("count")
)

sequence_df["sequence_progress_percent"] = (
    sequence_df["sequence_position"]
    / sequence_df["sequence_length"]
    * 100
)

print("Sequence positions generated.")


# ----------------------------------------------------------------------
# 12. IDENTIFY FIRST AND LAST PRECURSORS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING FIRST AND LAST PRECURSOR SIGNALS")
print("-" * 70)

sequence_df["is_first_precursor"] = (
    sequence_df["sequence_position"] == 1
)

sequence_df["is_last_precursor"] = (
    sequence_df["sequence_position"]
    == sequence_df["sequence_length"]
)

first_precursors = sequence_df[
    sequence_df["is_first_precursor"]
].copy()

last_precursors = sequence_df[
    sequence_df["is_last_precursor"]
].copy()

print(
    f"First precursor records : "
    f"{len(first_precursors):,}"
)

print(
    f"Last precursor records  : "
    f"{len(last_precursors):,}"
)


# ----------------------------------------------------------------------
# 13. FIRST PRECURSOR SIGNAL ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING FIRST PRECURSOR SIGNALS")
print("-" * 70)

first_summary = (
    first_precursors
    .groupby("signal")
    .agg(
        first_precursor_event_count=(
            "loss_event_id",
            "nunique"
        ),
        mean_seconds_before_loss=(
            "seconds_before_loss",
            "mean"
        ),
        median_seconds_before_loss=(
            "seconds_before_loss",
            "median"
        )
    )
    .reset_index()
)

first_summary["first_precursor_share_percent"] = (
    first_summary["first_precursor_event_count"]
    / unique_losses
    * 100
)

first_summary = first_summary.sort_values(
    "first_precursor_event_count",
    ascending=False
)

first_summary["first_precursor_rank"] = (
    np.arange(len(first_summary))
    + 1
)

first_summary = first_summary[
    [
        "signal",
        "first_precursor_rank",
        "first_precursor_event_count",
        "first_precursor_share_percent",
        "mean_seconds_before_loss",
        "median_seconds_before_loss"
    ]
]

print(
    first_summary.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. LAST PRECURSOR SIGNAL ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING LAST PRECURSOR SIGNALS")
print("-" * 70)

last_summary = (
    last_precursors
    .groupby("signal")
    .agg(
        last_precursor_event_count=(
            "loss_event_id",
            "nunique"
        ),
        mean_seconds_before_loss=(
            "seconds_before_loss",
            "mean"
        ),
        median_seconds_before_loss=(
            "seconds_before_loss",
            "median"
        )
    )
    .reset_index()
)

last_summary["last_precursor_share_percent"] = (
    last_summary["last_precursor_event_count"]
    / unique_losses
    * 100
)

last_summary = last_summary.sort_values(
    "last_precursor_event_count",
    ascending=False
)

last_summary["last_precursor_rank"] = (
    np.arange(len(last_summary))
    + 1
)

last_summary = last_summary[
    [
        "signal",
        "last_precursor_rank",
        "last_precursor_event_count",
        "last_precursor_share_percent",
        "mean_seconds_before_loss",
        "median_seconds_before_loss"
    ]
]

print(
    last_summary.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 15. BUILD ADJACENT PRECURSOR TRANSITIONS
# ----------------------------------------------------------------------

print()
print("BUILDING ADJACENT PRECURSOR SIGNAL TRANSITIONS")
print("-" * 70)

sequence_df["previous_signal"] = (
    sequence_df
    .groupby("loss_event_id")["signal"]
    .shift(1)
)

sequence_df["previous_event_timestamp"] = (
    sequence_df
    .groupby("loss_event_id")["event_timestamp"]
    .shift(1)
)

sequence_df["previous_seconds_before_loss"] = (
    sequence_df
    .groupby("loss_event_id")["seconds_before_loss"]
    .shift(1)
)

transition_df = sequence_df[
    sequence_df["previous_signal"].notna()
].copy()

print(
    f"Adjacent precursor transitions : "
    f"{len(transition_df):,}"
)


# ----------------------------------------------------------------------
# 16. CALCULATE TRANSITION TIMING
# ----------------------------------------------------------------------

transition_df["transition_gap_seconds"] = (
    transition_df["event_timestamp"]
    - transition_df["previous_event_timestamp"]
).dt.total_seconds()

transition_df["previous_to_current_loss_gap"] = (
    transition_df["previous_seconds_before_loss"]
    - transition_df["seconds_before_loss"]
)


# ----------------------------------------------------------------------
# 17. BUILD SIGNAL-TO-SIGNAL TRANSITION SUMMARY
# ----------------------------------------------------------------------

print()
print("CALCULATING SIGNAL-TO-SIGNAL TRANSITION FREQUENCIES")
print("-" * 70)

transition_summary = (
    transition_df
    .groupby(
        [
            "previous_signal",
            "signal"
        ]
    )
    .agg(
        transition_count=(
            "loss_event_id",
            "count"
        ),
        unique_loss_events=(
            "loss_event_id",
            "nunique"
        ),
        mean_transition_gap_seconds=(
            "transition_gap_seconds",
            "mean"
        ),
        median_transition_gap_seconds=(
            "transition_gap_seconds",
            "median"
        )
    )
    .reset_index()
)

transition_summary["loss_event_coverage_percent"] = (
    transition_summary["unique_loss_events"]
    / unique_losses
    * 100
)

transition_summary = transition_summary.sort_values(
    [
        "transition_count",
        "unique_loss_events"
    ],
    ascending=False
)

transition_summary["transition_rank"] = (
    np.arange(len(transition_summary))
    + 1
)

transition_summary = transition_summary[
    [
        "transition_rank",
        "previous_signal",
        "signal",
        "transition_count",
        "unique_loss_events",
        "loss_event_coverage_percent",
        "mean_transition_gap_seconds",
        "median_transition_gap_seconds"
    ]
]

print(
    transition_summary.head(30).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 18. IDENTIFY ESCALATION PATHS
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR ESCALATION PATHS")
print("-" * 70)

# Each LOSS event becomes an ordered sequence of signals.
# Repeated occurrences of the same signal are retained because
# repetition may itself be part of the escalation behaviour.

def build_signal_path(group):
    return " -> ".join(
        group["signal"].astype(str).tolist()
    )


loss_paths = (
    sequence_df
    .groupby("loss_event_id", sort=False)
    .apply(build_signal_path)
    .reset_index(name="precursor_signal_path")
)

path_counts = (
    loss_paths
    .groupby("precursor_signal_path")
    .agg(
        loss_event_count=(
            "loss_event_id",
            "nunique"
        )
    )
    .reset_index()
)

path_counts["loss_event_share_percent"] = (
    path_counts["loss_event_count"]
    / unique_losses
    * 100
)

path_counts = path_counts.sort_values(
    "loss_event_count",
    ascending=False
)

path_counts["path_rank"] = (
    np.arange(len(path_counts))
    + 1
)

path_counts = path_counts[
    [
        "path_rank",
        "precursor_signal_path",
        "loss_event_count",
        "loss_event_share_percent"
    ]
]

print(
    path_counts.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 19. BUILD SHORT ESCALATION PATHS
# ----------------------------------------------------------------------

print()
print("BUILDING SHORT PRECURSOR ESCALATION PATTERNS")
print("-" * 70)

# To make the escalation analysis more useful, we also construct
# paths based on the first three distinct precursor signals.

def first_three_distinct(group):

    signals = []

    for signal in group["signal"].astype(str):

        if not signals or signal != signals[-1]:
            signals.append(signal)

        if len(signals) == 3:
            break

    return " -> ".join(signals)


short_paths = (
    sequence_df
    .groupby("loss_event_id", sort=False)
    .apply(first_three_distinct)
    .reset_index(name="three_signal_path")
)

short_path_summary = (
    short_paths
    .groupby("three_signal_path")
    .agg(
        loss_event_count=(
            "loss_event_id",
            "nunique"
        )
    )
    .reset_index()
)

short_path_summary["loss_event_share_percent"] = (
    short_path_summary["loss_event_count"]
    / unique_losses
    * 100
)

short_path_summary = short_path_summary.sort_values(
    "loss_event_count",
    ascending=False
)

short_path_summary["path_rank"] = (
    np.arange(len(short_path_summary))
    + 1
)

print(
    short_path_summary.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 20. SIGNAL ESCALATION POSITION ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING SIGNAL POSITION WITHIN LOSS ESCALATION")
print("-" * 70)

position_summary = (
    sequence_df
    .groupby("signal")
    .agg(
        precursor_occurrences=(
            "loss_event_id",
            "count"
        ),
        loss_events_represented=(
            "loss_event_id",
            "nunique"
        ),
        mean_sequence_position=(
            "sequence_position",
            "mean"
        ),
        median_sequence_position=(
            "sequence_position",
            "median"
        ),
        mean_sequence_progress_percent=(
            "sequence_progress_percent",
            "mean"
        ),
        median_sequence_progress_percent=(
            "sequence_progress_percent",
            "median"
        ),
        mean_seconds_before_loss=(
            "seconds_before_loss",
            "mean"
        ),
        median_seconds_before_loss=(
            "seconds_before_loss",
            "median"
        )
    )
    .reset_index()
)

position_summary["loss_event_coverage_percent"] = (
    position_summary["loss_events_represented"]
    / unique_losses
    * 100
)

position_summary = position_summary.sort_values(
    "median_seconds_before_loss"
)

print(
    position_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 21. IDENTIFY HIGH-FREQUENCY ESCALATION TRANSITIONS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING HIGH-FREQUENCY ESCALATION TRANSITIONS")
print("-" * 70)

high_frequency_transitions = transition_summary[
    transition_summary["loss_event_coverage_percent"] >= 5
].copy()

high_frequency_transitions = (
    high_frequency_transitions
    .sort_values(
        [
            "loss_event_coverage_percent",
            "transition_count"
        ],
        ascending=False
    )
)

print(
    high_frequency_transitions.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 22. INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING PRECURSOR SEQUENCE INTEGRITY TESTS")
print("-" * 70)

integrity_results = []


# Test 1
integrity_results.append(
    {
        "test": "No availability signal included",
        "status": (
            "PASSED"
            if not (
                sequence_df["signal"]
                .astype(str)
                .str.lower()
                .eq("avail")
                .any()
            )
            else "FAILED"
        ),
        "details": (
            "Availability signal excluded from "
            "sequence analysis"
        )
    }
)


# Test 2
sequence_order_valid = True

for loss_id, group in sequence_df.groupby(
    "loss_event_id"
):

    timestamps = group["event_timestamp"]

    if not timestamps.is_monotonic_increasing:
        sequence_order_valid = False
        break

integrity_results.append(
    {
        "test": "Precursor events chronologically ordered",
        "status": (
            "PASSED"
            if sequence_order_valid
            else "FAILED"
        ),
        "details": (
            "Events are ordered chronologically "
            "within each LOSS event"
        )
    }
)


# Test 3
negative_gaps = (
    transition_df[
        transition_df["transition_gap_seconds"] < 0
    ]
)

integrity_results.append(
    {
        "test": "No negative transition gaps",
        "status": (
            "PASSED"
            if len(negative_gaps) == 0
            else "WARNING"
        ),
        "details": (
            f"Negative gaps detected = "
            f"{len(negative_gaps):,}"
        )
    }
)


# Test 4
invalid_positions = sequence_df[
    sequence_df["sequence_position"]
    > sequence_df["sequence_length"]
]

integrity_results.append(
    {
        "test": "Sequence positions valid",
        "status": (
            "PASSED"
            if len(invalid_positions) == 0
            else "FAILED"
        ),
        "details": (
            f"Invalid sequence positions = "
            f"{len(invalid_positions):,}"
        )
    }
)


# Test 5
losses_without_sequences = (
    unique_losses
    - sequence_df["loss_event_id"].nunique()
)

integrity_results.append(
    {
        "test": "LOSS events represented in sequences",
        "status": (
            "PASSED"
            if losses_without_sequences == 0
            else "WARNING"
        ),
        "details": (
            f"LOSS events without precursor "
            f"sequence = {losses_without_sequences:,}"
        )
    }
)


# Test 6
first_count = (
    first_precursors["loss_event_id"]
    .nunique()
)

integrity_results.append(
    {
        "test": "Each LOSS has first precursor",
        "status": (
            "PASSED"
            if first_count == unique_losses
            else "WARNING"
        ),
        "details": (
            f"LOSS events with first precursor = "
            f"{first_count:,}; "
            f"LOSS events represented = "
            f"{unique_losses:,}"
        )
    }
)


# Test 7
last_count = (
    last_precursors["loss_event_id"]
    .nunique()
)

integrity_results.append(
    {
        "test": "Each LOSS has last precursor",
        "status": (
            "PASSED"
            if last_count == unique_losses
            else "WARNING"
        ),
        "details": (
            f"LOSS events with last precursor = "
            f"{last_count:,}; "
            f"LOSS events represented = "
            f"{unique_losses:,}"
        )
    }
)


integrity_df = pd.DataFrame(
    integrity_results
)

print(
    integrity_df.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 23. SAVE SEQUENCE DATASET
# ----------------------------------------------------------------------

print()
print("SAVING STEP 32 ANALYTICAL DATASETS")
print("-" * 70)

sequence_output_columns = [
    "availability_episode_id",
    "loss_event_id",
    "loss_timestamp",
    "raw_event_id",
    "event_timestamp",
    "signal",
    "value",
    "signal_type",
    "seconds_before_loss",
    "precursor_window_seconds",
    "sequence_position",
    "sequence_length",
    "sequence_progress_percent",
    "is_first_precursor",
    "is_last_precursor"
]

sequence_df[
    sequence_output_columns
].to_csv(
    OUTPUT_SEQUENCE,
    index=False
)


# ----------------------------------------------------------------------
# 24. SAVE TRANSITION DATASET
# ----------------------------------------------------------------------

transition_output_columns = [
    "loss_event_id",
    "previous_signal",
    "signal",
    "previous_event_timestamp",
    "event_timestamp",
    "previous_seconds_before_loss",
    "seconds_before_loss",
    "transition_gap_seconds",
    "previous_to_current_loss_gap"
]

transition_df[
    transition_output_columns
].to_csv(
    OUTPUT_TRANSITIONS,
    index=False
)


# ----------------------------------------------------------------------
# 25. SAVE FIRST PRECURSOR ANALYSIS
# ----------------------------------------------------------------------

first_summary.to_csv(
    OUTPUT_FIRST,
    index=False
)


# ----------------------------------------------------------------------
# 26. SAVE LAST PRECURSOR ANALYSIS
# ----------------------------------------------------------------------

last_summary.to_csv(
    OUTPUT_LAST,
    index=False
)


# ----------------------------------------------------------------------
# 27. SAVE ESCALATION PATHS
# ----------------------------------------------------------------------

path_counts.to_csv(
    OUTPUT_ESCALATION,
    index=False
)


# ----------------------------------------------------------------------
# 28. SAVE INTEGRITY DATASET
# ----------------------------------------------------------------------

integrity_df.to_csv(
    OUTPUT_INTEGRITY,
    index=False
)


# ----------------------------------------------------------------------
# 29. GENERATE SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR SEQUENCE SUMMARY")
print("-" * 70)

top_first_signal = (
    first_summary.iloc[0]["signal"]
    if not first_summary.empty
    else "N/A"
)

top_last_signal = (
    last_summary.iloc[0]["signal"]
    if not last_summary.empty
    else "N/A"
)

top_transition = (
    transition_summary.iloc[0]
    if not transition_summary.empty
    else None
)

top_path = (
    path_counts.iloc[0]
    if not path_counts.empty
    else None
)

summary_lines = []

summary_lines.append(
    "NIST SMART MANUFACTURING TEST BED"
)

summary_lines.append(
    "GFAgie01 PRECURSOR SEQUENCE & "
    "ESCALATION ANALYSIS"
)

summary_lines.append(
    "STEP 32"
)

summary_lines.append("")

summary_lines.append(
    f"Input precursor records: "
    f"{initial_count:,}"
)

summary_lines.append(
    f"Valid sequence records: "
    f"{len(sequence_df):,}"
)

summary_lines.append(
    f"Unique LOSS events represented: "
    f"{unique_losses:,}"
)

summary_lines.append(
    f"Unique precursor signals: "
    f"{unique_signals:,}"
)

summary_lines.append(
    f"Unique precursor windows: "
    f"{unique_windows:,}"
)

summary_lines.append("")

summary_lines.append(
    f"Top first precursor signal: "
    f"{top_first_signal}"
)

summary_lines.append(
    f"Top last precursor signal: "
    f"{top_last_signal}"
)

if top_transition is not None:

    summary_lines.append(
        "Most frequent precursor transition: "
        f"{top_transition['previous_signal']} "
        f"-> "
        f"{top_transition['signal']}"
    )

    summary_lines.append(
        "Most frequent transition count: "
        f"{int(top_transition['transition_count']):,}"
    )

if top_path is not None:

    summary_lines.append(
        "Most frequent complete precursor path: "
        f"{top_path['precursor_signal_path']}"
    )

    summary_lines.append(
        "Most frequent path LOSS events: "
        f"{int(top_path['loss_event_count']):,}"
    )

summary_lines.append("")

summary_lines.append(
    "TIMESTAMP QUALITY"
)

summary_lines.append(
    f"Invalid LOSS timestamps: "
    f"{invalid_loss_timestamps:,}"
)

summary_lines.append(
    f"Invalid event timestamps: "
    f"{invalid_event_timestamps:,}"
)

summary_lines.append("")

summary_lines.append(
    "OUTPUT DATASETS"
)

summary_lines.append(
    OUTPUT_SEQUENCE
)

summary_lines.append(
    OUTPUT_TRANSITIONS
)

summary_lines.append(
    OUTPUT_FIRST
)

summary_lines.append(
    OUTPUT_LAST
)

summary_lines.append(
    OUTPUT_ESCALATION
)

summary_lines.append(
    OUTPUT_INTEGRITY
)

with open(
    OUTPUT_SUMMARY,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "\n".join(summary_lines)
    )


# ----------------------------------------------------------------------
# 30. FINAL REPORT
# ----------------------------------------------------------------------

print()
print("=" * 70)
print(
    "GFAgie01 PRECURSOR SEQUENCE & "
    "ESCALATION ANALYSIS COMPLETE"
)
print("=" * 70)

print()
print(
    f"Precursor records analysed : "
    f"{initial_count:,}"
)

print(
    f"Valid sequence records     : "
    f"{len(sequence_df):,}"
)

print(
    f"Unique LOSS events         : "
    f"{unique_losses:,}"
)

print(
    f"Unique precursor signals   : "
    f"{unique_signals:,}"
)

print(
    f"First precursor signal     : "
    f"{top_first_signal}"
)

print(
    f"Last precursor signal      : "
    f"{top_last_signal}"
)

if top_transition is not None:

    print(
        "Top precursor transition   : "
        f"{top_transition['previous_signal']} "
        f"-> "
        f"{top_transition['signal']}"
    )

    print(
        f"Transition count           : "
        f"{int(top_transition['transition_count']):,}"
    )

if top_path is not None:

    print(
        "Top escalation path        : "
        f"{top_path['precursor_signal_path']}"
    )

    print(
        f"Path LOSS events           : "
        f"{int(top_path['loss_event_count']):,}"
    )

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(OUTPUT_SEQUENCE)
print(OUTPUT_TRANSITIONS)
print(OUTPUT_FIRST)
print(OUTPUT_LAST)
print(OUTPUT_ESCALATION)
print(OUTPUT_INTEGRITY)
print(OUTPUT_SUMMARY)

print()
print("=" * 70)
import os
import sys
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR WARNING ESCALATION & EPISODE VALIDATION ANALYSIS
# STEP 35
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRECURSOR WARNING ESCALATION & EPISODE VALIDATION ANALYSIS")
print("STEP 35")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

PRECURSOR_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

SEQUENCE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_analysis.csv"
)

PATTERN_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_pattern_early_warning.csv"
)

SIGNAL_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_early_warning.csv"
)

WINDOW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_early_warning_by_window.csv"
)


# ----------------------------------------------------------------------
# 2. VERIFY INPUTS
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 34 INPUTS")
print("-" * 70)

required_files = {
    "GFAgie01_availability_loss_precursors.csv": PRECURSOR_FILE,
    "GFAgie01_precursor_sequence_analysis.csv": SEQUENCE_FILE,
    "GFAgie01_precursor_pattern_early_warning.csv": PATTERN_FILE,
    "GFAgie01_precursor_signal_early_warning.csv": SIGNAL_FILE,
    "GFAgie01_precursor_early_warning_by_window.csv": WINDOW_FILE,
}

missing_files = []

for name, path in required_files.items():

    if os.path.exists(path):
        print(f"Found: {name}")

    else:
        print(f"MISSING: {name}")
        missing_files.append(name)


if missing_files:

    print()
    print("ERROR")
    print("-" * 70)
    print("Required Step 34 input files are missing.")

    for item in missing_files:
        print(f"- {item}")

    sys.exit(1)


# ----------------------------------------------------------------------
# 3. LOAD PRECURSOR DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR DATA")
print("-" * 70)

precursor = pd.read_csv(
    PRECURSOR_FILE,
    low_memory=False
)

print(f"Precursor records loaded : {len(precursor):,}")
print("Columns:")
print(", ".join(precursor.columns))


# ----------------------------------------------------------------------
# 4. LOAD SEQUENCE DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR SEQUENCE DATA")
print("-" * 70)

sequence = pd.read_csv(
    SEQUENCE_FILE,
    low_memory=False
)

print(f"Sequence records loaded  : {len(sequence):,}")
print("Columns:")
print(", ".join(sequence.columns))


# ----------------------------------------------------------------------
# 5. LOAD STEP 34 PATTERN DATA
# ----------------------------------------------------------------------

print()
print("LOADING STEP 34 PATTERN DATA")
print("-" * 70)

pattern_profile = pd.read_csv(
    PATTERN_FILE,
    low_memory=False
)

print(f"Pattern records loaded   : {len(pattern_profile):,}")
print("Columns:")
print(", ".join(pattern_profile.columns))


# ----------------------------------------------------------------------
# 6. LOAD STEP 34 SIGNAL DATA
# ----------------------------------------------------------------------

print()
print("LOADING STEP 34 SIGNAL DATA")
print("-" * 70)

signal_profile = pd.read_csv(
    SIGNAL_FILE,
    low_memory=False
)

print(f"Signal records loaded    : {len(signal_profile):,}")


# ----------------------------------------------------------------------
# 7. LOAD STEP 34 WINDOW DATA
# ----------------------------------------------------------------------

print()
print("LOADING STEP 34 WINDOW DATA")
print("-" * 70)

window_profile = pd.read_csv(
    WINDOW_FILE,
    low_memory=False
)

print(f"Window records loaded    : {len(window_profile):,}")


# ----------------------------------------------------------------------
# 8. IDENTIFY ANALYTICAL COLUMNS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING ANALYTICAL COLUMNS")
print("-" * 70)

loss_column = "loss_event_id"
signal_column = "signal"
temporal_column = "seconds_before_loss"
window_column = "precursor_window_seconds"

sequence_position_column = "sequence_position"
sequence_length_column = "sequence_length"

required_precursor_columns = [
    loss_column,
    signal_column,
    temporal_column,
    window_column
]

required_sequence_columns = [
    loss_column,
    signal_column,
    temporal_column,
    sequence_position_column,
    sequence_length_column
]

missing_precursor_columns = [
    c for c in required_precursor_columns
    if c not in precursor.columns
]

missing_sequence_columns = [
    c for c in required_sequence_columns
    if c not in sequence.columns
]

if missing_precursor_columns:

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Missing precursor columns:",
        ", ".join(missing_precursor_columns)
    )

    sys.exit(1)

if missing_sequence_columns:

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Missing sequence columns:",
        ", ".join(missing_sequence_columns)
    )

    sys.exit(1)

print(f"LOSS identifier       : {loss_column}")
print(f"Signal column         : {signal_column}")
print(f"Temporal column       : {temporal_column}")
print(f"Window column         : {window_column}")
print(f"Sequence position     : {sequence_position_column}")
print(f"Sequence length       : {sequence_length_column}")


# ----------------------------------------------------------------------
# 9. NORMALISE TYPES
# ----------------------------------------------------------------------

print()
print("NORMALISING ANALYTICAL DATA TYPES")
print("-" * 70)

precursor[loss_column] = precursor[loss_column].astype("string")
precursor[signal_column] = precursor[signal_column].astype("string")

precursor[temporal_column] = pd.to_numeric(
    precursor[temporal_column],
    errors="coerce"
)

precursor[window_column] = pd.to_numeric(
    precursor[window_column],
    errors="coerce"
)

sequence[loss_column] = sequence[loss_column].astype("string")
sequence[signal_column] = sequence[signal_column].astype("string")

sequence[temporal_column] = pd.to_numeric(
    sequence[temporal_column],
    errors="coerce"
)

sequence[sequence_position_column] = pd.to_numeric(
    sequence[sequence_position_column],
    errors="coerce"
)

sequence[sequence_length_column] = pd.to_numeric(
    sequence[sequence_length_column],
    errors="coerce"
)


# ----------------------------------------------------------------------
# 10. DATA QUALITY CHECKS
# ----------------------------------------------------------------------

print()
print("RUNNING DATA QUALITY CHECKS")
print("-" * 70)

sequence_missing_loss = sequence[loss_column].isna().sum()
sequence_missing_signal = sequence[signal_column].isna().sum()
sequence_missing_time = sequence[temporal_column].isna().sum()

precursor_missing_loss = precursor[loss_column].isna().sum()
precursor_missing_signal = precursor[signal_column].isna().sum()
precursor_missing_time = precursor[temporal_column].isna().sum()
precursor_missing_window = precursor[window_column].isna().sum()

print(
    f"Sequence missing LOSS identifiers : "
    f"{sequence_missing_loss:,}"
)

print(
    f"Sequence missing signals          : "
    f"{sequence_missing_signal:,}"
)

print(
    f"Sequence missing temporal values  : "
    f"{sequence_missing_time:,}"
)

print(
    f"Precursor missing LOSS identifiers: "
    f"{precursor_missing_loss:,}"
)

print(
    f"Precursor missing signals         : "
    f"{precursor_missing_signal:,}"
)

print(
    f"Precursor missing temporal values : "
    f"{precursor_missing_time:,}"
)

print(
    f"Precursor missing window values   : "
    f"{precursor_missing_window:,}"
)


# ----------------------------------------------------------------------
# 11. CLEAN ANALYTICAL RECORDS
# ----------------------------------------------------------------------

precursor_clean = precursor.dropna(
    subset=[
        loss_column,
        signal_column,
        temporal_column,
        window_column
    ]
).copy()

sequence_clean = sequence.dropna(
    subset=[
        loss_column,
        signal_column,
        temporal_column,
        sequence_position_column,
        sequence_length_column
    ]
).copy()


# ----------------------------------------------------------------------
# 12. BUILD LOSS EVENT POPULATION
# ----------------------------------------------------------------------

print()
print("BUILDING LOSS EVENT POPULATION")
print("-" * 70)

loss_events = sorted(
    precursor_clean[loss_column].dropna().unique()
)

loss_event_count = len(loss_events)

print(
    f"Unique LOSS events represented : "
    f"{loss_event_count:,}"
)


# ----------------------------------------------------------------------
# 13. BUILD OBSERVED THREE-SIGNAL SEQUENCES
# ----------------------------------------------------------------------

print()
print("CONSTRUCTING OBSERVED THREE-SIGNAL SEQUENCES")
print("-" * 70)

sequence_sorted = sequence_clean.sort_values(
    [
        loss_column,
        temporal_column
    ],
    ascending=[
        True,
        False
    ]
).copy()


# ----------------------------------------------------------------------
# 14. CONSTRUCT THREE-SIGNAL WINDOWS
# ----------------------------------------------------------------------

print()
print("BUILDING THREE-SIGNAL OCCURRENCES")
print("-" * 70)

sequence_sorted["signal_1"] = (
    sequence_sorted
    .groupby(loss_column)[signal_column]
    .shift(0)
)

sequence_sorted["signal_2"] = (
    sequence_sorted
    .groupby(loss_column)[signal_column]
    .shift(-1)
)

sequence_sorted["signal_3"] = (
    sequence_sorted
    .groupby(loss_column)[signal_column]
    .shift(-2)
)

sequence_sorted["time_1"] = (
    sequence_sorted
    .groupby(loss_column)[temporal_column]
    .shift(0)
)

sequence_sorted["time_2"] = (
    sequence_sorted
    .groupby(loss_column)[temporal_column]
    .shift(-1)
)

sequence_sorted["time_3"] = (
    sequence_sorted
    .groupby(loss_column)[temporal_column]
    .shift(-2)
)


sequence_sorted["three_signal_path"] = (
    sequence_sorted["signal_1"].astype("string")
    + " -> "
    + sequence_sorted["signal_2"].astype("string")
    + " -> "
    + sequence_sorted["signal_3"].astype("string")
)


sequence_occurrences = sequence_sorted.dropna(
    subset=[
        "signal_1",
        "signal_2",
        "signal_3",
        "time_1",
        "time_2",
        "time_3"
    ]
).copy()


print(
    f"Observed three-signal sequence records : "
    f"{len(sequence_occurrences):,}"
)

print(
    f"LOSS events containing sequences       : "
    f"{sequence_occurrences[loss_column].nunique():,}"
)


# ----------------------------------------------------------------------
# 15. CALCULATE PATTERN LEAD TIMES
# ----------------------------------------------------------------------

print()
print("CALCULATING PATTERN LEAD TIMES")
print("-" * 70)

# The earliest member of the three-signal sequence represents
# the beginning of the observed pattern and therefore its
# warning lead time.

sequence_occurrences["pattern_start_lead_time"] = (
    sequence_occurrences[temporal_column]
)

sequence_occurrences["pattern_end_lead_time"] = (
    sequence_occurrences["time_3"]
)

sequence_occurrences["pattern_duration_seconds"] = (
    sequence_occurrences["pattern_start_lead_time"]
    - sequence_occurrences["pattern_end_lead_time"]
)


# ----------------------------------------------------------------------
# 16. DEDUPLICATE PATTERN / LOSS OCCURRENCES
# ----------------------------------------------------------------------

print()
print("DEDUPLICATING PATTERN / LOSS OCCURRENCES")
print("-" * 70)

pattern_loss = (
    sequence_occurrences
    .sort_values(
        [
            loss_column,
            "three_signal_path",
            "pattern_start_lead_time"
        ],
        ascending=[
            True,
            True,
            False
        ]
    )
    .drop_duplicates(
        subset=[
            loss_column,
            "three_signal_path"
        ],
        keep="first"
    )
    .copy()
)

print(
    f"Unique pattern / LOSS combinations : "
    f"{len(pattern_loss):,}"
)


# ----------------------------------------------------------------------
# 17. FIRST WARNING PER LOSS EVENT
# ----------------------------------------------------------------------

print()
print("IDENTIFYING FIRST WARNING PER LOSS EVENT")
print("-" * 70)

first_warning = (
    sequence_occurrences
    .sort_values(
        [
            loss_column,
            "pattern_start_lead_time"
        ],
        ascending=[
            True,
            False
        ]
    )
    .drop_duplicates(
        subset=[loss_column],
        keep="first"
    )
    .copy()
)

first_warning = first_warning[
    [
        loss_column,
        "three_signal_path",
        "pattern_start_lead_time",
        "pattern_end_lead_time",
        "pattern_duration_seconds"
    ]
].copy()

first_warning = first_warning.rename(
    columns={
        "three_signal_path":
            "first_warning_pattern",
        "pattern_start_lead_time":
            "first_warning_lead_time_seconds",
        "pattern_end_lead_time":
            "first_warning_final_signal_lead_time_seconds",
        "pattern_duration_seconds":
            "first_warning_pattern_duration_seconds"
    }
)

print(
    f"LOSS events with identifiable first warning : "
    f"{len(first_warning):,}"
)


# ----------------------------------------------------------------------
# 18. FIRST SIGNAL PER LOSS EVENT
# ----------------------------------------------------------------------

print()
print("IDENTIFYING FIRST PRECURSOR SIGNAL PER LOSS")
print("-" * 70)

first_signal = (
    precursor_clean
    .sort_values(
        [
            loss_column,
            temporal_column
        ],
        ascending=[
            True,
            False
        ]
    )
    .drop_duplicates(
        subset=[loss_column],
        keep="first"
    )
    .copy()
)

first_signal = first_signal[
    [
        loss_column,
        signal_column,
        temporal_column
    ]
].copy()

first_signal = first_signal.rename(
    columns={
        signal_column:
            "first_precursor_signal",
        temporal_column:
            "first_precursor_signal_lead_time_seconds"
    }
)


# ----------------------------------------------------------------------
# 19. LAST PRECURSOR SIGNAL PER LOSS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING LAST PRECURSOR SIGNAL PER LOSS")
print("-" * 70)

last_signal = (
    precursor_clean
    .sort_values(
        [
            loss_column,
            temporal_column
        ],
        ascending=[
            True,
            True
        ]
    )
    .drop_duplicates(
        subset=[loss_column],
        keep="first"
    )
    .copy()
)

last_signal = last_signal[
    [
        loss_column,
        signal_column,
        temporal_column
    ]
].copy()

last_signal = last_signal.rename(
    columns={
        signal_column:
            "last_precursor_signal",
        temporal_column:
            "last_precursor_signal_lead_time_seconds"
    }
)


# ----------------------------------------------------------------------
# 20. BUILD EPISODE WARNING PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING EPISODE-LEVEL WARNING PROFILE")
print("-" * 70)

episode_profile = pd.DataFrame({
    loss_column: loss_events
})

episode_profile = episode_profile.merge(
    first_warning,
    on=loss_column,
    how="left"
)

episode_profile = episode_profile.merge(
    first_signal,
    on=loss_column,
    how="left"
)

episode_profile = episode_profile.merge(
    last_signal,
    on=loss_column,
    how="left"
)


# ----------------------------------------------------------------------
# 21. COUNT DISTINCT PRECURSOR SIGNALS PER LOSS
# ----------------------------------------------------------------------

signal_counts = (
    precursor_clean
    .groupby(loss_column)[signal_column]
    .nunique()
    .reset_index(
        name="unique_precursor_signal_count"
    )
)

episode_profile = episode_profile.merge(
    signal_counts,
    on=loss_column,
    how="left"
)


# ----------------------------------------------------------------------
# 22. COUNT PRECURSOR EVENTS PER LOSS
# ----------------------------------------------------------------------

event_counts = (
    precursor_clean
    .groupby(loss_column)
    .size()
    .reset_index(
        name="precursor_event_count"
    )
)

episode_profile = episode_profile.merge(
    event_counts,
    on=loss_column,
    how="left"
)


# ----------------------------------------------------------------------
# 23. WARNING TIER CLASSIFICATION
# ----------------------------------------------------------------------

print()
print("CLASSIFYING OPERATIONAL WARNING TIERS")
print("-" * 70)


def classify_warning_tier(row):

    lead = row["first_warning_lead_time_seconds"]

    signal_count = row[
        "unique_precursor_signal_count"
    ]

    pattern = row["first_warning_pattern"]

    if pd.isna(lead):

        return "NO_IDENTIFIABLE_PATTERN"

    if (
        lead >= 180
        and signal_count >= 4
    ):

        return "TIER_1_EARLY_INDICATION"

    if (
        lead >= 60
        and signal_count >= 3
    ):

        return "TIER_2_ESCALATING_CONDITION"

    return "TIER_3_HIGH_CONFIDENCE_IMMINENT_LOSS"


episode_profile["warning_tier"] = (
    episode_profile.apply(
        classify_warning_tier,
        axis=1
    )
)


# ----------------------------------------------------------------------
# 24. ESCALATION DEPTH
# ----------------------------------------------------------------------

print()
print("CALCULATING ESCALATION DEPTH")
print("-" * 70)

episode_profile["escalation_depth"] = (
    episode_profile[
        "unique_precursor_signal_count"
    ]
)

episode_profile["escalation_class"] = np.select(
    [
        episode_profile["escalation_depth"] >= 6,
        episode_profile["escalation_depth"] >= 4,
        episode_profile["escalation_depth"] >= 2,
        episode_profile["escalation_depth"] == 1
    ],
    [
        "BROAD_MULTI_SIGNAL_ESCALATION",
        "MULTI_SIGNAL_ESCALATION",
        "LIMITED_ESCALATION",
        "SINGLE_SIGNAL_WARNING"
    ],
    default="NO_SIGNAL_ESCALATION"
)


# ----------------------------------------------------------------------
# 25. PATTERN-LEVEL ESCALATION PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING PATTERN-LEVEL ESCALATION PROFILE")
print("-" * 70)

pattern_escalation = (
    pattern_loss
    .groupby("three_signal_path")
    .agg(
        loss_event_count=(
            loss_column,
            "nunique"
        ),
        median_first_warning_lead_seconds=(
            "pattern_start_lead_time",
            "median"
        ),
        mean_first_warning_lead_seconds=(
            "pattern_start_lead_time",
            "mean"
        ),
        median_pattern_duration_seconds=(
            "pattern_duration_seconds",
            "median"
        ),
        mean_pattern_duration_seconds=(
            "pattern_duration_seconds",
            "mean"
        ),
        lead_time_std_seconds=(
            "pattern_start_lead_time",
            "std"
        )
    )
    .reset_index()
)


# ----------------------------------------------------------------------
# 26. PATTERN POPULATION COVERAGE
# ----------------------------------------------------------------------

pattern_escalation["loss_event_coverage_percent"] = (
    pattern_escalation["loss_event_count"]
    / loss_event_count
    * 100
)


# ----------------------------------------------------------------------
# 27. LEAD TIME CONSISTENCY
# ----------------------------------------------------------------------

pattern_escalation["lead_time_consistency_percent"] = (
    100
    - (
        pattern_escalation["lead_time_std_seconds"]
        /
        pattern_escalation[
            "mean_first_warning_lead_seconds"
        ].replace(0, np.nan)
        * 100
    )
)

pattern_escalation[
    "lead_time_consistency_percent"
] = (
    pattern_escalation[
        "lead_time_consistency_percent"
    ]
    .clip(lower=0, upper=100)
    .fillna(0)
)


# ----------------------------------------------------------------------
# 28. PATTERN RELIABILITY SCORE
# ----------------------------------------------------------------------

pattern_escalation["pattern_reliability_score"] = (
    (
        pattern_escalation[
            "loss_event_coverage_percent"
        ]
        / 100
    )
    *
    (
        pattern_escalation[
            "lead_time_consistency_percent"
        ]
        / 100
    )
)


# ----------------------------------------------------------------------
# 29. PATTERN WARNING STRENGTH
# ----------------------------------------------------------------------

def warning_strength(score):

    if score >= 0.70:
        return "VERY HIGH"

    if score >= 0.50:
        return "HIGH"

    if score >= 0.30:
        return "MODERATE"

    if score >= 0.15:
        return "LOW"

    return "VERY LOW"


pattern_escalation[
    "warning_strength"
] = pattern_escalation[
    "pattern_reliability_score"
].apply(
    warning_strength
)


# ----------------------------------------------------------------------
# 30. RANK PATTERNS
# ----------------------------------------------------------------------

pattern_escalation = (
    pattern_escalation
    .sort_values(
        [
            "pattern_reliability_score",
            "loss_event_coverage_percent",
            "median_first_warning_lead_seconds"
        ],
        ascending=[
            False,
            False,
            False
        ]
    )
    .reset_index(drop=True)
)

pattern_escalation[
    "escalation_rank"
] = (
    np.arange(
        1,
        len(pattern_escalation) + 1
    )
)


# ----------------------------------------------------------------------
# 31. SIGNAL-LEVEL ESCALATION PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING SIGNAL-LEVEL ESCALATION PROFILE")
print("-" * 70)

signal_escalation = (
    precursor_clean
    .groupby(signal_column)
    .agg(
        loss_event_count=(
            loss_column,
            "nunique"
        ),
        precursor_event_count=(
            signal_column,
            "size"
        ),
        median_lead_time_seconds=(
            temporal_column,
            "median"
        ),
        mean_lead_time_seconds=(
            temporal_column,
            "mean"
        ),
        lead_time_std_seconds=(
            temporal_column,
            "std"
        )
    )
    .reset_index()
)


signal_escalation[
    "loss_event_coverage_percent"
] = (
    signal_escalation[
        "loss_event_count"
    ]
    / loss_event_count
    * 100
)


signal_escalation[
    "lead_time_consistency_percent"
] = (
    100
    -
    (
        signal_escalation[
            "lead_time_std_seconds"
        ]
        /
        signal_escalation[
            "mean_lead_time_seconds"
        ].replace(0, np.nan)
        * 100
    )
)


signal_escalation[
    "lead_time_consistency_percent"
] = (
    signal_escalation[
        "lead_time_consistency_percent"
    ]
    .clip(lower=0, upper=100)
    .fillna(0)
)


signal_escalation[
    "signal_early_warning_score"
] = (
    (
        signal_escalation[
            "loss_event_coverage_percent"
        ]
        / 100
    )
    *
    (
        signal_escalation[
            "lead_time_consistency_percent"
        ]
        / 100
    )
)


signal_escalation[
    "signal_warning_strength"
] = (
    signal_escalation[
        "signal_early_warning_score"
    ]
    .apply(
        warning_strength
    )
)


signal_escalation = (
    signal_escalation
    .sort_values(
        [
            "signal_early_warning_score",
            "loss_event_coverage_percent"
        ],
        ascending=[
            False,
            False
        ]
    )
    .reset_index(drop=True)
)


signal_escalation[
    "escalation_rank"
] = (
    np.arange(
        1,
        len(signal_escalation) + 1
    )
)


# ----------------------------------------------------------------------
# 32. WARNING TIER SUMMARY
# ----------------------------------------------------------------------

print()
print("BUILDING WARNING TIER SUMMARY")
print("-" * 70)

tier_summary = (
    episode_profile
    .groupby("warning_tier")
    .agg(
        loss_event_count=(
            loss_column,
            "nunique"
        ),
        median_first_warning_lead_seconds=(
            "first_warning_lead_time_seconds",
            "median"
        ),
        mean_first_warning_lead_seconds=(
            "first_warning_lead_time_seconds",
            "mean"
        ),
        median_precursor_signal_count=(
            "unique_precursor_signal_count",
            "median"
        ),
        mean_precursor_event_count=(
            "precursor_event_count",
            "mean"
        )
    )
    .reset_index()
)


tier_summary[
    "loss_event_share_percent"
] = (
    tier_summary[
        "loss_event_count"
    ]
    / loss_event_count
    * 100
)


tier_order = {
    "TIER_1_EARLY_INDICATION": 1,
    "TIER_2_ESCALATING_CONDITION": 2,
    "TIER_3_HIGH_CONFIDENCE_IMMINENT_LOSS": 3,
    "NO_IDENTIFIABLE_PATTERN": 4
}

tier_summary["tier_order"] = (
    tier_summary["warning_tier"]
    .map(tier_order)
)

tier_summary = (
    tier_summary
    .sort_values("tier_order")
    .drop(columns="tier_order")
)


# ----------------------------------------------------------------------
# 33. ESCALATION TRANSITIONS
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR ESCALATION TRANSITIONS")
print("-" * 70)

transition_base = (
    sequence_clean
    .sort_values(
        [
            loss_column,
            temporal_column
        ],
        ascending=[
            True,
            False
        ]
    )
    .copy()
)

transition_base["next_signal"] = (
    transition_base
    .groupby(loss_column)[signal_column]
    .shift(-1)
)

transition_base["next_time"] = (
    transition_base
    .groupby(loss_column)[temporal_column]
    .shift(-1)
)

transitions = transition_base.dropna(
    subset=[
        signal_column,
        "next_signal",
        temporal_column,
        "next_time"
    ]
).copy()


transitions["transition"] = (
    transitions[signal_column]
    .astype("string")
    + " -> "
    + transitions["next_signal"]
    .astype("string")
)


transitions["transition_lead_time_difference"] = (
    transitions[temporal_column]
    - transitions["next_time"]
)


transition_profile = (
    transitions
    .groupby("transition")
    .agg(
        transition_count=(
            "transition",
            "size"
        ),
        loss_event_count=(
            loss_column,
            "nunique"
        ),
        median_lead_time_difference_seconds=(
            "transition_lead_time_difference",
            "median"
        ),
        mean_lead_time_difference_seconds=(
            "transition_lead_time_difference",
            "mean"
        )
    )
    .reset_index()
)


transition_profile[
    "loss_event_coverage_percent"
] = (
    transition_profile[
        "loss_event_count"
    ]
    / loss_event_count
    * 100
)


transition_profile = (
    transition_profile
    .sort_values(
        [
            "loss_event_count",
            "transition_count"
        ],
        ascending=[
            False,
            False
        ]
    )
    .reset_index(drop=True)
)


transition_profile[
    "transition_rank"
] = (
    np.arange(
        1,
        len(transition_profile) + 1
    )
)


# ----------------------------------------------------------------------
# 34. EARLY WARNING EVENT VALIDATION
# ----------------------------------------------------------------------

print()
print("VALIDATING EARLY-WARNING EVENT COVERAGE")
print("-" * 70)

events_with_first_warning = (
    episode_profile[
        "first_warning_pattern"
    ].notna()
).sum()

events_without_first_warning = (
    loss_event_count
    - events_with_first_warning
)

first_warning_coverage = (
    events_with_first_warning
    / loss_event_count
    * 100
)


# ----------------------------------------------------------------------
# 35. HIGH-CONFIDENCE PATTERN POPULATION
# ----------------------------------------------------------------------

print()
print("IDENTIFYING HIGH-CONFIDENCE WARNING PATTERNS")
print("-" * 70)

high_confidence_patterns = pattern_escalation[
    (
        pattern_escalation[
            "pattern_reliability_score"
        ] >= 0.50
    )
    &
    (
        pattern_escalation[
            "loss_event_coverage_percent"
        ] >= 5
    )
].copy()


print(
    f"High-confidence patterns identified : "
    f"{len(high_confidence_patterns):,}"
)


# ----------------------------------------------------------------------
# 36. ESCALATION PATH PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING DOMINANT ESCALATION PATH PROFILE")
print("-" * 70)

dominant_paths = (
    pattern_loss
    .groupby(
        [
            loss_column,
            "three_signal_path"
        ]
    )
    .size()
    .reset_index(
        name="pattern_occurrence_count"
    )
)

dominant_paths = (
    dominant_paths
    .sort_values(
        [
            loss_column,
            "pattern_occurrence_count"
        ],
        ascending=[
            True,
            False
        ]
    )
    .drop_duplicates(
        subset=[loss_column],
        keep="first"
    )
    .copy()
)

dominant_paths = dominant_paths.rename(
    columns={
        "three_signal_path":
            "dominant_escalation_pattern"
    }
)


# ----------------------------------------------------------------------
# 37. MERGE DOMINANT PATH INTO EPISODE PROFILE
# ----------------------------------------------------------------------

episode_profile = episode_profile.merge(
    dominant_paths[
        [
            loss_column,
            "dominant_escalation_pattern",
            "pattern_occurrence_count"
        ]
    ],
    on=loss_column,
    how="left"
)


# ----------------------------------------------------------------------
# 38. EPISODE ESCALATION CLASSIFICATION
# ----------------------------------------------------------------------

def classify_escalation(depth):

    if pd.isna(depth):
        return "NO_ESCALATION"

    if depth >= 6:
        return "BROAD_MULTI_SIGNAL_ESCALATION"

    if depth >= 4:
        return "MULTI_SIGNAL_ESCALATION"

    if depth >= 2:
        return "LIMITED_ESCALATION"

    return "SINGLE_SIGNAL_WARNING"


episode_profile["escalation_class"] = (
    episode_profile[
        "escalation_depth"
    ].apply(
        classify_escalation
    )
)


# ----------------------------------------------------------------------
# 39. STEP 35 INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING STEP 35 INTEGRITY TESTS")
print("-" * 70)

integrity_rows = []


def add_test(name, passed, details):

    integrity_rows.append(
        {
            "test": name,
            "status": "PASSED" if passed else "FAILED",
            "details": details
        }
    )


add_test(
    "LOSS population valid",
    loss_event_count > 0,
    f"Unique LOSS events = {loss_event_count:,}"
)


add_test(
    "First-warning population valid",
    events_with_first_warning > 0,
    (
        f"LOSS events with first warning = "
        f"{events_with_first_warning:,}"
    )
)


add_test(
    "First-warning coverage valid",
    0 <= first_warning_coverage <= 100,
    (
        f"First-warning coverage = "
        f"{first_warning_coverage:.2f}%"
    )
)


negative_lead_times = (
    episode_profile[
        "first_warning_lead_time_seconds"
    ].dropna() < 0
).sum()


add_test(
    "Negative lead times absent",
    negative_lead_times == 0,
    (
        f"Negative first-warning lead times = "
        f"{negative_lead_times:,}"
    )
)


invalid_pattern_scores = (
    (
        pattern_escalation[
            "pattern_reliability_score"
        ] < 0
    )
    |
    (
        pattern_escalation[
            "pattern_reliability_score"
        ] > 1
    )
).sum()


add_test(
    "Pattern reliability scores valid",
    invalid_pattern_scores == 0,
    (
        "All pattern reliability scores must "
        "remain between 0 and 1"
    )
)


invalid_coverage = (
    (
        pattern_escalation[
            "loss_event_coverage_percent"
        ] < 0
    )
    |
    (
        pattern_escalation[
            "loss_event_coverage_percent"
        ] > 100
    )
).sum()


add_test(
    "Pattern coverage valid",
    invalid_coverage == 0,
    (
        "Pattern LOSS coverage must remain "
        "between 0 and 100 percent"
    )
)


duplicate_ranks = (
    pattern_escalation[
        "escalation_rank"
    ].duplicated().sum()
)


add_test(
    "Pattern ranks unique",
    duplicate_ranks == 0,
    f"Duplicate rank values = {duplicate_ranks}"
)


missing_paths = (
    pattern_escalation[
        "three_signal_path"
    ].isna().sum()
)


add_test(
    "Pattern signal paths valid",
    missing_paths == 0,
    f"Missing three-signal paths = {missing_paths:,}"
)


invalid_signal_scores = (
    (
        signal_escalation[
            "signal_early_warning_score"
        ] < 0
    )
    |
    (
        signal_escalation[
            "signal_early_warning_score"
        ] > 1
    )
).sum()


add_test(
    "Signal early-warning scores valid",
    invalid_signal_scores == 0,
    (
        "All signal early-warning scores "
        "must remain between 0 and 1"
    )
)


add_test(
    "Episode profile complete",
    len(episode_profile) == loss_event_count,
    (
        f"Episode profiles = {len(episode_profile):,}; "
        f"LOSS events = {loss_event_count:,}"
    )
)


integrity = pd.DataFrame(
    integrity_rows
)


print(
    integrity.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 40. CALCULATE FAILURE / WARNING COUNTS
# ----------------------------------------------------------------------

integrity_failures = (
    integrity["status"] == "FAILED"
).sum()

integrity_warnings = (
    integrity["status"] == "WARNING"
).sum()


# ----------------------------------------------------------------------
# 41. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 35 ANALYTICAL DATASETS")
print("-" * 70)

episode_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_episode_profile.csv"
)

pattern_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_patterns.csv"
)

signal_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_signals.csv"
)

transition_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_transitions.csv"
)

tier_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_tiers.csv"
)

first_warning_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_first_warning_by_loss_event.csv"
)

integrity_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_integrity.csv"
)

summary_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_summary.txt"
)


episode_profile.to_csv(
    episode_output,
    index=False
)

pattern_escalation.to_csv(
    pattern_output,
    index=False
)

signal_escalation.to_csv(
    signal_output,
    index=False
)

transition_profile.to_csv(
    transition_output,
    index=False
)

tier_summary.to_csv(
    tier_output,
    index=False
)

first_warning.to_csv(
    first_warning_output,
    index=False
)

integrity.to_csv(
    integrity_output,
    index=False
)


# ----------------------------------------------------------------------
# 42. GENERATE SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR WARNING ESCALATION SUMMARY")
print("-" * 70)

if len(pattern_escalation) > 0:

    top_pattern = pattern_escalation.iloc[0]

else:

    top_pattern = None


if len(signal_escalation) > 0:

    top_signal = signal_escalation.iloc[0]

else:

    top_signal = None


if len(tier_summary) > 0:

    top_tier = tier_summary.iloc[0]

else:

    top_tier = None


summary_lines = []

summary_lines.append(
    "NIST SMART MANUFACTURING TEST BED"
)

summary_lines.append(
    "GFAgie01 PRECURSOR WARNING ESCALATION "
    "& EPISODE VALIDATION ANALYSIS"
)

summary_lines.append(
    "STEP 35"
)

summary_lines.append("")

summary_lines.append(
    f"Precursor records analysed : "
    f"{len(precursor_clean):,}"
)

summary_lines.append(
    f"Sequence records analysed  : "
    f"{len(sequence_clean):,}"
)

summary_lines.append(
    f"Unique LOSS events         : "
    f"{loss_event_count:,}"
)

summary_lines.append(
    f"LOSS events with first warning : "
    f"{events_with_first_warning:,}"
)

summary_lines.append(
    f"First-warning coverage     : "
    f"{first_warning_coverage:.2f}%"
)

summary_lines.append(
    f"Unique warning patterns    : "
    f"{len(pattern_escalation):,}"
)

summary_lines.append(
    f"High-confidence patterns  : "
    f"{len(high_confidence_patterns):,}"
)

if top_pattern is not None:

    summary_lines.append(
        f"Top escalation pattern    : "
        f"{top_pattern['three_signal_path']}"
    )

    summary_lines.append(
        f"Top pattern LOSS coverage : "
        f"{top_pattern['loss_event_coverage_percent']:.2f}%"
    )

    summary_lines.append(
        f"Top pattern median lead   : "
        f"{top_pattern['median_first_warning_lead_seconds']:.3f} seconds"
    )

    summary_lines.append(
        f"Top pattern reliability  : "
        f"{top_pattern['pattern_reliability_score']:.4f}"
    )

if top_signal is not None:

    summary_lines.append(
        f"Top escalation signal    : "
        f"{top_signal[signal_column]}"
    )

    summary_lines.append(
        f"Top signal LOSS coverage : "
        f"{top_signal['loss_event_coverage_percent']:.2f}%"
    )

    summary_lines.append(
        f"Top signal median lead   : "
        f"{top_signal['median_lead_time_seconds']:.3f} seconds"
    )

if len(episode_profile) > 0:

    median_episode_lead = (
        episode_profile[
            "first_warning_lead_time_seconds"
        ].median()
    )

    mean_episode_lead = (
        episode_profile[
            "first_warning_lead_time_seconds"
        ].mean()
    )

    summary_lines.append(
        f"Median first-warning lead : "
        f"{median_episode_lead:.3f} seconds"
    )

    summary_lines.append(
        f"Mean first-warning lead   : "
        f"{mean_episode_lead:.3f} seconds"
    )


summary_lines.append(
    f"Integrity failures        : "
    f"{integrity_failures}"
)

summary_lines.append(
    f"Integrity warnings        : "
    f"{integrity_warnings}"
)

summary_lines.append("")

summary_lines.append(
    "OPERATIONAL WARNING TIER DISTRIBUTION"
)

summary_lines.append(
    tier_summary.to_string(
        index=False
    )
)


with open(
    summary_output,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "\n".join(summary_lines)
    )


# ----------------------------------------------------------------------
# 43. FINAL CONSOLE OUTPUT
# ----------------------------------------------------------------------

print()
print("=" * 70)
print(
    "GFAgie01 PRECURSOR WARNING ESCALATION "
    "ANALYSIS COMPLETE"
)
print("=" * 70)

print(
    f"Precursor records analysed : "
    f"{len(precursor_clean):,}"
)

print(
    f"Sequence records analysed  : "
    f"{len(sequence_clean):,}"
)

print(
    f"Unique LOSS events         : "
    f"{loss_event_count:,}"
)

print(
    f"LOSS events with warning   : "
    f"{events_with_first_warning:,}"
)

print(
    f"First-warning coverage     : "
    f"{first_warning_coverage:.2f}%"
)

print(
    f"Unique warning patterns    : "
    f"{len(pattern_escalation):,}"
)

print(
    f"High-confidence patterns  : "
    f"{len(high_confidence_patterns):,}"
)

if top_pattern is not None:

    print(
        f"Top escalation pattern    : "
        f"{top_pattern['three_signal_path']}"
    )

    print(
        f"Top pattern LOSS coverage : "
        f"{top_pattern['loss_event_coverage_percent']:.2f}%"
    )

    print(
        f"Top pattern median lead   : "
        f"{top_pattern['median_first_warning_lead_seconds']:.3f} seconds"
    )

    print(
        f"Top pattern reliability   : "
        f"{top_pattern['pattern_reliability_score']:.4f}"
    )

if top_signal is not None:

    print(
        f"Top escalation signal     : "
        f"{top_signal[signal_column]}"
    )

if len(episode_profile) > 0:

    print(
        f"Median first-warning lead : "
        f"{median_episode_lead:.3f} seconds"
    )

print(
    f"Integrity failures         : "
    f"{integrity_failures}"
)

print(
    f"Integrity warnings         : "
    f"{integrity_warnings}"
)

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(episode_output)
print(pattern_output)
print(signal_output)
print(transition_output)
print(tier_output)
print(first_warning_output)
print(integrity_output)
print(summary_output)

print("=" * 70)
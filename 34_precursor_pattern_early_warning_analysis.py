import os
import sys
import warnings
import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")

# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR PATTERN EARLY-WARNING RELIABILITY ANALYSIS
# STEP 34
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRECURSOR PATTERN EARLY-WARNING RELIABILITY ANALYSIS")
print("STEP 34")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATH CONFIGURATION
# ----------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

PATTERN_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_pattern_discrimination.csv"
)

SEQUENCE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_analysis.csv"
)

PRECURSOR_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

OUTPUT_PATTERN = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_pattern_early_warning.csv"
)

OUTPUT_SIGNAL = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_early_warning.csv"
)

OUTPUT_WINDOW = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_early_warning_by_window.csv"
)

OUTPUT_INTEGRITY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_early_warning_integrity.csv"
)

OUTPUT_SUMMARY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_early_warning_summary.txt"
)


# ----------------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ----------------------------------------------------------------------

def stop_with_error(message):
    print()
    print("=" * 70)
    print("ERROR")
    print("=" * 70)
    print(message)
    print("=" * 70)
    sys.exit(1)


def find_column(df, candidates, required=True):
    """
    Find the first matching column from a list of candidates.
    Matching is case-insensitive.
    """
    lookup = {str(c).strip().lower(): c for c in df.columns}

    for candidate in candidates:
        key = str(candidate).strip().lower()

        if key in lookup:
            return lookup[key]

    if required:
        stop_with_error(
            "Could not identify required column.\n"
            f"Expected one of: {candidates}\n"
            f"Available columns: {list(df.columns)}"
        )

    return None


def classify_early_warning_score(score):
    if pd.isna(score):
        return "UNCLASSIFIED"

    if score >= 0.80:
        return "VERY HIGH"

    if score >= 0.60:
        return "HIGH"

    if score >= 0.40:
        return "MODERATE"

    if score >= 0.20:
        return "LOW"

    return "VERY LOW"


def classify_lead_time(seconds):
    if pd.isna(seconds):
        return "UNKNOWN"

    if seconds <= 5:
        return "IMMEDIATE"

    if seconds <= 30:
        return "SHORT"

    if seconds <= 60:
        return "MEDIUM"

    if seconds <= 300:
        return "LONG"

    return "VERY LONG"


# ----------------------------------------------------------------------
# 3. VERIFY INPUT DATA
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 33 INPUTS")
print("-" * 70)

required_files = {
    "Pattern discrimination data": PATTERN_FILE,
    "Precursor sequence data": SEQUENCE_FILE,
    "Precursor data": PRECURSOR_FILE
}

for description, path in required_files.items():

    if not os.path.exists(path):
        stop_with_error(
            f"Missing required input:\n{description}\n{path}"
        )

    print(f"Found: {os.path.basename(path)}")


# ----------------------------------------------------------------------
# 4. LOAD PATTERN DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR PATTERN DATA")
print("-" * 70)

patterns = pd.read_csv(PATTERN_FILE)

print(f"Pattern records loaded : {len(patterns):,}")
print("Columns:")
print(", ".join(patterns.columns.astype(str)))


# ----------------------------------------------------------------------
# 5. LOAD SEQUENCE DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR SEQUENCE DATA")
print("-" * 70)

sequence = pd.read_csv(SEQUENCE_FILE)

print(f"Sequence records loaded : {len(sequence):,}")
print("Columns:")
print(", ".join(sequence.columns.astype(str)))


# ----------------------------------------------------------------------
# 6. LOAD RAW PRECURSOR DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR DATA")
print("-" * 70)

precursors = pd.read_csv(PRECURSOR_FILE)

print(f"Precursor records loaded : {len(precursors):,}")
print("Columns:")
print(", ".join(precursors.columns.astype(str)))


# ----------------------------------------------------------------------
# 7. IDENTIFY ANALYTICAL COLUMNS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING ANALYTICAL COLUMNS")
print("-" * 70)

pattern_column = find_column(
    patterns,
    [
        "three_signal_path",
        "pattern",
        "signal_pattern"
    ]
)

pattern_rank_column = find_column(
    patterns,
    [
        "pattern_rank",
        "rank"
    ],
    required=False
)

pattern_score_column = find_column(
    patterns,
    [
        "pattern_discrimination_score",
        "discrimination_score"
    ],
    required=False
)

pattern_count_column = find_column(
    patterns,
    [
        "loss_event_count",
        "loss_events"
    ],
    required=False
)

pattern_share_column = find_column(
    patterns,
    [
        "loss_event_share_percent",
        "loss_event_share"
    ],
    required=False
)

sequence_loss_column = find_column(
    sequence,
    [
        "loss_event_id",
        "availability_loss_event_id"
    ]
)

sequence_signal_column = find_column(
    sequence,
    [
        "signal",
        "signal_name"
    ]
)

sequence_time_column = find_column(
    sequence,
    [
        "seconds_before_loss",
        "seconds_to_loss",
        "time_before_loss"
    ]
)

sequence_position_column = find_column(
    sequence,
    [
        "sequence_position",
        "position"
    ],
    required=False
)

sequence_length_column = find_column(
    sequence,
    [
        "sequence_length",
        "length"
    ],
    required=False
)

sequence_window_column = find_column(
    sequence,
    [
        "precursor_window_seconds",
        "window_seconds"
    ],
    required=False
)

precursor_loss_column = find_column(
    precursors,
    [
        "loss_event_id",
        "availability_loss_event_id"
    ]
)

precursor_signal_column = find_column(
    precursors,
    [
        "signal",
        "signal_name"
    ]
)

precursor_time_column = find_column(
    precursors,
    [
        "seconds_before_loss",
        "seconds_to_loss",
        "time_before_loss"
    ]
)

precursor_window_column = find_column(
    precursors,
    [
        "precursor_window_seconds",
        "window_seconds"
    ]
)

print(f"Pattern column             : {pattern_column}")
print(f"LOSS identifier             : {sequence_loss_column}")
print(f"Sequence signal column     : {sequence_signal_column}")
print(f"Temporal column             : {sequence_time_column}")
print(f"Window column               : {precursor_window_column}")


# ----------------------------------------------------------------------
# 8. NORMALISE DATA TYPES
# ----------------------------------------------------------------------

print()
print("NORMALISING ANALYTICAL DATA TYPES")
print("-" * 70)

sequence[sequence_time_column] = pd.to_numeric(
    sequence[sequence_time_column],
    errors="coerce"
)

precursors[precursor_time_column] = pd.to_numeric(
    precursors[precursor_time_column],
    errors="coerce"
)

precursors[precursor_window_column] = pd.to_numeric(
    precursors[precursor_window_column],
    errors="coerce"
)

if sequence_position_column is not None:
    sequence[sequence_position_column] = pd.to_numeric(
        sequence[sequence_position_column],
        errors="coerce"
    )

if sequence_length_column is not None:
    sequence[sequence_length_column] = pd.to_numeric(
        sequence[sequence_length_column],
        errors="coerce"
    )


# ----------------------------------------------------------------------
# 9. DATA QUALITY CHECKS
# ----------------------------------------------------------------------

print()
print("RUNNING DATA QUALITY CHECKS")
print("-" * 70)

missing_sequence_loss = sequence[sequence_loss_column].isna().sum()
missing_sequence_signal = sequence[sequence_signal_column].isna().sum()
missing_sequence_time = sequence[sequence_time_column].isna().sum()

missing_precursor_loss = precursors[precursor_loss_column].isna().sum()
missing_precursor_signal = precursors[precursor_signal_column].isna().sum()
missing_precursor_time = precursors[precursor_time_column].isna().sum()
missing_precursor_window = precursors[precursor_window_column].isna().sum()

print(
    f"Sequence missing LOSS identifiers : "
    f"{missing_sequence_loss:,}"
)

print(
    f"Sequence missing signals          : "
    f"{missing_sequence_signal:,}"
)

print(
    f"Sequence missing temporal values  : "
    f"{missing_sequence_time:,}"
)

print(
    f"Precursor missing LOSS identifiers: "
    f"{missing_precursor_loss:,}"
)

print(
    f"Precursor missing signals         : "
    f"{missing_precursor_signal:,}"
)

print(
    f"Precursor missing temporal values : "
    f"{missing_precursor_time:,}"
)

print(
    f"Precursor missing window values   : "
    f"{missing_precursor_window:,}"
)


# ----------------------------------------------------------------------
# 10. REMOVE INVALID ANALYTICAL RECORDS
# ----------------------------------------------------------------------

sequence_clean = sequence.loc[
    sequence[sequence_loss_column].notna()
    &
    sequence[sequence_signal_column].notna()
    &
    sequence[sequence_time_column].notna()
].copy()

precursors_clean = precursors.loc[
    precursors[precursor_loss_column].notna()
    &
    precursors[precursor_signal_column].notna()
    &
    precursors[precursor_time_column].notna()
    &
    precursors[precursor_window_column].notna()
].copy()


# ----------------------------------------------------------------------
# 11. BUILD LOSS EVENT POPULATION
# ----------------------------------------------------------------------

print()
print("BUILDING LOSS EVENT POPULATION")
print("-" * 70)

loss_events = set(
    sequence_clean[sequence_loss_column].astype(str).unique()
)

precursors_clean["_loss_id"] = (
    precursors_clean[precursor_loss_column].astype(str)
)

sequence_clean["_loss_id"] = (
    sequence_clean[sequence_loss_column].astype(str)
)

print(
    f"Unique LOSS events represented : "
    f"{len(loss_events):,}"
)


# ----------------------------------------------------------------------
# 12. CONSTRUCT THREE-SIGNAL SEQUENCES
# ----------------------------------------------------------------------

print()
print("CONSTRUCTING OBSERVED THREE-SIGNAL SEQUENCES")
print("-" * 70)

sequence_work = sequence_clean.copy()

sequence_work["_signal"] = (
    sequence_work[sequence_signal_column]
    .astype(str)
    .str.strip()
)

sequence_work["_time"] = pd.to_numeric(
    sequence_work[sequence_time_column],
    errors="coerce"
)

# Sort chronologically relative to LOSS.
# Larger seconds_before_loss occurs earlier.
sequence_work = sequence_work.sort_values(
    [
        "_loss_id",
        "_time"
    ],
    ascending=[
        True,
        False
    ]
)

# Keep only valid temporal observations.
sequence_work = sequence_work.loc[
    sequence_work["_time"].notna()
].copy()


# ----------------------------------------------------------------------
# 13. BUILD THREE-SIGNAL PATTERN PER LOSS EVENT
# ----------------------------------------------------------------------

pattern_rows = []

for loss_id, group in sequence_work.groupby("_loss_id", sort=False):

    signals = group["_signal"].tolist()

    times = group["_time"].tolist()

    if len(signals) < 3:
        continue

    # Build every observed consecutive three-signal sequence.
    for i in range(len(signals) - 2):

        signal_path = (
            f"{signals[i]} -> "
            f"{signals[i + 1]} -> "
            f"{signals[i + 2]}"
        )

        pattern_rows.append(
            {
                "loss_event_id": loss_id,
                "three_signal_path": signal_path,
                "pattern_start_seconds_before_loss": times[i],
                "pattern_middle_seconds_before_loss": times[i + 1],
                "pattern_end_seconds_before_loss": times[i + 2],
                "pattern_lead_time_seconds": times[i + 2]
            }
        )


observed_patterns = pd.DataFrame(pattern_rows)

if observed_patterns.empty:
    stop_with_error(
        "No valid three-signal precursor patterns could be constructed."
    )

print(
    f"Observed three-signal pattern records : "
    f"{len(observed_patterns):,}"
)

print(
    f"LOSS events containing patterns       : "
    f"{observed_patterns['loss_event_id'].nunique():,}"
)


# ----------------------------------------------------------------------
# 14. REMOVE DUPLICATE PATTERN OCCURRENCES WITHIN LOSS EVENT
# ----------------------------------------------------------------------

print()
print("DEDUPLICATING PATTERN OCCURRENCES")
print("-" * 70)

pattern_event_level = (
    observed_patterns
    .sort_values(
        [
            "three_signal_path",
            "loss_event_id",
            "pattern_lead_time_seconds"
        ],
        ascending=[
            True,
            True,
            False
        ]
    )
    .drop_duplicates(
        subset=[
            "three_signal_path",
            "loss_event_id"
        ],
        keep="first"
    )
    .copy()
)

print(
    f"Unique pattern / LOSS combinations : "
    f"{len(pattern_event_level):,}"
)


# ----------------------------------------------------------------------
# 15. BUILD PATTERN RELIABILITY PROFILE
# ----------------------------------------------------------------------

print()
print("CALCULATING PATTERN EARLY-WARNING RELIABILITY")
print("-" * 70)

total_loss_events = len(loss_events)

pattern_profile = (
    pattern_event_level
    .groupby("three_signal_path")
    .agg(
        loss_event_count=(
            "loss_event_id",
            "nunique"
        ),
        mean_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "mean"
        ),
        median_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "median"
        ),
        std_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "std"
        ),
        minimum_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "min"
        ),
        maximum_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "max"
        )
    )
    .reset_index()
)


pattern_profile[
    "loss_event_coverage_percent"
] = (
    pattern_profile["loss_event_count"]
    / total_loss_events
    * 100
)


# ----------------------------------------------------------------------
# 16. CALCULATE LEAD-TIME CONSISTENCY
# ----------------------------------------------------------------------

pattern_profile[
    "lead_time_consistency_percent"
] = np.where(
    pattern_profile["mean_lead_time_seconds"] > 0,
    (
        1
        -
        (
            pattern_profile["std_lead_time_seconds"]
            /
            pattern_profile["mean_lead_time_seconds"]
        )
    )
    * 100,
    0
)

pattern_profile[
    "lead_time_consistency_percent"
] = (
    pattern_profile[
        "lead_time_consistency_percent"
    ]
    .clip(
        lower=0,
        upper=100
    )
)


# ----------------------------------------------------------------------
# 17. EARLY-WARNING WINDOWS
# ----------------------------------------------------------------------

print()
print("CALCULATING EARLY-WARNING WINDOW PERFORMANCE")
print("-" * 70)

warning_windows = [
    1,
    5,
    10,
    30,
    60,
    300
]

window_rows = []

for window in warning_windows:

    subset = precursors_clean.loc[
        precursors_clean[precursor_window_column] <= window
    ].copy()

    event_count = subset[
        precursor_loss_column
    ].astype(str).nunique()

    signal_count = subset[
        precursor_signal_column
    ].astype(str).nunique()

    event_coverage = (
        event_count
        /
        total_loss_events
        *
        100
    )

    mean_lead = subset[
        precursor_time_column
    ].mean()

    median_lead = subset[
        precursor_time_column
    ].median()

    window_rows.append(
        {
            "warning_window_seconds": window,
            "precursor_event_count": len(subset),
            "unique_signals": signal_count,
            "loss_events_with_precursors": event_count,
            "loss_event_coverage_percent": event_coverage,
            "mean_seconds_before_loss": mean_lead,
            "median_seconds_before_loss": median_lead
        }
    )


window_profile = pd.DataFrame(window_rows)


# ----------------------------------------------------------------------
# 18. CALCULATE PATTERN COVERAGE BY WARNING WINDOW
# ----------------------------------------------------------------------

print()
print("CALCULATING PATTERN EARLY-WARNING COVERAGE")
print("-" * 70)

for window in warning_windows:

    column_name = (
        f"coverage_within_{window}s_percent"
    )

    pattern_event_window = (
        pattern_event_level
        .groupby("three_signal_path")
        .apply(
            lambda g: (
                g[
                    "pattern_lead_time_seconds"
                ]
                <= window
            ).sum()
        )
        .reset_index(
            name="event_count"
        )
    )

    pattern_event_window[
        column_name
    ] = (
        pattern_event_window[
            "event_count"
        ]
        /
        total_loss_events
        *
        100
    )

    pattern_profile = pattern_profile.merge(
        pattern_event_window[
            [
                "three_signal_path",
                column_name
            ]
        ],
        on="three_signal_path",
        how="left"
    )


# ----------------------------------------------------------------------
# 19. BUILD EARLY-WARNING SCORE
# ----------------------------------------------------------------------

print()
print("CALCULATING EARLY-WARNING RELIABILITY SCORE")
print("-" * 70)

# Coverage component:
coverage_component = (
    pattern_profile[
        "loss_event_coverage_percent"
    ]
    / 100
)

# Early-warning component:
# Prefer patterns that appear earlier before LOSS.
median_max = (
    pattern_profile[
        "median_lead_time_seconds"
    ].max()
)

if pd.isna(median_max) or median_max <= 0:
    median_max = 1

lead_component = (
    pattern_profile[
        "median_lead_time_seconds"
    ]
    / median_max
).clip(
    upper=1
)

# Consistency component:
consistency_component = (
    pattern_profile[
        "lead_time_consistency_percent"
    ]
    / 100
)

# Combine:
pattern_profile[
    "early_warning_reliability_score"
] = (
    coverage_component * 0.50
    +
    lead_component * 0.25
    +
    consistency_component * 0.25
)


pattern_profile[
    "early_warning_strength"
] = pattern_profile[
    "early_warning_reliability_score"
].apply(
    classify_early_warning_score
)


pattern_profile[
    "lead_time_category"
] = pattern_profile[
    "median_lead_time_seconds"
].apply(
    classify_lead_time
)


# ----------------------------------------------------------------------
# 20. RANK PATTERNS
# ----------------------------------------------------------------------

pattern_profile = pattern_profile.sort_values(
    [
        "early_warning_reliability_score",
        "loss_event_coverage_percent",
        "median_lead_time_seconds"
    ],
    ascending=[
        False,
        False,
        False
    ]
).reset_index(drop=True)

pattern_profile[
    "early_warning_rank"
] = (
    pattern_profile.index
    + 1
)


# ----------------------------------------------------------------------
# 21. BUILD SIGNAL-LEVEL EARLY-WARNING PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING SIGNAL-LEVEL EARLY-WARNING PROFILE")
print("-" * 70)

signal_profile = (
    precursors_clean
    .groupby(
        precursor_signal_column
    )
    .agg(
        precursor_event_count=(
            precursor_signal_column,
            "size"
        ),
        loss_event_count=(
            precursor_loss_column,
            "nunique"
        ),
        median_seconds_before_loss=(
            precursor_time_column,
            "median"
        ),
        mean_seconds_before_loss=(
            precursor_time_column,
            "mean"
        ),
        minimum_seconds_before_loss=(
            precursor_time_column,
            "min"
        ),
        maximum_seconds_before_loss=(
            precursor_time_column,
            "max"
        )
    )
    .reset_index()
)

signal_profile = signal_profile.rename(
    columns={
        precursor_signal_column: "signal"
    }
)

signal_profile[
    "loss_event_coverage_percent"
] = (
    signal_profile[
        "loss_event_count"
    ]
    /
    total_loss_events
    *
    100
)


# ----------------------------------------------------------------------
# 22. SIGNAL EARLY-WARNING SCORE
# ----------------------------------------------------------------------

signal_median_max = (
    signal_profile[
        "median_seconds_before_loss"
    ].max()
)

if pd.isna(signal_median_max) or signal_median_max <= 0:
    signal_median_max = 1

signal_profile[
    "lead_time_score"
] = (
    signal_profile[
        "median_seconds_before_loss"
    ]
    /
    signal_median_max
).clip(
    upper=1
)

signal_profile[
    "coverage_score"
] = (
    signal_profile[
        "loss_event_coverage_percent"
    ]
    / 100
)

signal_profile[
    "early_warning_score"
] = (
    signal_profile[
        "coverage_score"
    ] * 0.60
    +
    signal_profile[
        "lead_time_score"
    ] * 0.40
)

signal_profile[
    "early_warning_strength"
] = signal_profile[
    "early_warning_score"
].apply(
    classify_early_warning_score
)

signal_profile = signal_profile.sort_values(
    [
        "early_warning_score",
        "loss_event_coverage_percent"
    ],
    ascending=[
        False,
        False
    ]
).reset_index(drop=True)

signal_profile[
    "early_warning_rank"
] = (
    signal_profile.index
    + 1
)


# ----------------------------------------------------------------------
# 23. DISPLAY TOP PATTERNS
# ----------------------------------------------------------------------

print()
print("TOP EARLY-WARNING PRECURSOR PATTERNS")
print("-" * 70)

display_columns = [
    "early_warning_rank",
    "three_signal_path",
    "loss_event_count",
    "loss_event_coverage_percent",
    "median_lead_time_seconds",
    "mean_lead_time_seconds",
    "lead_time_consistency_percent",
    "early_warning_reliability_score",
    "early_warning_strength"
]

print(
    pattern_profile[
        display_columns
    ]
    .head(20)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 24. DISPLAY TOP SIGNALS
# ----------------------------------------------------------------------

print()
print("TOP EARLY-WARNING PRECURSOR SIGNALS")
print("-" * 70)

signal_display_columns = [
    "early_warning_rank",
    "signal",
    "loss_event_coverage_percent",
    "precursor_event_count",
    "median_seconds_before_loss",
    "mean_seconds_before_loss",
    "early_warning_score",
    "early_warning_strength"
]

print(
    signal_profile[
        signal_display_columns
    ]
    .head(20)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 25. DISPLAY WINDOW PERFORMANCE
# ----------------------------------------------------------------------

print()
print("EARLY-WARNING WINDOW PERFORMANCE")
print("-" * 70)

print(
    window_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 26. INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING STEP 34 INTEGRITY TESTS")
print("-" * 70)

integrity_rows = []


def add_test(test, status, details):
    integrity_rows.append(
        {
            "test": test,
            "status": status,
            "details": details
        }
    )


# Test 1
add_test(
    "Pattern data available",
    "PASSED" if not pattern_profile.empty else "FAILED",
    f"Patterns analysed = {len(pattern_profile):,}"
)


# Test 2
add_test(
    "LOSS population valid",
    (
        "PASSED"
        if total_loss_events > 0
        else "FAILED"
    ),
    f"Unique LOSS events = {total_loss_events:,}"
)


# Test 3
coverage_invalid = (
    (
        pattern_profile[
            "loss_event_coverage_percent"
        ]
        < 0
    )
    |
    (
        pattern_profile[
            "loss_event_coverage_percent"
        ]
        > 100
    )
).sum()

add_test(
    "Pattern coverage valid",
    (
        "PASSED"
        if coverage_invalid == 0
        else "FAILED"
    ),
    (
        "All pattern coverage percentages "
        "must remain between 0 and 100"
    )
)


# Test 4
score_invalid = (
    (
        pattern_profile[
            "early_warning_reliability_score"
        ]
        < 0
    )
    |
    (
        pattern_profile[
            "early_warning_reliability_score"
        ]
        > 1
    )
).sum()

add_test(
    "Early-warning scores valid",
    (
        "PASSED"
        if score_invalid == 0
        else "FAILED"
    ),
    (
        "All early-warning reliability scores "
        "must be between 0 and 1"
    )
)


# Test 5
lead_invalid = (
    pattern_profile[
        "median_lead_time_seconds"
    ] < 0
).sum()

add_test(
    "Lead times valid",
    (
        "PASSED"
        if lead_invalid == 0
        else "FAILED"
    ),
    (
        "Negative median precursor lead times "
        f"= {lead_invalid:,}"
    )
)


# Test 6
rank_invalid = (
    pattern_profile[
        "early_warning_rank"
    ].duplicated()
).sum()

add_test(
    "Pattern ranks unique",
    (
        "PASSED"
        if rank_invalid == 0
        else "FAILED"
    ),
    (
        f"Duplicate rank values = "
        f"{rank_invalid:,}"
    )
)


# Test 7
window_coverage_invalid = (
    (
        window_profile[
            "loss_event_coverage_percent"
        ]
        < 0
    )
    |
    (
        window_profile[
            "loss_event_coverage_percent"
        ]
        > 100
    )
).sum()

add_test(
    "Window coverage valid",
    (
        "PASSED"
        if window_coverage_invalid == 0
        else "FAILED"
    ),
    (
        "Window LOSS coverage remains "
        "between 0 and 100 percent"
    )
)


# Test 8
temporal_missing = (
    precursors_clean[
        precursor_time_column
    ].isna().sum()
)

add_test(
    "Temporal analytical field complete",
    (
        "PASSED"
        if temporal_missing == 0
        else "FAILED"
    ),
    (
        f"Missing seconds_before_loss values = "
        f"{temporal_missing:,}"
    )
)


# Test 9
pattern_signal_integrity = (
    pattern_event_level[
        "three_signal_path"
    ].isna().sum()
)

add_test(
    "Pattern signal paths valid",
    (
        "PASSED"
        if pattern_signal_integrity == 0
        else "FAILED"
    ),
    (
        f"Missing three-signal paths = "
        f"{pattern_signal_integrity:,}"
    )
)


# Test 10
window_count = len(window_profile)

add_test(
    "Expected warning windows represented",
    (
        "PASSED"
        if window_count == len(warning_windows)
        else "FAILED"
    ),
    (
        f"Windows represented = {window_count}; "
        f"expected = {len(warning_windows)}"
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
# 27. SAVE ANALYTICAL DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 34 ANALYTICAL DATASETS")
print("-" * 70)

pattern_profile.to_csv(
    OUTPUT_PATTERN,
    index=False
)

signal_profile.to_csv(
    OUTPUT_SIGNAL,
    index=False
)

window_profile.to_csv(
    OUTPUT_WINDOW,
    index=False
)

integrity.to_csv(
    OUTPUT_INTEGRITY,
    index=False
)


# ----------------------------------------------------------------------
# 28. GENERATE SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR EARLY-WARNING SUMMARY")
print("-" * 70)

top_pattern = (
    pattern_profile.iloc[0]
    if not pattern_profile.empty
    else None
)

top_signal = (
    signal_profile.iloc[0]
    if not signal_profile.empty
    else None
)

best_window = (
    window_profile.sort_values(
        [
            "loss_event_coverage_percent",
            "median_seconds_before_loss"
        ],
        ascending=[
            False,
            True
        ]
    ).iloc[0]
)

integrity_failures = (
    integrity[
        integrity["status"] == "FAILED"
    ].shape[0]
)

integrity_warnings = (
    integrity[
        integrity["status"] == "WARNING"
    ].shape[0]
)


summary_lines = [
    "NIST SMART MANUFACTURING TEST BED",
    "GFAgie01 PRECURSOR PATTERN EARLY-WARNING RELIABILITY ANALYSIS",
    "STEP 34",
    "",
    f"Precursor records analysed : {len(precursors_clean):,}",
    f"Sequence records analysed  : {len(sequence_clean):,}",
    f"Unique LOSS events         : {total_loss_events:,}",
    f"Unique precursor patterns  : {len(pattern_profile):,}",
    f"Unique precursor signals   : {len(signal_profile):,}",
    "",
    "TOP EARLY-WARNING PATTERN",
    f"Pattern                    : {top_pattern['three_signal_path']}",
    f"LOSS coverage              : {top_pattern['loss_event_coverage_percent']:.2f}%",
    f"Median lead time           : {top_pattern['median_lead_time_seconds']:.3f} seconds",
    f"Mean lead time             : {top_pattern['mean_lead_time_seconds']:.3f} seconds",
    f"Lead-time consistency      : {top_pattern['lead_time_consistency_percent']:.2f}%",
    f"Early-warning score        : {top_pattern['early_warning_reliability_score']:.4f}",
    f"Early-warning strength     : {top_pattern['early_warning_strength']}",
    "",
    "TOP EARLY-WARNING SIGNAL",
    f"Signal                     : {top_signal['signal']}",
    f"LOSS coverage              : {top_signal['loss_event_coverage_percent']:.2f}%",
    f"Median lead time           : {top_signal['median_seconds_before_loss']:.3f} seconds",
    f"Early-warning score        : {top_signal['early_warning_score']:.4f}",
    f"Early-warning strength     : {top_signal['early_warning_strength']}",
    "",
    "BEST WARNING WINDOW",
    f"Window                     : {best_window['warning_window_seconds']} seconds",
    f"LOSS coverage              : {best_window['loss_event_coverage_percent']:.2f}%",
    f"Median lead time           : {best_window['median_seconds_before_loss']:.3f} seconds",
    "",
    f"Integrity failures         : {integrity_failures}",
    f"Integrity warnings         : {integrity_warnings}",
]


with open(
    OUTPUT_SUMMARY,
    "w",
    encoding="utf-8"
) as f:

    f.write(
        "\n".join(summary_lines)
    )


# ----------------------------------------------------------------------
# 29. FINAL CONSOLE SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print(
    "GFAgie01 PRECURSOR PATTERN EARLY-WARNING "
    "RELIABILITY ANALYSIS COMPLETE"
)
print("=" * 70)

print(
    f"Precursor records analysed : "
    f"{len(precursors_clean):,}"
)

print(
    f"Sequence records analysed  : "
    f"{len(sequence_clean):,}"
)

print(
    f"Unique LOSS events         : "
    f"{total_loss_events:,}"
)

print(
    f"Unique precursor patterns  : "
    f"{len(pattern_profile):,}"
)

print(
    f"Unique precursor signals   : "
    f"{len(signal_profile):,}"
)

print(
    f"Top early-warning pattern  : "
    f"{top_pattern['three_signal_path']}"
)

print(
    f"Top pattern LOSS coverage  : "
    f"{top_pattern['loss_event_coverage_percent']:.2f}%"
)

print(
    f"Top pattern median lead    : "
    f"{top_pattern['median_lead_time_seconds']:.3f} seconds"
)

print(
    f"Top early-warning signal   : "
    f"{top_signal['signal']}"
)

print(
    f"Best warning window        : "
    f"{best_window['warning_window_seconds']} seconds"
)

print(
    f"Best window LOSS coverage  : "
    f"{best_window['loss_event_coverage_percent']:.2f}%"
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

print(OUTPUT_PATTERN)
print(OUTPUT_SIGNAL)
print(OUTPUT_WINDOW)
print(OUTPUT_INTEGRITY)
print(OUTPUT_SUMMARY)

print("=" * 70)
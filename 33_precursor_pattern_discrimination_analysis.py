import os
import sys
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR PATTERN DISCRIMINATION ANALYSIS
# STEP 33
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRECURSOR PATTERN DISCRIMINATION ANALYSIS")
print("STEP 33")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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

TRANSITION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_transitions.csv"
)


# ----------------------------------------------------------------------
# 2. OUTPUT FILES
# ----------------------------------------------------------------------

SIGNAL_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_discrimination_by_signal.csv"
)

WINDOW_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_discrimination_by_window.csv"
)

PATTERN_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_pattern_discrimination.csv"
)

INTEGRITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_discrimination_integrity.csv"
)

SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_discrimination_summary.txt"
)


# ----------------------------------------------------------------------
# 3. VERIFY INPUT DATA
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 30 / STEP 32 INPUTS")
print("-" * 70)

required_files = [
    PRECURSOR_FILE,
    SEQUENCE_FILE,
    TRANSITION_FILE
]

for file_path in required_files:

    if not os.path.exists(file_path):

        print("ERROR: Required file not found:")
        print(file_path)

        sys.exit(1)

    print(
        f"Found: {os.path.basename(file_path)}"
    )


# ----------------------------------------------------------------------
# 4. LOAD PRECURSOR DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR DATA")
print("-" * 70)

precursors = pd.read_csv(
    PRECURSOR_FILE,
    low_memory=False
)

print(
    f"Precursor records loaded : "
    f"{len(precursors):,}"
)

print("Columns:")
print(
    ", ".join(precursors.columns)
)


# ----------------------------------------------------------------------
# 5. LOAD SEQUENCE DATA
# ----------------------------------------------------------------------

print()
print("LOADING PRECURSOR SEQUENCE DATA")
print("-" * 70)

sequences = pd.read_csv(
    SEQUENCE_FILE,
    low_memory=False
)

print(
    f"Sequence records loaded  : "
    f"{len(sequences):,}"
)

print("Columns:")
print(
    ", ".join(sequences.columns)
)


# ----------------------------------------------------------------------
# 6. NORMALISE PRECURSOR TIMESTAMPS
# ----------------------------------------------------------------------

print()
print("NORMALISING PRECURSOR TIMESTAMPS")
print("-" * 70)


# Event timestamp

if "event_timestamp" in precursors.columns:

    precursors["event_timestamp"] = pd.to_datetime(
        precursors["event_timestamp"],
        errors="coerce"
    )

    invalid_precursor_timestamps = (
        precursors["event_timestamp"]
        .isna()
        .sum()
    )

else:

    invalid_precursor_timestamps = 0


# LOSS timestamp

if "loss_timestamp" in precursors.columns:

    precursors["loss_timestamp"] = pd.to_datetime(
        precursors["loss_timestamp"],
        errors="coerce"
    )


print(
    f"Invalid precursor timestamps : "
    f"{invalid_precursor_timestamps:,}"
)


# ----------------------------------------------------------------------
# 7. IDENTIFY CORE COLUMNS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING ANALYTICAL COLUMNS")
print("-" * 70)

required_columns = [
    "signal",
    "loss_event_id",
    "precursor_window_seconds",
    "seconds_before_loss"
]

missing_columns = [
    col
    for col in required_columns
    if col not in precursors.columns
]

if missing_columns:

    print("ERROR")
    print("-" * 70)

    print("Missing required columns:")

    print(
        ", ".join(missing_columns)
    )

    sys.exit(1)


print("Signal column       : signal")
print("LOSS identifier     : loss_event_id")
print("Window column       : precursor_window_seconds")
print("Temporal column     : seconds_before_loss")


# ----------------------------------------------------------------------
# 8. BASIC DATA QUALITY
# ----------------------------------------------------------------------

print()
print("RUNNING DATA QUALITY CHECKS")
print("-" * 70)

missing_signal = (
    precursors["signal"]
    .isna()
    .sum()
)

missing_loss = (
    precursors["loss_event_id"]
    .isna()
    .sum()
)

missing_window = (
    precursors["precursor_window_seconds"]
    .isna()
    .sum()
)

missing_seconds = (
    precursors["seconds_before_loss"]
    .isna()
    .sum()
)


print(
    f"Missing signal values       : "
    f"{missing_signal:,}"
)

print(
    f"Missing LOSS identifiers    : "
    f"{missing_loss:,}"
)

print(
    f"Missing window values       : "
    f"{missing_window:,}"
)

print(
    f"Missing temporal values     : "
    f"{missing_seconds:,}"
)


# ----------------------------------------------------------------------
# 9. EXCLUDE AVAILABILITY SIGNAL
# ----------------------------------------------------------------------

print()
print("EXCLUDING TARGET AVAILABILITY SIGNAL")
print("-" * 70)

before_count = len(precursors)

precursors = precursors[
    precursors["signal"]
    .astype(str)
    .str.lower()
    != "avail"
].copy()

excluded_avail = (
    before_count -
    len(precursors)
)

print(
    f"Availability records excluded : "
    f"{excluded_avail:,}"
)


# ----------------------------------------------------------------------
# 10. BUILD LOSS EVENT POPULATION
# ----------------------------------------------------------------------

print()
print("BUILDING LOSS EVENT POPULATION")
print("-" * 70)

loss_events = (
    precursors["loss_event_id"]
    .dropna()
    .unique()
)

total_loss_events = len(loss_events)

print(
    f"Unique LOSS events represented : "
    f"{total_loss_events:,}"
)


# ----------------------------------------------------------------------
# 11. SIGNAL-LEVEL DISCRIMINATION
# ----------------------------------------------------------------------
#
# A signal appearing frequently before LOSS is not automatically
# discriminative.
#
# We therefore measure:
#
#   1. precursor event count
#   2. LOSS event coverage
#   3. events per represented LOSS
#   4. temporal proximity
#   5. concentration across precursor windows
#
# ----------------------------------------------------------------------

print()
print("CALCULATING SIGNAL-LEVEL DISCRIMINATION")
print("-" * 70)

signal_groups = []

for signal, group in precursors.groupby("signal"):

    represented_losses = (
        group["loss_event_id"]
        .nunique()
    )

    loss_coverage = (
        represented_losses
        / total_loss_events
        * 100
    )

    event_count = len(group)

    events_per_loss = (
        event_count
        / represented_losses
    )

    median_seconds = (
        group["seconds_before_loss"]
        .median()
    )

    mean_seconds = (
        group["seconds_before_loss"]
        .mean()
    )

    windows_present = (
        group["precursor_window_seconds"]
        .nunique()
    )

    signal_groups.append({

        "signal":
            signal,

        "precursor_event_count":
            event_count,

        "loss_events_represented":
            represented_losses,

        "loss_event_coverage_percent":
            loss_coverage,

        "events_per_represented_loss":
            events_per_loss,

        "mean_seconds_before_loss":
            mean_seconds,

        "median_seconds_before_loss":
            median_seconds,

        "precursor_windows_present":
            windows_present
    })


signal_df = pd.DataFrame(
    signal_groups
)


# ----------------------------------------------------------------------
# 12. NORMALISE DISCRIMINATION COMPONENTS
# ----------------------------------------------------------------------

def minmax(series):

    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:

        return pd.Series(
            np.ones(len(series)),
            index=series.index
        )

    return (
        (series - minimum)
        /
        (maximum - minimum)
    )


# Coverage score

signal_df["coverage_score"] = minmax(
    signal_df[
        "loss_event_coverage_percent"
    ]
)


# Event-density score

signal_df["event_density_score"] = minmax(
    np.log1p(
        signal_df[
            "events_per_represented_loss"
        ]
    )
)


# ----------------------------------------------------------------------
# TEMPORAL PROXIMITY
# ----------------------------------------------------------------------
#
# Lower median seconds before LOSS means greater temporal proximity.
#
# We therefore invert the time measure before normalising it.
#
# ----------------------------------------------------------------------

signal_df[
    "temporal_proximity_score"
] = (

    1

    /

    (
        1
        +
        signal_df[
            "median_seconds_before_loss"
        ]
    )
)


signal_df[
    "temporal_proximity_score"
] = minmax(
    signal_df[
        "temporal_proximity_score"
    ]
)


# ----------------------------------------------------------------------
# 13. COMPOSITE DISCRIMINATION SCORE
# ----------------------------------------------------------------------

signal_df[
    "discrimination_score"
] = (

    0.50
    *
    signal_df[
        "coverage_score"
    ]

    +

    0.25
    *
    signal_df[
        "event_density_score"
    ]

    +

    0.25
    *
    signal_df[
        "temporal_proximity_score"
    ]
)


# ----------------------------------------------------------------------
# 14. DISCRIMINATION RANK
# ----------------------------------------------------------------------
#
# Dense ranking deliberately permits tied ranks.
#
# This is important because identical analytical scores represent
# genuine ties rather than data-quality failures.
#
# ----------------------------------------------------------------------

signal_df[
    "discrimination_rank"
] = (

    signal_df[
        "discrimination_score"
    ]

    .rank(
        ascending=False,
        method="dense"
    )

    .astype(int)
)


# ----------------------------------------------------------------------
# 15. CLASSIFY DISCRIMINATION STRENGTH
# ----------------------------------------------------------------------

def classify_strength(score):

    if score >= 0.75:

        return "HIGH"

    elif score >= 0.50:

        return "MODERATE"

    elif score >= 0.25:

        return "LOW"

    return "VERY LOW"


signal_df[
    "discrimination_strength"
] = (

    signal_df[
        "discrimination_score"
    ]

    .apply(
        classify_strength
    )
)


# Sort by score rather than rank alone so tied ranks remain together.

signal_df = signal_df.sort_values(
    [
        "discrimination_score",
        "loss_event_coverage_percent"
    ],
    ascending=[
        False,
        False
    ]
).reset_index(
    drop=True
)


# ----------------------------------------------------------------------
# 16. IDENTIFY TIED RANKS
# ----------------------------------------------------------------------

rank_counts = (
    signal_df[
        "discrimination_rank"
    ]
    .value_counts()
)

tied_rank_groups = (
    rank_counts[
        rank_counts > 1
    ]
)

number_of_tied_rank_groups = (
    len(tied_rank_groups)
)


# ----------------------------------------------------------------------
# 17. DISPLAY SIGNAL RESULTS
# ----------------------------------------------------------------------

print()
print("TOP DISCRIMINATIVE PRECURSOR SIGNALS")
print("-" * 70)

display_columns = [

    "signal",

    "discrimination_rank",

    "discrimination_score",

    "loss_event_coverage_percent",

    "precursor_event_count",

    "median_seconds_before_loss",

    "discrimination_strength"
]


print(
    signal_df[
        display_columns
    ]
    .head(20)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 18. WINDOW-LEVEL DISCRIMINATION
# ----------------------------------------------------------------------

print()
print("CALCULATING WINDOW-LEVEL DISCRIMINATION")
print("-" * 70)

window_records = []

for window, group in precursors.groupby(
    "precursor_window_seconds"
):

    represented_losses = (
        group["loss_event_id"]
        .nunique()
    )

    signal_count = (
        group["signal"]
        .nunique()
    )

    mean_seconds = (
        group["seconds_before_loss"]
        .mean()
    )

    median_seconds = (
        group["seconds_before_loss"]
        .median()
    )

    window_records.append({

        "precursor_window_seconds":
            window,

        "total_precursor_events":
            len(group),

        "unique_signals":
            signal_count,

        "loss_events_with_precursors":
            represented_losses,

        "loss_event_coverage_percent":
            (
                represented_losses
                /
                total_loss_events
                *
                100
            ),

        "mean_seconds_before_loss":
            mean_seconds,

        "median_seconds_before_loss":
            median_seconds
    })


window_df = pd.DataFrame(
    window_records
).sort_values(
    "precursor_window_seconds"
)


print(
    window_df.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 19. BUILD THREE-SIGNAL PRECURSOR PATTERNS
# ----------------------------------------------------------------------
#
# We use the valid Step 32 sequence records.
#
# For every LOSS event:
#
# signal[i] -> signal[i+1] -> signal[i+2]
#
# ----------------------------------------------------------------------

print()
print("BUILDING THREE-SIGNAL PRECURSOR PATTERNS")
print("-" * 70)

sequence_required = [
    "loss_event_id",
    "signal"
]

missing_sequence_columns = [
    col
    for col in sequence_required
    if col not in sequences.columns
]


if missing_sequence_columns:

    print(
        "WARNING: Sequence file does not contain "
        "the expected columns."
    )

    print(
        "Missing columns:"
    )

    print(
        ", ".join(
            missing_sequence_columns
        )
    )

    print(
        "Skipping pattern discrimination."
    )

    pattern_df = pd.DataFrame()


else:

    seq = sequences.copy()

    # --------------------------------------------------------------
    # Identify sequence-position column
    # --------------------------------------------------------------

    position_candidates = [

        "sequence_position",

        "precursor_sequence_position",

        "position"
    ]

    position_column = None

    for candidate in position_candidates:

        if candidate in seq.columns:

            position_column = candidate

            break


    if position_column is None:

        print(
            "WARNING: No sequence-position column found."
        )

        print(
            "Skipping pattern discrimination."
        )

        pattern_df = pd.DataFrame()


    else:

        # ----------------------------------------------------------
        # Sort sequence records
        # ----------------------------------------------------------

        seq = seq.sort_values(
            [
                "loss_event_id",
                position_column
            ]
        )


        pattern_records = []


        # ----------------------------------------------------------
        # Construct three-signal paths
        # ----------------------------------------------------------

        for loss_id, group in seq.groupby(
            "loss_event_id"
        ):

            signals = (
                group["signal"]
                .dropna()
                .astype(str)
                .tolist()
            )


            for i in range(
                len(signals) - 2
            ):

                first = signals[i]

                second = signals[i + 1]

                third = signals[i + 2]


                # --------------------------------------------------
                # Avoid target availability contamination
                # --------------------------------------------------

                if (
                    first.lower() == "avail"

                    or

                    second.lower() == "avail"

                    or

                    third.lower() == "avail"
                ):

                    continue


                pattern_records.append({

                    "loss_event_id":
                        loss_id,

                    "three_signal_path":
                        (
                            f"{first} -> "
                            f"{second} -> "
                            f"{third}"
                        )
                })


        pattern_events = pd.DataFrame(
            pattern_records
        )


        # ----------------------------------------------------------
        # Aggregate pattern frequencies
        # ----------------------------------------------------------

        if len(pattern_events) == 0:

            pattern_df = pd.DataFrame()


        else:

            pattern_df = (

                pattern_events

                .groupby(
                    "three_signal_path"
                )

                .agg(

                    loss_event_count=(
                        "loss_event_id",
                        "nunique"
                    )
                )

                .reset_index()
            )


            pattern_df[
                "loss_event_share_percent"
            ] = (

                pattern_df[
                    "loss_event_count"
                ]

                /

                total_loss_events

                *

                100
            )


            # Sort by LOSS-event frequency

            pattern_df = (
                pattern_df
                .sort_values(
                    "loss_event_count",
                    ascending=False
                )
                .reset_index(
                    drop=True
                )
            )


            pattern_df[
                "pattern_rank"
            ] = (

                np.arange(
                    1,
                    len(pattern_df) + 1
                )
            )


# ----------------------------------------------------------------------
# 20. PATTERN DISCRIMINATION SCORE
# ----------------------------------------------------------------------

if not pattern_df.empty:

    pattern_df[
        "pattern_frequency_score"
    ] = minmax(

        np.log1p(
            pattern_df[
                "loss_event_count"
            ]
        )
    )


    pattern_df[
        "pattern_discrimination_score"
    ] = (

        pattern_df[
            "pattern_frequency_score"
        ]
    )


    pattern_df[
        "pattern_discrimination_strength"
    ] = (

        pattern_df[
            "pattern_discrimination_score"
        ]

        .apply(
            classify_strength
        )
    )


    pattern_df = (
        pattern_df
        .sort_values(
            "pattern_discrimination_score",
            ascending=False
        )
        .reset_index(
            drop=True
        )
    )


# ----------------------------------------------------------------------
# 21. DISPLAY PATTERN RESULTS
# ----------------------------------------------------------------------

print()
print("TOP DISCRIMINATIVE THREE-SIGNAL PATTERNS")
print("-" * 70)


if pattern_df.empty:

    print(
        "No valid three-signal patterns available."
    )


else:

    print(

        pattern_df[
            [
                "pattern_rank",

                "three_signal_path",

                "loss_event_count",

                "loss_event_share_percent",

                "pattern_discrimination_score",

                "pattern_discrimination_strength"
            ]
        ]

        .head(20)

        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 22. INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING PRECURSOR DISCRIMINATION INTEGRITY TESTS")
print("-" * 70)

integrity = []


# ----------------------------------------------------------------------
# Test 1 — Availability exclusion
# ----------------------------------------------------------------------

availability_remaining = (
    precursors["signal"]
    .astype(str)
    .str.lower()
    .eq("avail")
    .any()
)


integrity.append({

    "test":
        "No availability signal included",

    "status":
        (
            "PASSED"
            if not availability_remaining
            else "FAILED"
        ),

    "details":
        (
            "Availability signal excluded from "
            "discrimination analysis"
        )
})


# ----------------------------------------------------------------------
# Test 2 — Missing signal values
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "No missing signal values",

    "status":
        (
            "PASSED"
            if precursors[
                "signal"
            ].isna().sum() == 0

            else "WARNING"
        ),

    "details":
        (
            f"Missing signal values = "
            f"{precursors['signal'].isna().sum():,}"
        )
})


# ----------------------------------------------------------------------
# Test 3 — Missing LOSS identifiers
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "No missing LOSS identifiers",

    "status":
        (
            "PASSED"
            if precursors[
                "loss_event_id"
            ].isna().sum() == 0

            else "WARNING"
        ),

    "details":
        (
            f"Missing LOSS identifiers = "
            f"{precursors['loss_event_id'].isna().sum():,}"
        )
})


# ----------------------------------------------------------------------
# Test 4 — Discrimination scores valid
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "Discrimination scores valid",

    "status":
        (
            "PASSED"
            if signal_df[
                "discrimination_score"
            ].between(0, 1).all()

            else "FAILED"
        ),

    "details":
        (
            "All signal discrimination scores "
            "must be between 0 and 1"
        )
})


# ----------------------------------------------------------------------
# Test 5 — Coverage percentages valid
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "Coverage percentages valid",

    "status":
        (
            "PASSED"
            if signal_df[
                "loss_event_coverage_percent"
            ].between(0, 100).all()

            else "FAILED"
        ),

    "details":
        (
            "Coverage must remain between "
            "0 and 100 percent"
        )
})


# ----------------------------------------------------------------------
# Test 6 — Valid signal ranking
# ----------------------------------------------------------------------
#
# IMPORTANT:
#
# Tied discrimination scores are legitimate.
#
# Therefore rank uniqueness is NOT required.
#
# We instead verify:
#
#   1. no missing ranks
#   2. ranks are positive
#   3. ranks are monotonic with the score
#
# ----------------------------------------------------------------------

valid_rank_values = (
    signal_df[
        "discrimination_rank"
    ].notna().all()
    and
    (
        signal_df[
            "discrimination_rank"
        ] > 0
    ).all()
)


score_rank_consistency = True

if len(signal_df) > 1:

    score_rank_consistency = (
        signal_df[
            [
                "discrimination_score",
                "discrimination_rank"
            ]
        ]
        .sort_values(
            [
                "discrimination_rank",
                "discrimination_score"
            ],
            ascending=[
                True,
                False
            ]
        )
        [
            "discrimination_rank"
        ]
        .is_monotonic_increasing
    )


rank_status = (
    "PASSED"
    if (
        valid_rank_values
        and
        score_rank_consistency
    )
    else "FAILED"
)


if number_of_tied_rank_groups > 0:

    rank_details = (
        f"Signals ranked = {len(signal_df):,}; "
        f"tied rank groups = "
        f"{number_of_tied_rank_groups:,}; "
        f"ties are permitted"
    )

else:

    rank_details = (
        f"Signals ranked = "
        f"{len(signal_df):,}; "
        f"no tied ranks detected"
    )


integrity.append({

    "test":
        "Valid signal ranking",

    "status":
        rank_status,

    "details":
        rank_details
})


# ----------------------------------------------------------------------
# Test 7 — Timestamp quality
# ----------------------------------------------------------------------

if invalid_precursor_timestamps == 0:

    timestamp_status = "PASSED"

    timestamp_details = (
        "All precursor event timestamps "
        "parsed successfully"
    )

else:

    timestamp_status = "WARNING"

    timestamp_details = (
        f"Invalid precursor timestamps = "
        f"{invalid_precursor_timestamps:,}; "
        f"seconds_before_loss remains the "
        f"primary temporal analytical field"
    )


integrity.append({

    "test":
        "Timestamp quality",

    "status":
        timestamp_status,

    "details":
        timestamp_details
})


# ----------------------------------------------------------------------
# Test 8 — Temporal analytical field quality
# ----------------------------------------------------------------------
#
# This is important because seconds_before_loss is directly used
# in the discrimination calculation.
#
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "Temporal analytical field complete",

    "status":
        (
            "PASSED"
            if missing_seconds == 0

            else "FAILED"
        ),

    "details":
        (
            f"Missing seconds_before_loss values = "
            f"{missing_seconds:,}"
        )
})


# ----------------------------------------------------------------------
# Test 9 — LOSS population valid
# ----------------------------------------------------------------------

integrity.append({

    "test":
        "LOSS event population valid",

    "status":
        (
            "PASSED"
            if total_loss_events > 0

            else "FAILED"
        ),

    "details":
        (
            f"Unique LOSS events represented = "
            f"{total_loss_events:,}"
        )
})


# ----------------------------------------------------------------------
# BUILD INTEGRITY DATAFRAME
# ----------------------------------------------------------------------

integrity_df = pd.DataFrame(
    integrity
)


print(
    integrity_df.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 23. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 33 ANALYTICAL DATASETS")
print("-" * 70)


signal_df.to_csv(
    SIGNAL_OUTPUT,
    index=False
)


window_df.to_csv(
    WINDOW_OUTPUT,
    index=False
)


pattern_df.to_csv(
    PATTERN_OUTPUT,
    index=False
)


integrity_df.to_csv(
    INTEGRITY_OUTPUT,
    index=False
)


# ----------------------------------------------------------------------
# 24. GENERATE SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR DISCRIMINATION SUMMARY")
print("-" * 70)


# ----------------------------------------------------------------------
# Top signal
# ----------------------------------------------------------------------

if len(signal_df) > 0:

    top_signal = (
        signal_df.iloc[0]["signal"]
    )

    top_score = (
        signal_df.iloc[0][
            "discrimination_score"
        ]
    )

    top_coverage = (
        signal_df.iloc[0][
            "loss_event_coverage_percent"
        ]
    )

else:

    top_signal = "N/A"

    top_score = np.nan

    top_coverage = np.nan


# ----------------------------------------------------------------------
# Top pattern
# ----------------------------------------------------------------------

if not pattern_df.empty:

    top_pattern = (
        pattern_df.iloc[0][
            "three_signal_path"
        ]
    )

    top_pattern_count = (
        pattern_df.iloc[0][
            "loss_event_count"
        ]
    )

    top_pattern_share = (
        pattern_df.iloc[0][
            "loss_event_share_percent"
        ]
    )

else:

    top_pattern = "N/A"

    top_pattern_count = 0

    top_pattern_share = np.nan


# ----------------------------------------------------------------------
# Best temporal window
# ----------------------------------------------------------------------

if not window_df.empty:

    best_window_row = (
        window_df
        .sort_values(
            "loss_event_coverage_percent",
            ascending=False
        )
        .iloc[0]
    )

    best_window = (
        best_window_row[
            "precursor_window_seconds"
        ]
    )

    best_window_coverage = (
        best_window_row[
            "loss_event_coverage_percent"
        ]
    )

else:

    best_window = "N/A"

    best_window_coverage = np.nan


# ----------------------------------------------------------------------
# Integrity status
# ----------------------------------------------------------------------

failed_integrity_tests = (
    integrity_df[
        integrity_df["status"] == "FAILED"
    ]
    .shape[0]
)


warning_integrity_tests = (
    integrity_df[
        integrity_df["status"] == "WARNING"
    ]
    .shape[0]
)


# ----------------------------------------------------------------------
# SUMMARY CONTENT
# ----------------------------------------------------------------------

summary_lines = [

    "=" * 70,

    "GFAgie01 PRECURSOR PATTERN DISCRIMINATION SUMMARY",

    "=" * 70,

    "",

    "ANALYTICAL POPULATION",

    "-" * 70,

    (
        f"Precursor records analysed : "
        f"{len(precursors):,}"
    ),

    (
        f"Unique LOSS events         : "
        f"{total_loss_events:,}"
    ),

    (
        f"Unique precursor signals   : "
        f"{signal_df['signal'].nunique():,}"
    ),

    "",

    "TOP DISCRIMINATIVE SIGNAL",

    "-" * 70,

    (
        f"Signal                    : "
        f"{top_signal}"
    ),

    (
        f"Discrimination score       : "
        f"{top_score:.4f}"
    ),

    (
        f"LOSS event coverage        : "
        f"{top_coverage:.2f}%"
    ),

    "",

    "BEST PRECURSOR WINDOW",

    "-" * 70,

    (
        f"Window                    : "
        f"{best_window} seconds"
    ),

    (
        f"LOSS event coverage       : "
        f"{best_window_coverage:.2f}%"
    ),

    "",

    "TOP THREE-SIGNAL PATTERN",

    "-" * 70,

    (
        f"Pattern                   : "
        f"{top_pattern}"
    ),

    (
        f"LOSS events represented   : "
        f"{top_pattern_count:,}"
    ),

    (
        f"LOSS event share          : "
        f"{top_pattern_share:.2f}%"
    ),

    "",

    "RANKING QUALITY",

    "-" * 70,

    (
        f"Signals ranked            : "
        f"{len(signal_df):,}"
    ),

    (
        f"Tied rank groups          : "
        f"{number_of_tied_rank_groups:,}"
    ),

    (
        "Tie handling              : "
        "Legitimate equal-score ranks permitted"
    ),

    "",

    "TIMESTAMP QUALITY",

    "-" * 70,

    (
        f"Invalid event timestamps   : "
        f"{invalid_precursor_timestamps:,}"
    ),

    (
        f"Missing temporal values    : "
        f"{missing_seconds:,}"
    ),

    "",

    "INTEGRITY STATUS",

    "-" * 70,

    (
        f"Failed tests              : "
        f"{failed_integrity_tests:,}"
    ),

    (
        f"Warning tests             : "
        f"{warning_integrity_tests:,}"
    ),

    "",

    "INTERPRETATION NOTE",

    "-" * 70,

    (
        "Discrimination indicates statistical association"
    ),

    (
        "with availability LOSS behaviour."
    ),

    "",

    (
        "It does NOT establish engineering causation."
    ),

    "",

    (
        "High-frequency signals may reflect normal machine"
    ),

    (
        "sampling behaviour and therefore require contextual"
    ),

    (
        "interpretation before being treated as causal precursors."
    ),

    "",

    (
        "The strongest signals should therefore be evaluated"
    ),

    (
        "against comparable periods of normal machine operation"
    ),

    (
        "before being considered predictive indicators."
    ),

    "",

    "NEXT ANALYTICAL QUESTION",

    "-" * 70,

    (
        "Which precursor combinations distinguish LOSS events"
    ),

    (
        "from comparable periods of normal machine operation?"
    ),

    "",

    "=" * 70
]


# ----------------------------------------------------------------------
# WRITE SUMMARY
# ----------------------------------------------------------------------

with open(
    SUMMARY_OUTPUT,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "\n".join(
            summary_lines
        )
    )


# ----------------------------------------------------------------------
# 25. FINAL OUTPUT
# ----------------------------------------------------------------------

print()
print("=" * 70)

print(
    "GFAgie01 PRECURSOR PATTERN DISCRIMINATION "
    "ANALYSIS COMPLETE"
)

print("=" * 70)


print(
    f"Precursor records analysed : "
    f"{len(precursors):,}"
)


print(
    f"Unique LOSS events         : "
    f"{total_loss_events:,}"
)


print(
    f"Unique precursor signals   : "
    f"{signal_df['signal'].nunique():,}"
)


print(
    f"Top discriminative signal  : "
    f"{top_signal}"
)


print(
    f"Top discrimination score   : "
    f"{top_score:.4f}"
)


print(
    f"Top LOSS coverage          : "
    f"{top_coverage:.2f}%"
)


print(
    f"Best precursor window      : "
    f"{best_window} seconds"
)


print(
    f"Best window LOSS coverage  : "
    f"{best_window_coverage:.2f}%"
)


print(
    f"Tied rank groups           : "
    f"{number_of_tied_rank_groups:,}"
)


print(
    f"Integrity failures         : "
    f"{failed_integrity_tests:,}"
)


print(
    f"Integrity warnings         : "
    f"{warning_integrity_tests:,}"
)


print()
print("OUTPUT DATASETS")
print("-" * 70)

print(
    SIGNAL_OUTPUT
)

print(
    WINDOW_OUTPUT
)

print(
    PATTERN_OUTPUT
)

print(
    INTEGRITY_OUTPUT
)

print(
    SUMMARY_OUTPUT
)

print()
print("=" * 70)
import os
import sys
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR SIGNAL ASSOCIATION & RANKING ANALYSIS
# STEP 31
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRECURSOR SIGNAL ASSOCIATION & RANKING ANALYSIS")
print("STEP 31")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATH CONFIGURATION
# ----------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

PRECUSOR_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

WINDOW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_window_summary.csv"
)


# ----------------------------------------------------------------------
# 2. OUTPUT FILES
# ----------------------------------------------------------------------

OUTPUT_ASSOCIATION = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_association.csv"
)

OUTPUT_RANKING = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_signal_ranking.csv"
)

OUTPUT_WINDOW_ASSOCIATION = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_window_association.csv"
)

OUTPUT_INTEGRITY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_association_integrity.csv"
)

OUTPUT_SUMMARY = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_association_summary.txt"
)


# ----------------------------------------------------------------------
# 3. VERIFY INPUT FILES
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 30 INPUT")
print("-" * 70)

if not os.path.exists(PRECUSOR_FILE):
    print("ERROR")
    print("-" * 70)
    print("Could not locate:")
    print(PRECUSOR_FILE)
    sys.exit(1)

print("Found: GFAgie01_availability_loss_precursors.csv")

if os.path.exists(WINDOW_FILE):
    print("Found: GFAgie01_precursor_window_summary.csv")
else:
    print("WARNING: Window summary not found")


# ----------------------------------------------------------------------
# 4. LOAD PRECURSOR DATA
# ----------------------------------------------------------------------

print()
print("LOADING STEP 30 PRECURSOR DATA")
print("-" * 70)

precursors = pd.read_csv(PRECUSOR_FILE)

print(f"Precursor records loaded : {len(precursors):,}")
print("Columns:")
print(", ".join(precursors.columns))


# ----------------------------------------------------------------------
# 5. NORMALISE TIMESTAMP DATA
# ----------------------------------------------------------------------

print()
print("NORMALISING PRECURSOR TIMESTAMPS")
print("-" * 70)

timestamp_candidates = [
    "precursor_timestamp",
    "timestamp",
    "event_timestamp",
    "loss_timestamp"
]

precursor_timestamp_column = None

for column in timestamp_candidates:
    if column in precursors.columns:
        precursor_timestamp_column = column
        break

if precursor_timestamp_column is not None:

    precursors[precursor_timestamp_column] = pd.to_datetime(
        precursors[precursor_timestamp_column],
        errors="coerce",
        utc=True
    )

    invalid_timestamps = (
        precursors[precursor_timestamp_column].isna().sum()
    )

else:

    invalid_timestamps = 0

print(
    f"Invalid precursor timestamps : "
    f"{invalid_timestamps:,}"
)


# ----------------------------------------------------------------------
# 6. IDENTIFY KEY COLUMNS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING ANALYTICAL COLUMNS")
print("-" * 70)

signal_column_candidates = [
    "signal",
    "precursor_signal",
    "source_signal"
]

loss_id_candidates = [
    "loss_event_id",
    "availability_loss_event_id"
]

window_candidates = [
    "precursor_window_seconds",
    "window_seconds"
]

seconds_before_candidates = [
    "seconds_before_loss",
    "seconds_before_availability_loss",
    "time_before_loss_seconds"
]

signal_column = None

for column in signal_column_candidates:
    if column in precursors.columns:
        signal_column = column
        break

loss_id_column = None

for column in loss_id_candidates:
    if column in precursors.columns:
        loss_id_column = column
        break

window_column = None

for column in window_candidates:
    if column in precursors.columns:
        window_column = column
        break

seconds_before_column = None

for column in seconds_before_candidates:
    if column in precursors.columns:
        seconds_before_column = column
        break


if signal_column is None:
    print("ERROR: Could not identify precursor signal column.")
    sys.exit(1)

if loss_id_column is None:
    print("ERROR: Could not identify LOSS event identifier.")
    sys.exit(1)

if window_column is None:
    print("ERROR: Could not identify precursor window column.")
    sys.exit(1)

if seconds_before_column is None:
    print(
        "WARNING: Could not identify seconds-before-loss column."
    )

print(f"Signal column       : {signal_column}")
print(f"LOSS identifier     : {loss_id_column}")
print(f"Window column       : {window_column}")

if seconds_before_column:
    print(
        f"Temporal column     : "
        f"{seconds_before_column}"
    )


# ----------------------------------------------------------------------
# 7. BASIC DATA QUALITY CHECKS
# ----------------------------------------------------------------------

print()
print("RUNNING PRECURSOR DATA QUALITY CHECKS")
print("-" * 70)

missing_signal = precursors[signal_column].isna().sum()

missing_loss_id = precursors[loss_id_column].isna().sum()

missing_window = precursors[window_column].isna().sum()

print(f"Missing signal values       : {missing_signal:,}")
print(f"Missing LOSS identifiers    : {missing_loss_id:,}")
print(f"Missing window values       : {missing_window:,}")


# ----------------------------------------------------------------------
# 8. IDENTIFY AVAILABILITY SIGNAL
# ----------------------------------------------------------------------

print()
print("EXCLUDING TARGET AVAILABILITY SIGNAL")
print("-" * 70)

before_filter = len(precursors)

precursors = precursors[
    precursors[signal_column].astype(str).str.lower()
    != "avail"
].copy()

after_filter = len(precursors)

excluded_availability = (
    before_filter - after_filter
)

print(
    f"Availability precursor records excluded : "
    f"{excluded_availability:,}"
)


# ----------------------------------------------------------------------
# 9. BASIC POPULATION STATISTICS
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR POPULATION PROFILE")
print("-" * 70)

unique_loss_events = (
    precursors[loss_id_column]
    .nunique()
)

unique_signals = (
    precursors[signal_column]
    .nunique()
)

unique_windows = (
    precursors[window_column]
    .nunique()
)

print(
    f"Unique LOSS events represented : "
    f"{unique_loss_events:,}"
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
# 10. SIGNAL-LEVEL ASSOCIATION ANALYSIS
# ----------------------------------------------------------------------

print()
print("CALCULATING SIGNAL-LEVEL ASSOCIATIONS")
print("-" * 70)

signal_group = (
    precursors
    .groupby(signal_column)
)


signal_association = (
    signal_group
    .agg(
        precursor_event_count=(
            loss_id_column,
            "size"
        ),
        loss_events_with_precursor=(
            loss_id_column,
            "nunique"
        ),
        window_count=(
            window_column,
            "nunique"
        )
    )
    .reset_index()
)


# ----------------------------------------------------------------------
# 11. CALCULATE LOSS COVERAGE
# ----------------------------------------------------------------------

signal_association[
    "loss_event_coverage_percent"
] = (
    signal_association[
        "loss_events_with_precursor"
    ]
    / unique_loss_events
    * 100
)


# ----------------------------------------------------------------------
# 12. CALCULATE PRECURSOR DENSITY
# ----------------------------------------------------------------------

signal_association[
    "precursor_events_per_loss_event"
] = (
    signal_association[
        "precursor_event_count"
    ]
    / unique_loss_events
)


# ----------------------------------------------------------------------
# 13. TEMPORAL PROXIMITY ANALYSIS
# ----------------------------------------------------------------------

if seconds_before_column:

    temporal_summary = (
        precursors
        .groupby(signal_column)[
            seconds_before_column
        ]
        .agg(
            mean_seconds_before_loss="mean",
            median_seconds_before_loss="median",
            minimum_seconds_before_loss="min",
            maximum_seconds_before_loss="max"
        )
        .reset_index()
    )

    signal_association = signal_association.merge(
        temporal_summary,
        on=signal_column,
        how="left"
    )

else:

    signal_association[
        "mean_seconds_before_loss"
    ] = np.nan

    signal_association[
        "median_seconds_before_loss"
    ] = np.nan

    signal_association[
        "minimum_seconds_before_loss"
    ] = np.nan

    signal_association[
        "maximum_seconds_before_loss"
    ] = np.nan


# ----------------------------------------------------------------------
# 14. WINDOW-SPECIFIC ASSOCIATION
# ----------------------------------------------------------------------

print()
print("CALCULATING WINDOW-SPECIFIC ASSOCIATIONS")
print("-" * 70)

window_group = (
    precursors
    .groupby(
        [
            window_column,
            signal_column
        ]
    )
)

window_association = (
    window_group
    .agg(
        precursor_event_count=(
            loss_id_column,
            "size"
        ),
        loss_events_with_precursor=(
            loss_id_column,
            "nunique"
        )
    )
    .reset_index()
)


window_association[
    "loss_event_coverage_percent"
] = (
    window_association[
        "loss_events_with_precursor"
    ]
    / unique_loss_events
    * 100
)


window_association[
    "precursor_events_per_loss_event"
] = (
    window_association[
        "precursor_event_count"
    ]
    / unique_loss_events
)


# ----------------------------------------------------------------------
# 15. BUILD ASSOCIATION SCORE
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR ASSOCIATION SCORE")
print("-" * 70)

coverage_max = signal_association[
    "loss_event_coverage_percent"
].max()

frequency_max = signal_association[
    "precursor_event_count"
].max()

if coverage_max > 0:

    signal_association[
        "coverage_score"
    ] = (
        signal_association[
            "loss_event_coverage_percent"
        ]
        / coverage_max
    )

else:

    signal_association[
        "coverage_score"
    ] = 0


if frequency_max > 0:

    signal_association[
        "frequency_score"
    ] = (
        signal_association[
            "precursor_event_count"
        ]
        / frequency_max
    )

else:

    signal_association[
        "frequency_score"
    ] = 0


# ----------------------------------------------------------------------
# 16. TEMPORAL PROXIMITY SCORE
# ----------------------------------------------------------------------

if seconds_before_column:

    median_max = signal_association[
        "median_seconds_before_loss"
    ].max()

    if median_max > 0:

        signal_association[
            "temporal_proximity_score"
        ] = 1 - (
            signal_association[
                "median_seconds_before_loss"
            ]
            / median_max
        )

        signal_association[
            "temporal_proximity_score"
        ] = (
            signal_association[
                "temporal_proximity_score"
            ]
            .clip(lower=0)
        )

    else:

        signal_association[
            "temporal_proximity_score"
        ] = 0

else:

    signal_association[
        "temporal_proximity_score"
    ] = 0


# ----------------------------------------------------------------------
# 17. COMPOSITE ASSOCIATION SCORE
# ----------------------------------------------------------------------

signal_association[
    "association_score"
] = (
    signal_association[
        "coverage_score"
    ] * 0.50
    +
    signal_association[
        "frequency_score"
    ] * 0.30
    +
    signal_association[
        "temporal_proximity_score"
    ] * 0.20
)


# ----------------------------------------------------------------------
# 18. RANK SIGNALS
# ----------------------------------------------------------------------

signal_association = signal_association.sort_values(
    by=[
        "association_score",
        "loss_event_coverage_percent",
        "precursor_event_count"
    ],
    ascending=[
        False,
        False,
        False
    ]
).reset_index(drop=True)


signal_association[
    "association_rank"
] = (
    signal_association.index + 1
)


# ----------------------------------------------------------------------
# 19. CREATE SIMPLIFIED RANKING DATASET
# ----------------------------------------------------------------------

ranking_columns = [
    signal_column,
    "association_rank",
    "association_score",
    "loss_event_coverage_percent",
    "precursor_event_count",
    "loss_events_with_precursor",
    "precursor_events_per_loss_event",
    "mean_seconds_before_loss",
    "median_seconds_before_loss"
]

ranking_columns = [
    column
    for column in ranking_columns
    if column in signal_association.columns
]

ranking = signal_association[
    ranking_columns
].copy()


# ----------------------------------------------------------------------
# 20. CLASSIFY PRECURSOR STRENGTH
# ----------------------------------------------------------------------

def classify_strength(score):

    if score >= 0.75:
        return "HIGH"

    elif score >= 0.50:
        return "MODERATE"

    elif score >= 0.25:
        return "LOW"

    else:
        return "VERY LOW"


ranking[
    "association_strength"
] = ranking[
    "association_score"
].apply(classify_strength)


# ----------------------------------------------------------------------
# 21. TOP SIGNALS
# ----------------------------------------------------------------------

print()
print("TOP PRECURSOR SIGNALS")
print("-" * 70)

display_columns = [
    signal_column,
    "association_rank",
    "association_score",
    "loss_event_coverage_percent",
    "precursor_event_count",
    "median_seconds_before_loss",
    "association_strength"
]

display_columns = [
    column
    for column in display_columns
    if column in ranking.columns
]

print(
    ranking[
        display_columns
    ]
    .head(20)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 22. WINDOW SUMMARY
# ----------------------------------------------------------------------

print()
print("BUILDING WINDOW-LEVEL SUMMARY")
print("-" * 70)

window_summary = (
    window_association
    .groupby(window_column)
    .agg(
        total_precursor_events=(
            "precursor_event_count",
            "sum"
        ),
        unique_signals=(
            signal_column,
            "nunique"
        ),
        loss_events_with_precursors=(
            "loss_events_with_precursor",
            "max"
        ),
        mean_signal_coverage_percent=(
            "loss_event_coverage_percent",
            "mean"
        ),
        maximum_signal_coverage_percent=(
            "loss_event_coverage_percent",
            "max"
        )
    )
    .reset_index()
)


window_summary[
    "overall_loss_coverage_percent"
] = (
    window_summary[
        "loss_events_with_precursors"
    ]
    / unique_loss_events
    * 100
)


window_summary = window_summary.sort_values(
    by=window_column
)


print(
    window_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 23. RUN INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING PRECURSOR ASSOCIATION INTEGRITY TESTS")
print("-" * 70)

integrity_results = []


# Test 1
integrity_results.append(
    {
        "test": "No availability signal included",
        "status": (
            "PASSED"
            if not (
                ranking[signal_column]
                .astype(str)
                .str.lower()
                .eq("avail")
                .any()
            )
            else "FAILED"
        ),
        "details": (
            "Availability signal excluded from "
            "association analysis"
        )
    }
)


# Test 2
integrity_results.append(
    {
        "test": "Association ranks unique",
        "status": (
            "PASSED"
            if ranking[
                "association_rank"
            ].is_unique
            else "FAILED"
        ),
        "details": (
            f"Signals ranked = "
            f"{len(ranking):,}"
        )
    }
)


# Test 3
integrity_results.append(
    {
        "test": "Association scores within valid range",
        "status": (
            "PASSED"
            if (
                ranking[
                    "association_score"
                ].between(0, 1).all()
            )
            else "FAILED"
        ),
        "details": (
            "Composite score must be between "
            "0 and 1"
        )
    }
)


# Test 4
integrity_results.append(
    {
        "test": "Coverage percentages valid",
        "status": (
            "PASSED"
            if (
                ranking[
                    "loss_event_coverage_percent"
                ].between(0, 100).all()
            )
            else "FAILED"
        ),
        "details": (
            "Coverage must be between "
            "0 and 100 percent"
        )
    }
)


# Test 5
integrity_results.append(
    {
        "test": "No negative precursor counts",
        "status": (
            "PASSED"
            if (
                (
                    ranking[
                        "precursor_event_count"
                    ] >= 0
                ).all()
            )
            else "FAILED"
        ),
        "details": (
            "Precursor event counts must "
            "not be negative"
        )
    }
)


# Test 6
integrity_results.append(
    {
        "test": "All precursor signals identified",
        "status": (
            "PASSED"
            if ranking[
                signal_column
            ].notna().all()
            else "WARNING"
        ),
        "details": (
            f"Missing signal values = "
            f"{ranking[signal_column].isna().sum():,}"
        )
    }
)


# Test 7
integrity_results.append(
    {
        "test": "All precursor LOSS identifiers valid",
        "status": (
            "PASSED"
            if precursors[
                loss_id_column
            ].notna().all()
            else "WARNING"
        ),
        "details": (
            f"Missing LOSS identifiers = "
            f"{precursors[loss_id_column].isna().sum():,}"
        )
    }
)


# Test 8
integrity_results.append(
    {
        "test": "Precursor timestamp quality",
        "status": (
            "PASSED"
            if invalid_timestamps == 0
            else "WARNING"
        ),
        "details": (
            f"Invalid precursor timestamps = "
            f"{invalid_timestamps:,}"
        )
    }
)


integrity = pd.DataFrame(
    integrity_results
)

print(
    integrity.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 24. SAVE ANALYTICAL DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 31 ANALYTICAL DATASETS")
print("-" * 70)

signal_association.to_csv(
    OUTPUT_ASSOCIATION,
    index=False
)

ranking.to_csv(
    OUTPUT_RANKING,
    index=False
)

window_summary.to_csv(
    OUTPUT_WINDOW_ASSOCIATION,
    index=False
)

integrity.to_csv(
    OUTPUT_INTEGRITY,
    index=False
)


# ----------------------------------------------------------------------
# 25. GENERATE TEXT SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR ASSOCIATION SUMMARY")
print("-" * 70)

top_signal = None
top_score = None
top_coverage = None

if len(ranking) > 0:

    top_signal = ranking.iloc[0][
        signal_column
    ]

    top_score = ranking.iloc[0][
        "association_score"
    ]

    top_coverage = ranking.iloc[0][
        "loss_event_coverage_percent"
    ]


summary_lines = []

summary_lines.append(
    "NIST SMART MANUFACTURING TEST BED"
)

summary_lines.append(
    "GFAgie01 PRECURSOR SIGNAL ASSOCIATION ANALYSIS"
)

summary_lines.append(
    "STEP 31"
)

summary_lines.append(
    ""
)

summary_lines.append(
    f"Precursor records analysed : "
    f"{len(precursors):,}"
)

summary_lines.append(
    f"Unique LOSS events represented : "
    f"{unique_loss_events:,}"
)

summary_lines.append(
    f"Unique precursor signals : "
    f"{unique_signals:,}"
)

summary_lines.append(
    f"Unique precursor windows : "
    f"{unique_windows:,}"
)

summary_lines.append(
    f"Invalid precursor timestamps : "
    f"{invalid_timestamps:,}"
)

summary_lines.append(
    ""
)

summary_lines.append(
    "TOP PRECURSOR SIGNAL"
)

summary_lines.append(
    "--------------------"
)

if top_signal is not None:

    summary_lines.append(
        f"Signal : {top_signal}"
    )

    summary_lines.append(
        f"Association score : "
        f"{top_score:.4f}"
    )

    summary_lines.append(
        f"LOSS coverage : "
        f"{top_coverage:.2f}%"
    )

else:

    summary_lines.append(
        "No precursor signals available."
    )


summary_lines.append(
    ""
)

summary_lines.append(
    "INTERPRETATION"
)

summary_lines.append(
    "--------------"
)

summary_lines.append(
    "The association score is a ranking metric "
    "constructed from LOSS coverage, precursor "
    "frequency and temporal proximity."
)

summary_lines.append(
    "It identifies signals that deserve further "
    "investigation as potential availability-loss "
    "precursors."
)

summary_lines.append(
    "The score does not establish causation."
)

summary_lines.append(
    ""
)

summary_lines.append(
    "DATA QUALITY"
)

summary_lines.append(
    "------------"
)

summary_lines.append(
    f"Invalid precursor timestamps : "
    f"{invalid_timestamps:,}"
)

summary_lines.append(
    "Any warnings should be investigated "
    "before causal interpretation."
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
# 26. FINAL REPORT
# ----------------------------------------------------------------------

print()
print("=" * 70)
print(
    "GFAgie01 PRECURSOR SIGNAL ASSOCIATION ANALYSIS COMPLETE"
)
print("=" * 70)

print()
print(
    f"Precursor records analysed : "
    f"{len(precursors):,}"
)

print(
    f"Unique LOSS events         : "
    f"{unique_loss_events:,}"
)

print(
    f"Unique precursor signals   : "
    f"{unique_signals:,}"
)

print(
    f"Top precursor signal       : "
    f"{top_signal}"
)

if top_score is not None:

    print(
        f"Top association score      : "
        f"{top_score:.4f}"
    )

    print(
        f"Top LOSS coverage          : "
        f"{top_coverage:.2f}%"
    )

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(OUTPUT_ASSOCIATION)
print(OUTPUT_RANKING)
print(OUTPUT_WINDOW_ASSOCIATION)
print(OUTPUT_INTEGRITY)
print(OUTPUT_SUMMARY)

print()
print("=" * 70)
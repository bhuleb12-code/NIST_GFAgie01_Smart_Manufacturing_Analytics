import os
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 AVAILABILITY EVENT RECONCILIATION & DURATION ANALYSIS
# STEP 29
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 AVAILABILITY EVENT RECONCILIATION & DURATION ANALYSIS")
print("STEP 29")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = (
    r"C:\Users\Hp\Desktop\NM"
    r"\NIST_Smart_Manufacturing_Test_Bed"
)

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ----------------------------------------------------------------------
# 2. INPUT FILES
# ----------------------------------------------------------------------

COMBINED_RAW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_combined_raw_events.csv"
)

STEP26_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_transitions_analysis.csv"
)


# ----------------------------------------------------------------------
# 3. OUTPUT FILES
# ----------------------------------------------------------------------

EVENT_RECONCILIATION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_reconciliation.csv"
)

AVAILABILITY_EPISODES_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_episodes.csv"
)

AVAILABILITY_DURATION_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_duration_summary.csv"
)

EVENT_INTEGRITY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_integrity.csv"
)

RECONCILIATION_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_reconciliation_summary.txt"
)


# ----------------------------------------------------------------------
# 4. VERIFY INPUTS
# ----------------------------------------------------------------------

print()
print("VERIFYING INPUT DATA")
print("-" * 70)

required_files = [
    COMBINED_RAW_FILE,
    STEP26_FILE
]

for file_path in required_files:

    if not os.path.exists(file_path):

        print()
        print("ERROR")
        print("-" * 70)
        print("Required input file not found:")
        print(file_path)
        print()

        raise SystemExit(1)

    print(
        f"Found: {os.path.basename(file_path)}"
    )


# ----------------------------------------------------------------------
# 5. LOAD RAW EVENT DATA
# ----------------------------------------------------------------------

print()
print("LOADING COMBINED EVENT DATA")
print("-" * 70)

df = pd.read_csv(
    COMBINED_RAW_FILE,
    low_memory=False
)

print(
    f"Records loaded : {len(df):,}"
)

print(
    f"Columns        : {', '.join(df.columns)}"
)


# ----------------------------------------------------------------------
# 6. NORMALISE TIMESTAMP
# ----------------------------------------------------------------------

print()
print("NORMALISING TIMESTAMP DATA")
print("-" * 70)

# GFAgie01 contains mixed timestamp representations.
# Use mixed-format parsing so valid timestamps are retained
# across the full combined event dataset.

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    format="mixed",
    errors="coerce",
    utc=True
)

invalid_timestamps = int(
    df["timestamp"].isna().sum()
)

df = df.dropna(
    subset=["timestamp"]
).copy()


# ----------------------------------------------------------------------
# 7. EXTRACT AVAILABILITY SIGNAL
# ----------------------------------------------------------------------

print()
print("EXTRACTING AVAILABILITY SIGNAL")
print("-" * 70)

availability_signal = "avail"

availability_df = df[
    df["signal"] == availability_signal
].copy()

if availability_df.empty:

    print()
    print("ERROR")
    print("-" * 70)
    print(
        f"No records found for availability signal: "
        f"{availability_signal}"
    )

    raise SystemExit(1)

availability_df = (
    availability_df
    .sort_values("timestamp")
    .reset_index(drop=True)
)

availability_df["previous_value"] = (
    availability_df["value"]
    .shift(1)
)

availability_df["state_change"] = (
    availability_df["previous_value"].notna()
    &
    (
        availability_df["previous_value"]
        !=
        availability_df["value"]
    )
)

print(
    f"Availability records : "
    f"{len(availability_df):,}"
)

print()
print("Availability states:")

print(
    availability_df["value"]
    .value_counts()
    .to_string()
)


# ----------------------------------------------------------------------
# 8. BUILD AVAILABILITY TRANSITIONS
# ----------------------------------------------------------------------

print()
print("BUILDING STEP 28 AVAILABILITY TRANSITIONS")
print("-" * 70)

availability_events = availability_df[
    availability_df["state_change"]
].copy()

availability_events[
    "availability_transition"
] = (
    availability_events["previous_value"]
    +
    " -> "
    +
    availability_events["value"]
)

availability_events[
    "event_type"
] = np.where(
    (
        availability_events["previous_value"]
        ==
        "AVAILABLE"
    )
    &
    (
        availability_events["value"]
        ==
        "UNAVAILABLE"
    ),
    "LOSS",
    np.where(
        (
            availability_events["previous_value"]
            ==
            "UNAVAILABLE"
        )
        &
        (
            availability_events["value"]
            ==
            "AVAILABLE"
        ),
        "RECOVERY",
        "OTHER"
    )
)

availability_events = availability_events[
    availability_events["event_type"].isin(
        [
            "LOSS",
            "RECOVERY"
        ]
    )
].copy()

availability_events = (
    availability_events
    .sort_values("timestamp")
    .reset_index(drop=True)
)

availability_events[
    "availability_event_id"
] = (
    availability_events.index + 1
)

print(
    f"Step 28 availability transitions : "
    f"{len(availability_events):,}"
)

print()

print(
    availability_events[
        "event_type"
    ]
    .value_counts()
    .to_string()
)


# ----------------------------------------------------------------------
# 9. VERIFY LOSS / RECOVERY BALANCE
# ----------------------------------------------------------------------

print()
print("VERIFYING LOSS / RECOVERY BALANCE")
print("-" * 70)

loss_events = availability_events[
    availability_events["event_type"] == "LOSS"
].copy()

recovery_events = availability_events[
    availability_events["event_type"] == "RECOVERY"
].copy()

loss_count = len(loss_events)
recovery_count = len(recovery_events)

print(
    f"LOSS events     : {loss_count:,}"
)

print(
    f"RECOVERY events : {recovery_count:,}"
)

balance_difference = (
    loss_count
    -
    recovery_count
)

if balance_difference == 0:

    print(
        "Loss/recovery balance : PASSED"
    )

else:

    print(
        "Loss/recovery balance : WARNING"
    )

    print(
        f"Difference             : "
        f"{balance_difference:,}"
    )


# ----------------------------------------------------------------------
# 10. BUILD AVAILABILITY EPISODES
#
# Each LOSS should normally be followed by a RECOVERY.
#
# Episode:
#
#     AVAILABLE
#          |
#          v
#        LOSS
#          |
#          v
#     UNAVAILABLE
#          |
#          v
#      RECOVERY
#          |
#          v
#      AVAILABLE
#
# The duration between LOSS and RECOVERY is the unavailable duration.
# ----------------------------------------------------------------------

print()
print("BUILDING AVAILABILITY EPISODES")
print("-" * 70)

episode_records = []

loss_index = 0
recovery_index = 0

while (
    loss_index < len(loss_events)
    and
    recovery_index < len(recovery_events)
):

    loss_row = loss_events.iloc[
        loss_index
    ]

    recovery_row = recovery_events.iloc[
        recovery_index
    ]

    loss_time = loss_row[
        "timestamp"
    ]

    recovery_time = recovery_row[
        "timestamp"
    ]

    # --------------------------------------------------------------
    # Normal case:
    #
    # LOSS occurs before RECOVERY.
    # --------------------------------------------------------------

    if recovery_time > loss_time:

        duration_seconds = (
            recovery_time
            -
            loss_time
        ).total_seconds()

        episode_id = (
            len(episode_records)
            +
            1
        )

        episode_records.append(
            {
                "availability_episode_id":
                    episode_id,

                "loss_event_id":
                    int(
                        loss_row[
                            "availability_event_id"
                        ]
                    ),

                "recovery_event_id":
                    int(
                        recovery_row[
                            "availability_event_id"
                        ]
                    ),

                "loss_timestamp":
                    loss_time,

                "recovery_timestamp":
                    recovery_time,

                "loss_state":
                    loss_row[
                        "value"
                    ],

                "recovery_state":
                    recovery_row[
                        "value"
                    ],

                "unavailable_duration_seconds":
                    duration_seconds,

                "unavailable_duration_minutes":
                    duration_seconds / 60,

                "unavailable_duration_hours":
                    duration_seconds / 3600,

                "episode_status":
                    "COMPLETE"
            }
        )

        loss_index += 1
        recovery_index += 1

    # --------------------------------------------------------------
    # Recovery before LOSS:
    #
    # This indicates an unmatched recovery.
    # --------------------------------------------------------------

    else:

        recovery_index += 1


# ----------------------------------------------------------------------
# 11. IDENTIFY UNMATCHED LOSS / RECOVERY EVENTS
# ----------------------------------------------------------------------

matched_loss_ids = set(
    episode[
        "loss_event_id"
    ]
    for episode in episode_records
)

matched_recovery_ids = set(
    episode[
        "recovery_event_id"
    ]
    for episode in episode_records
)

unmatched_losses = loss_events[
    ~loss_events[
        "availability_event_id"
    ].isin(
        matched_loss_ids
    )
].copy()

unmatched_recoveries = recovery_events[
    ~recovery_events[
        "availability_event_id"
    ].isin(
        matched_recovery_ids
    )
].copy()

print(
    f"Complete availability episodes : "
    f"{len(episode_records):,}"
)

print(
    f"Unmatched LOSS events           : "
    f"{len(unmatched_losses):,}"
)

print(
    f"Unmatched RECOVERY events       : "
    f"{len(unmatched_recoveries):,}"
)


# ----------------------------------------------------------------------
# 12. CREATE EPISODE DATAFRAME
# ----------------------------------------------------------------------

availability_episodes = pd.DataFrame(
    episode_records
)

if availability_episodes.empty:

    availability_episodes = pd.DataFrame(
        columns=[
            "availability_episode_id",
            "loss_event_id",
            "recovery_event_id",
            "loss_timestamp",
            "recovery_timestamp",
            "loss_state",
            "recovery_state",
            "unavailable_duration_seconds",
            "unavailable_duration_minutes",
            "unavailable_duration_hours",
            "episode_status"
        ]
    )


# ----------------------------------------------------------------------
# 13. AVAILABILITY DURATION STATISTICS
# ----------------------------------------------------------------------

print()
print("CALCULATING AVAILABILITY DURATION STATISTICS")
print("-" * 70)

if not availability_episodes.empty:

    duration_series = (
        availability_episodes[
            "unavailable_duration_seconds"
        ]
    )

    duration_summary = pd.DataFrame(
        [
            {
                "metric": "episode_count",
                "value": len(duration_series)
            },
            {
                "metric": "mean_duration_seconds",
                "value": duration_series.mean()
            },
            {
                "metric": "median_duration_seconds",
                "value": duration_series.median()
            },
            {
                "metric": "minimum_duration_seconds",
                "value": duration_series.min()
            },
            {
                "metric": "maximum_duration_seconds",
                "value": duration_series.max()
            },
            {
                "metric": "standard_deviation_seconds",
                "value": duration_series.std()
            },
            {
                "metric": "q25_duration_seconds",
                "value": duration_series.quantile(0.25)
            },
            {
                "metric": "q75_duration_seconds",
                "value": duration_series.quantile(0.75)
            },
            {
                "metric": "total_unavailable_seconds",
                "value": duration_series.sum()
            },
            {
                "metric": "total_unavailable_hours",
                "value": duration_series.sum() / 3600
            }
        ]
    )

else:

    duration_summary = pd.DataFrame(
        columns=[
            "metric",
            "value"
        ]
    )

print(
    duration_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. DURATION DISTRIBUTION
# ----------------------------------------------------------------------

print()
print("AVAILABILITY DURATION DISTRIBUTION")
print("-" * 70)

if not availability_episodes.empty:

    duration_bins = [
        -np.inf,
        1,
        5,
        10,
        30,
        60,
        300,
        600,
        1800,
        3600,
        np.inf
    ]

    duration_labels = [
        "<= 1 sec",
        "1-5 sec",
        "5-10 sec",
        "10-30 sec",
        "30-60 sec",
        "1-5 min",
        "5-10 min",
        "10-30 min",
        "30-60 min",
        "> 60 min"
    ]

    availability_episodes[
        "duration_category"
    ] = pd.cut(
        availability_episodes[
            "unavailable_duration_seconds"
        ],
        bins=duration_bins,
        labels=duration_labels,
        include_lowest=True
    )

    duration_distribution = (
        availability_episodes[
            "duration_category"
        ]
        .value_counts(
            sort=False
        )
        .reset_index()
    )

    duration_distribution.columns = [
        "duration_category",
        "episode_count"
    ]

    duration_distribution[
        "episode_share_percent"
    ] = (
        duration_distribution[
            "episode_count"
        ]
        /
        len(availability_episodes)
        *
        100
    )

    print(
        duration_distribution.to_string(
            index=False
        )
    )

else:

    duration_distribution = pd.DataFrame(
        columns=[
            "duration_category",
            "episode_count",
            "episode_share_percent"
        ]
    )


# ----------------------------------------------------------------------
# 15. STEP 26 RECONCILIATION
# ----------------------------------------------------------------------

print()
print("RECONCILING WITH STEP 26")
print("-" * 70)

step26_df = pd.read_csv(
    STEP26_FILE,
    low_memory=False
)

print(
    f"Step 26 records loaded : "
    f"{len(step26_df):,}"
)

print()
print("Step 26 columns:")

print(
    ", ".join(
        step26_df.columns
    )
)


# ----------------------------------------------------------------------
# 16. NORMALISE STEP 26 TIMESTAMPS
# ----------------------------------------------------------------------

timestamp_candidates = [
    column
    for column in step26_df.columns
    if (
        "timestamp" in column.lower()
        or
        "time" in column.lower()
    )
]

for column in timestamp_candidates:

    try:

        converted = pd.to_datetime(
            step26_df[column],
            errors="coerce",
            utc=True
        )

        valid_count = (
            converted.notna().sum()
        )

        if valid_count > 0:

            step26_df[
                column
            ] = converted

    except Exception:

        pass


# ----------------------------------------------------------------------
# 17. STEP 26 STRUCTURE ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING STEP 26 STRUCTURE")
print("-" * 70)

step26_structure_records = []

for column in step26_df.columns:

    step26_structure_records.append(
        {
            "column": column,

            "data_type":
                str(
                    step26_df[column].dtype
                ),

            "record_count":
                len(step26_df),

            "non_null_count":
                int(
                    step26_df[column]
                    .notna()
                    .sum()
                ),

            "unique_values":
                int(
                    step26_df[column]
                    .nunique(
                        dropna=True
                    )
                )
        }
    )

step26_structure = pd.DataFrame(
    step26_structure_records
)

print(
    step26_structure.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 18. RECONCILIATION SUMMARY
# ----------------------------------------------------------------------

print()
print("BUILDING RECONCILIATION SUMMARY")
print("-" * 70)

step28_event_count = len(
    availability_events
)

step28_loss_count = loss_count

step28_recovery_count = recovery_count

step29_episode_count = len(
    availability_episodes
)

step29_unmatched_loss_count = len(
    unmatched_losses
)

step29_unmatched_recovery_count = len(
    unmatched_recoveries
)

step26_record_count = len(
    step26_df
)

if (
    step28_loss_count
    ==
    step28_recovery_count
    ==
    step29_episode_count
):

    episode_integrity = "PASSED"

else:

    episode_integrity = "WARNING"


if (
    step28_event_count
    ==
    step26_record_count
):

    step26_count_match = "MATCHED"

else:

    step26_count_match = "MISMATCH"


reconciliation_records = [
    {
        "metric":
            "raw_event_records",

        "step26_value":
            np.nan,

        "step28_value":
            len(df),

        "step29_value":
            len(df),

        "status":
            "REFERENCE"
    },

    {
        "metric":
            "availability_events",

        "step26_value":
            step26_record_count,

        "step28_value":
            step28_event_count,

        "step29_value":
            step28_event_count,

        "status":
            step26_count_match
    },

    {
        "metric":
            "availability_loss_events",

        "step26_value":
            np.nan,

        "step28_value":
            step28_loss_count,

        "step29_value":
            step28_loss_count,

        "status":
            "CALCULATED"
    },

    {
        "metric":
            "availability_recovery_events",

        "step26_value":
            np.nan,

        "step28_value":
            step28_recovery_count,

        "step29_value":
            step28_recovery_count,

        "status":
            "CALCULATED"
    },

    {
        "metric":
            "complete_availability_episodes",

        "step26_value":
            step26_record_count,

        "step28_value":
            step28_loss_count,

        "step29_value":
            step29_episode_count,

        "status":
            episode_integrity
    },

    {
        "metric":
            "unmatched_loss_events",

        "step26_value":
            np.nan,

        "step28_value":
            np.nan,

        "step29_value":
            step29_unmatched_loss_count,

        "status":
            (
                "PASSED"
                if step29_unmatched_loss_count == 0
                else "WARNING"
            )
    },

    {
        "metric":
            "unmatched_recovery_events",

        "step26_value":
            np.nan,

        "step28_value":
            np.nan,

        "step29_value":
            step29_unmatched_recovery_count,

        "status":
            (
                "PASSED"
                if step29_unmatched_recovery_count == 0
                else "WARNING"
            )
    }
]

event_reconciliation = pd.DataFrame(
    reconciliation_records
)

print(
    event_reconciliation.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 19. EVENT INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING EVENT INTEGRITY TESTS")
print("-" * 70)

integrity_tests = []

# Test 1
integrity_tests.append(
    {
        "test":
            "All availability timestamps valid",

        "result":
            (
                invalid_timestamps == 0
            ),

        "details":
            f"{invalid_timestamps:,} invalid timestamps"
    }
)

# Test 2
integrity_tests.append(
    {
        "test":
            "LOSS and RECOVERY counts balanced",

        "result":
            (
                loss_count
                ==
                recovery_count
            ),

        "details":
            (
                f"LOSS={loss_count:,}; "
                f"RECOVERY={recovery_count:,}"
            )
    }
)

# Test 3
integrity_tests.append(
    {
        "test":
            "Every LOSS has a matching RECOVERY",

        "result":
            (
                step29_unmatched_loss_count
                ==
                0
            ),

        "details":
            (
                f"{step29_unmatched_loss_count:,} "
                "unmatched LOSS events"
            )
    }
)

# Test 4
integrity_tests.append(
    {
        "test":
            "Every RECOVERY has a matching LOSS",

        "result":
            (
                step29_unmatched_recovery_count
                ==
                0
            ),

        "details":
            (
                f"{step29_unmatched_recovery_count:,} "
                "unmatched RECOVERY events"
            )
    }
)

# Test 5
integrity_tests.append(
    {
        "test":
            "All episode durations positive",

        "result":
            (
                availability_episodes.empty
                or
                (
                    availability_episodes[
                        "unavailable_duration_seconds"
                    ]
                    >
                    0
                ).all()
            ),

        "details":
            "Duration must be greater than zero"
    }
)

# Test 6
integrity_tests.append(
    {
        "test":
            "Episodes equal LOSS events",

        "result":
            (
                step29_episode_count
                ==
                step28_loss_count
            ),

        "details":
            (
                f"Episodes={step29_episode_count:,}; "
                f"LOSS={step28_loss_count:,}"
            )
    }
)

event_integrity = pd.DataFrame(
    integrity_tests
)

event_integrity[
    "status"
] = np.where(
    event_integrity[
        "result"
    ],
    "PASSED",
    "WARNING"
)

print(
    event_integrity[
        [
            "test",
            "status",
            "details"
        ]
    ]
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 20. TOP 20 LONGEST UNAVAILABLE EPISODES
# ----------------------------------------------------------------------

print()
print("TOP 20 LONGEST UNAVAILABLE EPISODES")
print("-" * 70)

if not availability_episodes.empty:

    top_longest = (
        availability_episodes
        .sort_values(
            "unavailable_duration_seconds",
            ascending=False
        )
        .head(20)
    )

    print(
        top_longest[
            [
                "availability_episode_id",
                "loss_event_id",
                "recovery_event_id",
                "loss_timestamp",
                "recovery_timestamp",
                "unavailable_duration_seconds",
                "unavailable_duration_minutes",
                "episode_status"
            ]
        ]
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 21. TOP 20 SHORTEST UNAVAILABLE EPISODES
# ----------------------------------------------------------------------

print()
print("TOP 20 SHORTEST UNAVAILABLE EPISODES")
print("-" * 70)

if not availability_episodes.empty:

    top_shortest = (
        availability_episodes
        .sort_values(
            "unavailable_duration_seconds",
            ascending=True
        )
        .head(20)
    )

    print(
        top_shortest[
            [
                "availability_episode_id",
                "loss_event_id",
                "recovery_event_id",
                "loss_timestamp",
                "recovery_timestamp",
                "unavailable_duration_seconds",
                "unavailable_duration_minutes",
                "episode_status"
            ]
        ]
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 22. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 29 ANALYTICAL DATASETS")
print("-" * 70)

event_reconciliation.to_csv(
    EVENT_RECONCILIATION_FILE,
    index=False
)

availability_episodes.to_csv(
    AVAILABILITY_EPISODES_FILE,
    index=False
)

duration_summary.to_csv(
    AVAILABILITY_DURATION_SUMMARY_FILE,
    index=False
)

event_integrity.to_csv(
    EVENT_INTEGRITY_FILE,
    index=False
)


# ----------------------------------------------------------------------
# 23. GENERATE TEXT SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING RECONCILIATION SUMMARY")
print("-" * 70)

with open(
    RECONCILIATION_SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 AVAILABILITY EVENT RECONCILIATION "
        "& DURATION ANALYSIS\n"
    )

    report.write(
        "=" * 70 + "\n\n"
    )

    # --------------------------------------------------------------
    # Dataset
    # --------------------------------------------------------------

    report.write(
        "DATASET\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Raw records analysed        : "
        f"{len(df):,}\n"
    )

    report.write(
        f"Invalid timestamps removed  : "
        f"{invalid_timestamps:,}\n"
    )

    report.write(
        f"Availability records        : "
        f"{len(availability_df):,}\n"
    )

    report.write(
        "\n"
    )

    # --------------------------------------------------------------
    # Events
    # --------------------------------------------------------------

    report.write(
        "AVAILABILITY EVENTS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Total availability events   : "
        f"{step28_event_count:,}\n"
    )

    report.write(
        f"LOSS events                 : "
        f"{step28_loss_count:,}\n"
    )

    report.write(
        f"RECOVERY events             : "
        f"{step28_recovery_count:,}\n"
    )

    report.write(
        f"Complete episodes           : "
        f"{step29_episode_count:,}\n"
    )

    report.write(
        "\n"
    )

    # --------------------------------------------------------------
    # Step 26
    # --------------------------------------------------------------

    report.write(
        "STEP 26 RECONCILIATION\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Step 26 records             : "
        f"{step26_record_count:,}\n"
    )

    report.write(
        f"Step 28 events              : "
        f"{step28_event_count:,}\n"
    )

    report.write(
        f"Step 26 count comparison    : "
        f"{step26_count_match}\n"
    )

    report.write(
        "\n"
    )

    # --------------------------------------------------------------
    # Integrity
    # --------------------------------------------------------------

    report.write(
        "EVENT INTEGRITY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        event_integrity[
            [
                "test",
                "status"
            ]
        ]
        .to_string(
            index=False
        )
    )

    report.write(
        "\n\n"
    )

    # --------------------------------------------------------------
    # Duration statistics
    # --------------------------------------------------------------

    report.write(
        "AVAILABILITY DURATION STATISTICS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        duration_summary.to_string(
            index=False
        )
    )

    report.write(
        "\n\n"
    )

    # --------------------------------------------------------------
    # Duration distribution
    # --------------------------------------------------------------

    report.write(
        "AVAILABILITY DURATION DISTRIBUTION\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        duration_distribution.to_string(
            index=False
        )
    )

    report.write(
        "\n\n"
    )

    # --------------------------------------------------------------
    # Longest episodes
    # --------------------------------------------------------------

    report.write(
        "TOP 20 LONGEST UNAVAILABLE EPISODES\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    if not availability_episodes.empty:

        report.write(
            top_longest[
                [
                    "availability_episode_id",
                    "loss_event_id",
                    "recovery_event_id",
                    "loss_timestamp",
                    "recovery_timestamp",
                    "unavailable_duration_seconds",
                    "unavailable_duration_minutes"
                ]
            ]
            .to_string(
                index=False
            )
        )

    report.write(
        "\n\n"
    )

    # --------------------------------------------------------------
    # Interpretation
    # --------------------------------------------------------------

    report.write(
        "INTERPRETATION NOTE\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        "Step 29 treats an availability LOSS followed by a "
        "subsequent availability RECOVERY as one complete "
        "unavailability episode. The elapsed time between those "
        "events is interpreted as the duration of the unavailable "
        "episode.\n\n"
    )

    report.write(
        "The Step 26 and Step 28 record counts are reported "
        "separately because a numerical mismatch does not by "
        "itself establish that either step is incorrect. The "
        "underlying definitions and aggregation levels must be "
        "examined before the datasets are treated as equivalent.\n\n"
    )

    report.write(
        "The availability duration analysis describes observed "
        "temporal behaviour. It does not establish the cause of "
        "availability losses or recoveries.\n"
    )


# ----------------------------------------------------------------------
# 24. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 AVAILABILITY EVENT RECONCILIATION COMPLETE")
print("=" * 70)

print()

print(
    f"Raw records analysed          : "
    f"{len(df):,}"
)

print(
    f"Availability events           : "
    f"{step28_event_count:,}"
)

print(
    f"Availability-loss events      : "
    f"{step28_loss_count:,}"
)

print(
    f"Availability-recovery events  : "
    f"{step28_recovery_count:,}"
)

print(
    f"Complete availability episodes: "
    f"{step29_episode_count:,}"
)

print(
    f"Unmatched LOSS events         : "
    f"{step29_unmatched_loss_count:,}"
)

print(
    f"Unmatched RECOVERY events     : "
    f"{step29_unmatched_recovery_count:,}"
)

print(
    f"Step 26 records               : "
    f"{step26_record_count:,}"
)

print(
    f"Step 26 count comparison      : "
    f"{step26_count_match}"
)

if not availability_episodes.empty:

    print(
        f"Mean unavailable duration     : "
        f"{duration_series.mean():.3f} seconds"
    )

    print(
        f"Median unavailable duration   : "
        f"{duration_series.median():.3f} seconds"
    )

    print(
        f"Maximum unavailable duration  : "
        f"{duration_series.max():.3f} seconds"
    )

    print(
        f"Total unavailable time        : "
        f"{duration_series.sum() / 3600:.3f} hours"
    )

print()

print("OUTPUT DATASETS")
print("-" * 70)

print(
    EVENT_RECONCILIATION_FILE
)

print(
    AVAILABILITY_EPISODES_FILE
)

print(
    AVAILABILITY_DURATION_SUMMARY_FILE
)

print(
    EVENT_INTEGRITY_FILE
)

print(
    RECONCILIATION_SUMMARY_FILE
)

print()

print("=" * 70)
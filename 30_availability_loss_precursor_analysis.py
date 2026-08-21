import os
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 AVAILABILITY LOSS PRECURSOR ANALYSIS
# STEP 30
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 AVAILABILITY LOSS PRECURSOR ANALYSIS")
print("STEP 30")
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

AVAILABILITY_EPISODES_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_episodes.csv"
)

AVAILABILITY_RECONCILIATION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_event_reconciliation.csv"
)

COMBINED_RAW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_combined_raw_events.csv"
)


# ----------------------------------------------------------------------
# 3. OUTPUT FILES
# ----------------------------------------------------------------------

PRECURSOR_EVENTS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

PRECURSOR_SIGNAL_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_precursor_signal_summary.csv"
)

PRECURSOR_WINDOW_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_precursor_window_summary.csv"
)

PRECURSOR_INTEGRITY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_loss_precursor_integrity.csv"
)

PRECURSOR_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_loss_precursor_summary.txt"
)


# ----------------------------------------------------------------------
# 4. ANALYSIS WINDOWS
# ----------------------------------------------------------------------

# We investigate machine activity before each availability LOSS.

WINDOWS_SECONDS = [
    1,
    5,
    10,
    30,
    60,
    300
]


# ----------------------------------------------------------------------
# 5. VERIFY STEP 29 INPUT
# ----------------------------------------------------------------------

print()
print("VERIFYING STEP 29 INPUT")
print("-" * 70)


if not os.path.exists(
    AVAILABILITY_EPISODES_FILE
):

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Step 29 availability episodes file "
        "was not found:"
    )
    print(
        AVAILABILITY_EPISODES_FILE
    )

    raise SystemExit(1)


print(
    "Found:",
    os.path.basename(
        AVAILABILITY_EPISODES_FILE
    )
)


# ----------------------------------------------------------------------
# 6. LOAD STEP 29 EPISODES
# ----------------------------------------------------------------------

print()
print("LOADING STEP 29 AVAILABILITY EPISODES")
print("-" * 70)


episodes = pd.read_csv(
    AVAILABILITY_EPISODES_FILE,
    low_memory=False
)


print(
    f"Episode records loaded : "
    f"{len(episodes):,}"
)


print(
    "Columns:"
)


print(
    ", ".join(
        episodes.columns
    )
)


# ----------------------------------------------------------------------
# 7. NORMALISE EPISODE TIMESTAMPS
# ----------------------------------------------------------------------

print()
print("NORMALISING EPISODE TIMESTAMPS")
print("-" * 70)


episodes[
    "loss_timestamp"
] = pd.to_datetime(
    episodes[
        "loss_timestamp"
    ],
    errors="coerce",
    utc=True
)


episodes[
    "recovery_timestamp"
] = pd.to_datetime(
    episodes[
        "recovery_timestamp"
    ],
    errors="coerce",
    utc=True
)


invalid_loss_timestamps = int(
    episodes[
        "loss_timestamp"
    ]
    .isna()
    .sum()
)


invalid_recovery_timestamps = int(
    episodes[
        "recovery_timestamp"
    ]
    .isna()
    .sum()
)


print(
    f"Invalid LOSS timestamps     : "
    f"{invalid_loss_timestamps:,}"
)


print(
    f"Invalid RECOVERY timestamps : "
    f"{invalid_recovery_timestamps:,}"
)


episodes = episodes.dropna(
    subset=[
        "loss_timestamp"
    ]
).copy()


# ----------------------------------------------------------------------
# 8. IDENTIFY LOSS EVENTS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING AVAILABILITY LOSS EVENTS")
print("-" * 70)


loss_events = episodes[
    [
        "availability_episode_id",
        "loss_event_id",
        "loss_timestamp",
        "recovery_timestamp",
        "unavailable_duration_seconds",
        "unavailable_duration_minutes",
        "unavailable_duration_hours"
    ]
].copy()


loss_events = (
    loss_events
    .sort_values(
        "loss_timestamp"
    )
    .reset_index(
        drop=True
    )
)


print(
    f"Availability LOSS events : "
    f"{len(loss_events):,}"
)


# ----------------------------------------------------------------------
# 9. INVENTORY ANALYSIS DIRECTORY
# ----------------------------------------------------------------------

print()
print("INVENTORYING ANALYSIS DIRECTORY")
print("-" * 70)


analysis_files = []


for filename in sorted(
    os.listdir(
        ANALYSIS_DIR
    )
):

    file_path = os.path.join(
        ANALYSIS_DIR,
        filename
    )


    if os.path.isfile(
        file_path
    ):

        analysis_files.append(
            {
                "filename":
                    filename,

                "extension":
                    os.path.splitext(
                        filename
                    )[1].lower(),

                "size_mb":
                    os.path.getsize(
                        file_path
                    )
                    /
                    (
                        1024
                        *
                        1024
                    )
            }
        )


analysis_inventory = pd.DataFrame(
    analysis_files
)


print(
    f"Files discovered : "
    f"{len(analysis_inventory):,}"
)


if not analysis_inventory.empty:

    print()

    print(
        analysis_inventory[
            [
                "filename",
                "extension",
                "size_mb"
            ]
        ]
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 10. VERIFY RAW EVENT DATA
# ----------------------------------------------------------------------

print()
print("VERIFYING RAW EVENT DATA")
print("-" * 70)


if not os.path.exists(
    COMBINED_RAW_FILE
):

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Combined raw event file was not found:"
    )
    print(
        COMBINED_RAW_FILE
    )

    raise SystemExit(1)


print(
    "Found:",
    os.path.basename(
        COMBINED_RAW_FILE
    )
)


# ----------------------------------------------------------------------
# 11. LOAD RAW EVENT DATA
# ----------------------------------------------------------------------

print()
print("LOADING RAW EVENT DATA")
print("-" * 70)


raw_events = pd.read_csv(
    COMBINED_RAW_FILE,
    low_memory=False
)


print(
    f"Raw records loaded : "
    f"{len(raw_events):,}"
)


print(
    "Columns:"
)


print(
    ", ".join(
        raw_events.columns
    )
)


# ----------------------------------------------------------------------
# 12. NORMALISE RAW TIMESTAMPS
# ----------------------------------------------------------------------

print()
print("NORMALISING RAW EVENT TIMESTAMPS")
print("-" * 70)


raw_events[
    "timestamp"
] = pd.to_datetime(
    raw_events[
        "timestamp"
    ],
    format="mixed",
    errors="coerce",
    utc=True
)


invalid_raw_timestamps = int(
    raw_events[
        "timestamp"
    ]
    .isna()
    .sum()
)


print(
    f"Invalid raw timestamps : "
    f"{invalid_raw_timestamps:,}"
)


raw_events = raw_events.dropna(
    subset=[
        "timestamp"
    ]
).copy()


# ----------------------------------------------------------------------
# 13. BASIC RAW EVENT INVENTORY
# ----------------------------------------------------------------------

print()
print("BUILDING RAW SIGNAL INVENTORY")
print("-" * 70)


if "signal" not in raw_events.columns:

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Required column 'signal' was not "
        "found in raw event data."
    )

    raise SystemExit(1)


signal_inventory = (
    raw_events[
        "signal"
    ]
    .value_counts()
    .reset_index()
)


signal_inventory.columns = [
    "signal",
    "record_count"
]


print(
    f"Unique signals : "
    f"{len(signal_inventory):,}"
)


print()

print(
    signal_inventory
    .head(50)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. SORT RAW EVENTS
# ----------------------------------------------------------------------

print()
print("SORTING RAW EVENTS")
print("-" * 70)


raw_events = (
    raw_events
    .sort_values(
        "timestamp"
    )
    .reset_index(
        drop=True
    )
)


# ----------------------------------------------------------------------
# 15. CREATE RAW EVENT ID
# ----------------------------------------------------------------------

raw_events[
    "raw_event_id"
] = (
    raw_events.index
    +
    1
)


# ----------------------------------------------------------------------
# 16. PRECURSOR EVENT EXTRACTION
#
# For every availability LOSS:
#
#   LOSS timestamp
#          |
#          |---- 1 second
#          |---- 5 seconds
#          |---- 10 seconds
#          |---- 30 seconds
#          |---- 60 seconds
#          |---- 300 seconds
#          |
#          v
#     preceding events
#
# We exclude the availability signal itself because the LOSS
# is already the target event.
# ----------------------------------------------------------------------

print()
print("EXTRACTING PRECURSOR EVENTS")
print("-" * 70)


non_availability_events = raw_events[
    raw_events[
        "signal"
    ]
    !=
    "avail"
].copy()


print(
    f"Non-availability events available : "
    f"{len(non_availability_events):,}"
)


precursor_records = []


for index, loss_row in loss_events.iterrows():

    loss_time = loss_row[
        "loss_timestamp"
    ]


    # --------------------------------------------------------------
    # Examine the largest window once.
    # Smaller windows are derived from it.
    # --------------------------------------------------------------

    earliest_time = (
        loss_time
        -
        pd.Timedelta(
            seconds=max(
                WINDOWS_SECONDS
            )
        )
    )


    candidate_events = (
        non_availability_events[
            (
                non_availability_events[
                    "timestamp"
                ]
                >=
                earliest_time
            )
            &
            (
                non_availability_events[
                    "timestamp"
                ]
                <
                loss_time
            )
        ]
        .copy()
    )


    if candidate_events.empty:

        continue


    for _, event_row in candidate_events.iterrows():

        seconds_before_loss = (
            loss_time
            -
            event_row[
                "timestamp"
            ]
        ).total_seconds()


        for window_seconds in WINDOWS_SECONDS:

            if (
                seconds_before_loss
                <=
                window_seconds
            ):

                precursor_records.append(
                    {
                        "availability_episode_id":
                            int(
                                loss_row[
                                    "availability_episode_id"
                                ]
                            ),

                        "loss_event_id":
                            int(
                                loss_row[
                                    "loss_event_id"
                                ]
                            ),

                        "loss_timestamp":
                            loss_time,

                        "raw_event_id":
                            int(
                                event_row[
                                    "raw_event_id"
                                ]
                            ),

                        "event_timestamp":
                            event_row[
                                "timestamp"
                            ],

                        "signal":
                            event_row[
                                "signal"
                            ],

                        "value":
                            event_row[
                                "value"
                            ],

                        "signal_type":
                            event_row[
                                "signal_type"
                            ],

                        "seconds_before_loss":
                            seconds_before_loss,

                        "precursor_window_seconds":
                            window_seconds
                    }
                )


print(
    f"Precursor records generated : "
    f"{len(precursor_records):,}"
)


# ----------------------------------------------------------------------
# 17. CREATE PRECURSOR DATAFRAME
# ----------------------------------------------------------------------

precursor_events = pd.DataFrame(
    precursor_records
)


if precursor_events.empty:

    precursor_events = pd.DataFrame(
        columns=[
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
    )


# ----------------------------------------------------------------------
# 18. PRECURSOR SIGNAL SUMMARY
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR SIGNAL SUMMARY")
print("-" * 70)


if not precursor_events.empty:

    signal_summary = (
        precursor_events
        .groupby(
            [
                "precursor_window_seconds",
                "signal"
            ],
            as_index=False
        )
        .agg(
            precursor_event_count=(
                "raw_event_id",
                "count"
            ),

            loss_events_with_precursor=(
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
    )


    signal_summary[
        "loss_event_coverage_percent"
    ] = (
        signal_summary[
            "loss_events_with_precursor"
        ]
        /
        len(loss_events)
        *
        100
    )


    signal_summary = (
        signal_summary
        .sort_values(
            [
                "precursor_window_seconds",
                "loss_event_coverage_percent",
                "precursor_event_count"
            ],
            ascending=[
                True,
                False,
                False
            ]
        )
        .reset_index(
            drop=True
        )
    )


else:

    signal_summary = pd.DataFrame(
        columns=[
            "precursor_window_seconds",
            "signal",
            "precursor_event_count",
            "loss_events_with_precursor",
            "mean_seconds_before_loss",
            "median_seconds_before_loss",
            "loss_event_coverage_percent"
        ]
    )


print(
    signal_summary
    .head(50)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 19. PRECURSOR WINDOW SUMMARY
# ----------------------------------------------------------------------

print()
print("BUILDING PRECURSOR WINDOW SUMMARY")
print("-" * 70)


window_summary_records = []


for window_seconds in WINDOWS_SECONDS:

    window_data = precursor_events[
        precursor_events[
            "precursor_window_seconds"
        ]
        ==
        window_seconds
    ]


    loss_events_with_precursors = (
        window_data[
            "loss_event_id"
        ]
        .nunique()
    )


    unique_signals = (
        window_data[
            "signal"
        ]
        .nunique()
    )


    total_precursor_events = (
        len(window_data)
    )


    window_summary_records.append(
        {
            "precursor_window_seconds":
                window_seconds,

            "precursor_window_minutes":
                window_seconds / 60,

            "total_precursor_events":
                total_precursor_events,

            "loss_events_with_precursors":
                loss_events_with_precursors,

            "loss_event_coverage_percent":
                (
                    loss_events_with_precursors
                    /
                    len(loss_events)
                    *
                    100
                ),

            "unique_precursor_signals":
                unique_signals
        }
    )


window_summary = pd.DataFrame(
    window_summary_records
)


print(
    window_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 20. EVENT INTEGRITY TESTS
# ----------------------------------------------------------------------

print()
print("RUNNING PRECURSOR INTEGRITY TESTS")
print("-" * 70)


integrity_tests = []


# Test 1
integrity_tests.append(
    {
        "test":
            "All LOSS timestamps valid",

        "result":
            (
                invalid_loss_timestamps
                ==
                0
            ),

        "details":
            (
                f"{invalid_loss_timestamps:,} "
                "invalid LOSS timestamps"
            )
    }
)


# Test 2
integrity_tests.append(
    {
        "test":
            "All raw timestamps valid",

        "result":
            (
                invalid_raw_timestamps
                ==
                0
            ),

        "details":
            (
                f"{invalid_raw_timestamps:,} "
                "invalid raw timestamps"
            )
    }
)


# Test 3
integrity_tests.append(
    {
        "test":
            "No precursor occurs after LOSS",

        "result":
            (
                precursor_events.empty
                or
                (
                    precursor_events[
                        "seconds_before_loss"
                    ]
                    >
                    0
                ).all()
            ),

        "details":
            "Precursor events must occur before LOSS"
    }
)


# Test 4
integrity_tests.append(
    {
        "test":
            "All precursor events belong to known LOSS events",

        "result":
            (
                precursor_events.empty
                or
                precursor_events[
                    "loss_event_id"
                ]
                .isin(
                    loss_events[
                        "loss_event_id"
                    ]
                )
                .all()
            ),

        "details":
            "Every precursor must map to a Step 29 LOSS event"
    }
)


# Test 5
integrity_tests.append(
    {
        "test":
            "Availability signal excluded from precursors",

        "result":
            (
                precursor_events.empty
                or
                (
                    precursor_events[
                        "signal"
                    ]
                    !=
                    "avail"
                ).all()
            ),

        "details":
            "Target availability signal must not be counted as a precursor"
    }
)


# Test 6
integrity_tests.append(
    {
        "test":
            "All precursor windows valid",

        "result":
            (
                precursor_events.empty
                or
                precursor_events[
                    "precursor_window_seconds"
                ]
                .isin(
                    WINDOWS_SECONDS
                )
                .all()
            ),

        "details":
            (
                "Only configured precursor windows "
                "are permitted"
            )
    }
)


precursor_integrity = pd.DataFrame(
    integrity_tests
)


precursor_integrity[
    "status"
] = np.where(
    precursor_integrity[
        "result"
    ],
    "PASSED",
    "WARNING"
)


print(
    precursor_integrity[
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
# 21. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STEP 30 ANALYTICAL DATASETS")
print("-" * 70)


precursor_events.to_csv(
    PRECURSOR_EVENTS_FILE,
    index=False
)


signal_summary.to_csv(
    PRECURSOR_SIGNAL_SUMMARY_FILE,
    index=False
)


window_summary.to_csv(
    PRECURSOR_WINDOW_SUMMARY_FILE,
    index=False
)


precursor_integrity.to_csv(
    PRECURSOR_INTEGRITY_FILE,
    index=False
)


# ----------------------------------------------------------------------
# 22. GENERATE TEXT SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING PRECURSOR ANALYSIS SUMMARY")
print("-" * 70)


with open(
    PRECURSOR_SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 AVAILABILITY LOSS PRECURSOR ANALYSIS\n"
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
        f"Raw records analysed       : "
        f"{len(raw_events):,}\n"
    )

    report.write(
        f"Availability LOSS events  : "
        f"{len(loss_events):,}\n"
    )

    report.write(
        f"Unique signals             : "
        f"{len(signal_inventory):,}\n"
    )

    report.write(
        f"Precursor records          : "
        f"{len(precursor_events):,}\n"
    )

    report.write(
        "\n"
    )


    # --------------------------------------------------------------
    # Windows
    # --------------------------------------------------------------

    report.write(
        "PRECURSOR WINDOW SUMMARY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        window_summary.to_string(
            index=False
        )
    )

    report.write(
        "\n\n"
    )


    # --------------------------------------------------------------
    # Top precursor signals
    # --------------------------------------------------------------

    report.write(
        "TOP PRECURSOR SIGNALS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not signal_summary.empty:

        report.write(
            signal_summary
            .head(100)
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No precursor events identified."
        )


    report.write(
        "\n\n"
    )


    # --------------------------------------------------------------
    # Integrity
    # --------------------------------------------------------------

    report.write(
        "PRECURSOR INTEGRITY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        precursor_integrity[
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
        "Step 30 examines machine event activity occurring "
        "before observed availability LOSS events. A precursor "
        "is defined as a non-availability event occurring within "
        "one of the configured time windows before an availability "
        "LOSS.\n\n"
    )

    report.write(
        "Precursor frequency and coverage describe temporal "
        "association with availability LOSS. They do not by "
        "themselves establish causation or root cause.\n\n"
    )

    report.write(
        "Signals appearing frequently before availability LOSS "
        "should therefore be treated as candidate precursor "
        "signals for subsequent investigation.\n"
    )


# ----------------------------------------------------------------------
# 23. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 AVAILABILITY LOSS PRECURSOR ANALYSIS COMPLETE")
print("=" * 70)

print()

print(
    f"Raw records analysed       : "
    f"{len(raw_events):,}"
)

print(
    f"Availability LOSS events  : "
    f"{len(loss_events):,}"
)

print(
    f"Unique signals             : "
    f"{len(signal_inventory):,}"
)

print(
    f"Precursor records          : "
    f"{len(precursor_events):,}"
)


print()
print("OUTPUT DATASETS")
print("-" * 70)

print(
    PRECURSOR_EVENTS_FILE
)

print(
    PRECURSOR_SIGNAL_SUMMARY_FILE
)

print(
    PRECURSOR_WINDOW_SUMMARY_FILE
)

print(
    PRECURSOR_INTEGRITY_FILE
)

print(
    PRECURSOR_SUMMARY_FILE
)

print()
print("=" * 70)
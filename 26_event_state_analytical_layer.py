import os
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 EVENT / STATE ANALYTICAL LAYER
# STEP 26
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT / STATE ANALYTICAL LAYER")
print("STEP 26")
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

STATE_TRANSITIONS_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_machine_state_transitions.csv"
)

SIGNAL_PROFILE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_signal_profile.csv"
)


# ----------------------------------------------------------------------
# 3. OUTPUT FILES
# ----------------------------------------------------------------------

AVAILABILITY_TRANSITIONS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_transitions_analysis.csv"
)

ESTOP_AVAILABILITY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_estop_availability_analysis.csv"
)

MACHINE_STATE_TRANSITION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_machine_state_transition_analysis.csv"
)

SYNCHRONIZED_TRANSITIONS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_synchronized_state_transitions.csv"
)

EVENT_WINDOW_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_event_state_windows.csv"
)

ASSET_EVENT_CONTEXT_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_asset_event_context.csv"
)

STATE_AVAILABILITY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_state_availability_relationships.csv"
)

ANALYTICAL_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_event_state_analytical_summary.txt"
)


# ----------------------------------------------------------------------
# 4. VERIFY INPUTS
# ----------------------------------------------------------------------

print()
print("VERIFYING INPUT DATA")
print("-" * 70)


required_files = [
    COMBINED_RAW_FILE,
    STATE_TRANSITIONS_FILE,
    SIGNAL_PROFILE_FILE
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
# 5. LOAD COMBINED EVENTS
# ----------------------------------------------------------------------

print()
print("LOADING COMBINED EVENT DATA")
print("-" * 70)


df = pd.read_csv(
    COMBINED_RAW_FILE,
    low_memory=False
)


records_loaded_from_file = len(df)


print(
    f"Records loaded        : "
    f"{records_loaded_from_file:,}"
)

print(
    f"Columns               : "
    f"{', '.join(df.columns)}"
)


# ----------------------------------------------------------------------
# 6. VALIDATE EXPECTED INPUT SIZE
# ----------------------------------------------------------------------

print()
print("VALIDATING INPUT RECORD COUNT")
print("-" * 70)


try:

    signal_profile_reference = pd.read_csv(
        SIGNAL_PROFILE_FILE
    )

    expected_records = int(
        signal_profile_reference["records"].sum()
    )

    print(
        f"Expected records      : "
        f"{expected_records:,}"
    )

    print(
        f"Loaded records        : "
        f"{records_loaded_from_file:,}"
    )

    if records_loaded_from_file != expected_records:

        print()
        print("WARNING")
        print("-" * 70)
        print(
            "Loaded record count differs from "
            "the signal profile."
        )

        print(
            "The analytical layer will continue, "
            "but this discrepancy should be investigated."
        )

except Exception as e:

    expected_records = None

    print(
        "Could not validate expected record count:"
    )

    print(e)


# ----------------------------------------------------------------------
# 7. NORMALISE DATA TYPES
# ----------------------------------------------------------------------

print()
print("NORMALISING EVENT DATA")
print("-" * 70)


# ----------------------------------------------------------------------
# IMPORTANT:
#
# The combined file contains timestamps generated from pandas.
# We explicitly convert the column to string first and then parse
# individual timestamp values robustly.
# ----------------------------------------------------------------------

df["timestamp"] = (
    df["timestamp"]
    .astype(str)
    .str.strip()
)


df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True,
    format="mixed"
)


invalid_timestamp_count = int(
    df["timestamp"].isna().sum()
)


if invalid_timestamp_count > 0:

    print(
        f"Invalid timestamps removed : "
        f"{invalid_timestamp_count:,}"
    )

else:

    print(
        "Invalid timestamps removed : 0"
    )


df = df.dropna(
    subset=["timestamp"]
)


df["signal"] = (
    df["signal"]
    .astype(str)
    .str.strip()
)


df["value"] = (
    df["value"]
    .astype(str)
    .str.strip()
)


df = df.sort_values(
    "timestamp"
).reset_index(
    drop=True
)


print(
    f"Valid records        : "
    f"{len(df):,}"
)


# ----------------------------------------------------------------------
# 8. DATA COVERAGE
# ----------------------------------------------------------------------

print()
print("VALIDATING DATA COVERAGE")
print("-" * 70)


if not df.empty:

    first_timestamp = df["timestamp"].min()

    last_timestamp = df["timestamp"].max()

    print(
        f"First timestamp      : "
        f"{first_timestamp}"
    )

    print(
        f"Last timestamp       : "
        f"{last_timestamp}"
    )


# ----------------------------------------------------------------------
# 9. DEFINE IMPORTANT SIGNALS
# ----------------------------------------------------------------------

availability_signal = "avail"

estop_signal = "estop"


machine_state_signals = [
    "servo",
    "comms",
    "pneumatic",
    "hydraulic",
    "logic",
    "motion",
    "system",
    "execution",
    "mode",
    "program",
    "line",
    "move"
]


asset_event_signals = [
    "GFAgie01_asset_chg",
    "GFAgie01_asset_rem"
]


# ----------------------------------------------------------------------
# 10. CREATE PREVIOUS VALUES
# ----------------------------------------------------------------------

print()
print("BUILDING EVENT SEQUENCES")
print("-" * 70)


df["previous_value"] = (
    df.groupby("signal")["value"]
    .shift(1)
)


df["state_change"] = (
    df["previous_value"].notna()
    &
    (
        df["previous_value"]
        !=
        df["value"]
    )
)


# ----------------------------------------------------------------------
# 11. AVAILABILITY TRANSITIONS
# ----------------------------------------------------------------------

print()
print("ANALYSING AVAILABILITY TRANSITIONS")
print("-" * 70)


availability_df = df[
    df["signal"] == availability_signal
].copy()


availability_transitions = (
    availability_df[
        availability_df["state_change"]
    ]
    .groupby(
        [
            "previous_value",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="transition_count"
    )
)


availability_transitions["transition"] = (
    availability_transitions["previous_value"]
    + " -> "
    + availability_transitions["value"]
)


availability_transitions = (
    availability_transitions[
        [
            "previous_value",
            "value",
            "transition",
            "transition_count"
        ]
    ]
    .sort_values(
        "transition_count",
        ascending=False
    )
)


if availability_transitions.empty:

    print(
        "No availability transitions detected."
    )

else:

    print(
        availability_transitions.to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 12. ESTOP / AVAILABILITY RELATIONSHIP
# ----------------------------------------------------------------------

print()
print("ANALYSING ESTOP / AVAILABILITY RELATIONSHIP")
print("-" * 70)


# IMPORTANT:
#
# state_change is deliberately retained here.
#
# The previous version selected only timestamp and value and therefore
# caused the final summary to fail with:
#
# KeyError: 'state_change'
#
# ----------------------------------------------------------------------

estop_df = df[
    df["signal"] == estop_signal
][
    [
        "timestamp",
        "value",
        "previous_value",
        "state_change"
    ]
].copy().rename(
    columns={
        "value": "estop_value"
    }
)


availability_state_df = df[
    df["signal"] == availability_signal
][
    [
        "timestamp",
        "value"
    ]
].copy().rename(
    columns={
        "value": "availability_value"
    }
)


# ----------------------------------------------------------------------
# 13. AS-OF STATE MATCHING
#
# For each ESTOP event, determine the most recently observed
# availability state.
# ----------------------------------------------------------------------

if estop_df.empty:

    estop_availability = pd.DataFrame(
        columns=[
            "timestamp",
            "estop_value",
            "previous_value",
            "state_change",
            "availability_value"
        ]
    )

else:

    estop_availability = pd.merge_asof(
        estop_df.sort_values("timestamp"),
        availability_state_df.sort_values("timestamp"),
        on="timestamp",
        direction="backward"
    )


if not estop_availability.empty:

    estop_availability[
        "estop_availability_combination"
    ] = (
        estop_availability["estop_value"]
        + " | "
        +
        estop_availability[
            "availability_value"
        ].fillna("NO_PREVIOUS_STATE")
    )


    estop_availability_summary = (
        estop_availability
        .groupby(
            [
                "estop_value",
                "availability_value"
            ],
            dropna=False
        )
        .size()
        .reset_index(
            name="occurrences"
        )
        .sort_values(
            "occurrences",
            ascending=False
        )
    )

else:

    estop_availability_summary = pd.DataFrame(
        columns=[
            "estop_value",
            "availability_value",
            "occurrences"
        ]
    )


if estop_availability_summary.empty:

    print(
        "No ESTOP / availability observations detected."
    )

else:

    print(
        estop_availability_summary.to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 14. MACHINE STATE TRANSITION ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING MACHINE STATE TRANSITIONS")
print("-" * 70)


machine_states = df[
    df["signal"].isin(
        machine_state_signals
    )
].copy()


machine_state_transition_analysis = (
    machine_states[
        machine_states["state_change"]
    ]
    .groupby(
        [
            "signal",
            "previous_value",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="transition_count"
    )
    .sort_values(
        "transition_count",
        ascending=False
    )
)


if machine_state_transition_analysis.empty:

    print(
        "No machine-state transitions detected."
    )

else:

    print(
        machine_state_transition_analysis
        .head(25)
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 15. SYNCHRONIZED STATE TRANSITIONS
#
# Identify state changes occurring very close together in time.
#
# A 5-second window is used initially.
#
# This is an analytical association window.
# It does NOT establish causality.
# ----------------------------------------------------------------------

print()
print("ANALYSING SYNCHRONIZED STATE TRANSITIONS")
print("-" * 70)


transition_events = df[
    df["state_change"]
    &
    df["signal"].isin(
        machine_state_signals
        +
        [
            availability_signal,
            estop_signal
        ]
    )
].copy()


transition_events = transition_events[
    [
        "timestamp",
        "signal",
        "previous_value",
        "value"
    ]
].sort_values(
    "timestamp"
).reset_index(
    drop=True
)


if transition_events.empty:

    synchronized_transitions = pd.DataFrame(
        columns=[
            "transition_id",
            "window_start",
            "window_end",
            "transition_count",
            "signals",
            "window_duration_seconds"
        ]
    )

else:

    transition_events["transition_id"] = (
        transition_events["timestamp"]
        .diff()
        .gt(
            pd.Timedelta(seconds=5)
        )
        .cumsum()
    )


    synchronized_transitions = (
        transition_events
        .groupby(
            "transition_id"
        )
        .agg(
            window_start=(
                "timestamp",
                "min"
            ),
            window_end=(
                "timestamp",
                "max"
            ),
            transition_count=(
                "signal",
                "size"
            ),
            signals=(
                "signal",
                lambda x: "|".join(
                    sorted(
                        set(x)
                    )
                )
            )
        )
        .reset_index()
    )


    synchronized_transitions[
        "window_duration_seconds"
    ] = (
        synchronized_transitions[
            "window_end"
        ]
        -
        synchronized_transitions[
            "window_start"
        ]
    ).dt.total_seconds()


    synchronized_transitions = (
        synchronized_transitions[
            synchronized_transitions[
                "transition_count"
            ] >= 2
        ]
        .sort_values(
            [
                "transition_count",
                "window_start"
            ],
            ascending=[
                False,
                True
            ]
        )
    )


if synchronized_transitions.empty:

    print(
        "No synchronized transition windows detected."
    )

else:

    print(
        synchronized_transitions
        .head(25)
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 16. STATE / AVAILABILITY RELATIONSHIPS
#
# For every machine-state observation, identify the most recently
# observed availability state.
# ----------------------------------------------------------------------

print()
print("BUILDING STATE / AVAILABILITY RELATIONSHIPS")
print("-" * 70)


state_observations = df[
    df["signal"].isin(
        machine_state_signals
    )
][
    [
        "timestamp",
        "signal",
        "value"
    ]
].copy()


if state_observations.empty:

    state_availability_relationships = pd.DataFrame(
        columns=[
            "signal",
            "value",
            "availability_value",
            "observations",
            "state_observation_share_percent"
        ]
    )

else:

    state_observations = pd.merge_asof(
        state_observations.sort_values(
            "timestamp"
        ),
        availability_state_df.sort_values(
            "timestamp"
        ),
        on="timestamp",
        direction="backward"
    )


    state_availability_relationships = (
        state_observations
        .groupby(
            [
                "signal",
                "value",
                "availability_value"
            ],
            dropna=False
        )
        .size()
        .reset_index(
            name="observations"
        )
    )


    state_availability_relationships[
        "state_observation_share_percent"
    ] = (
        state_availability_relationships[
            "observations"
        ]
        /
        state_availability_relationships
        .groupby("signal")[
            "observations"
        ]
        .transform("sum")
        *
        100
    )


    state_availability_relationships = (
        state_availability_relationships
        .sort_values(
            [
                "signal",
                "observations"
            ],
            ascending=[
                True,
                False
            ]
        )
    )


if state_availability_relationships.empty:

    print(
        "No state / availability relationships detected."
    )

else:

    print(
        state_availability_relationships
        .head(30)
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 17. EVENT WINDOWS
#
# For each availability transition, find the closest machine-state
# observations occurring within +/- 60 seconds.
# ----------------------------------------------------------------------

print()
print("BUILDING EVENT / STATE WINDOWS")
print("-" * 70)


availability_events = availability_df[
    availability_df["state_change"]
].copy()


availability_events = availability_events[
    [
        "timestamp",
        "previous_value",
        "value"
    ]
].rename(
    columns={
        "timestamp": "event_timestamp",
        "previous_value": "availability_previous",
        "value": "availability_new"
    }
)


availability_events[
    "availability_transition"
] = (
    availability_events[
        "availability_previous"
    ]
    + " -> "
    +
    availability_events[
        "availability_new"
    ]
)


state_events = df[
    df["signal"].isin(
        machine_state_signals
    )
][
    [
        "timestamp",
        "signal",
        "value"
    ]
].copy()


event_window_records = []


for event_number, event_row in availability_events.iterrows():

    event_time = event_row[
        "event_timestamp"
    ]

    window_start = (
        event_time
        -
        pd.Timedelta(seconds=60)
    )

    window_end = (
        event_time
        +
        pd.Timedelta(seconds=60)
    )

    nearby_states = state_events[
        (
            state_events["timestamp"]
            >=
            window_start
        )
        &
        (
            state_events["timestamp"]
            <=
            window_end
        )
    ].copy()


    for _, state_row in nearby_states.iterrows():

        time_offset = (
            state_row["timestamp"]
            -
            event_time
        ).total_seconds()


        event_window_records.append(
            {
                "event_id":
                    event_number,

                "event_timestamp":
                    event_time,

                "availability_transition":
                    event_row[
                        "availability_transition"
                    ],

                "state_timestamp":
                    state_row[
                        "timestamp"
                    ],

                "signal":
                    state_row[
                        "signal"
                    ],

                "state_value":
                    state_row[
                        "value"
                    ],

                "offset_seconds":
                    time_offset
            }
        )


event_state_windows = pd.DataFrame(
    event_window_records
)


if not event_state_windows.empty:

    event_state_windows = (
        event_state_windows
        .sort_values(
            [
                "event_id",
                "offset_seconds"
            ]
        )
    )


print(
    f"Availability events : "
    f"{len(availability_events):,}"
)

print(
    f"Event/state records  : "
    f"{len(event_state_windows):,}"
)


# ----------------------------------------------------------------------
# 18. ASSET EVENT CONTEXT
# ----------------------------------------------------------------------

print()
print("ANALYSING ASSET EVENT CONTEXT")
print("-" * 70)


asset_events = df[
    df["signal"].isin(
        asset_event_signals
    )
][
    [
        "timestamp",
        "signal",
        "value"
    ]
].copy()


asset_context_records = []


for event_number, event_row in asset_events.iterrows():

    event_time = event_row[
        "timestamp"
    ]

    window_start = (
        event_time
        -
        pd.Timedelta(seconds=60)
    )

    window_end = (
        event_time
        +
        pd.Timedelta(seconds=60)
    )

    nearby_states = state_events[
        (
            state_events["timestamp"]
            >=
            window_start
        )
        &
        (
            state_events["timestamp"]
            <=
            window_end
        )
    ]


    for _, state_row in nearby_states.iterrows():

        asset_context_records.append(
            {
                "asset_event_id":
                    event_number,

                "asset_event_timestamp":
                    event_time,

                "asset_signal":
                    event_row[
                        "signal"
                    ],

                "asset_event_value":
                    event_row[
                        "value"
                    ],

                "state_timestamp":
                    state_row[
                        "timestamp"
                    ],

                "state_signal":
                    state_row[
                        "signal"
                    ],

                "state_value":
                    state_row[
                        "value"
                    ],

                "offset_seconds":
                    (
                        state_row[
                            "timestamp"
                        ]
                        -
                        event_time
                    ).total_seconds()
            }
        )


asset_event_context = pd.DataFrame(
    asset_context_records
)


print(
    f"Asset events        : "
    f"{len(asset_events):,}"
)

print(
    f"Context observations: "
    f"{len(asset_event_context):,}"
)


# ----------------------------------------------------------------------
# 19. SAVE ANALYTICAL DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING EVENT / STATE ANALYTICAL DATASETS")
print("-" * 70)


availability_transitions.to_csv(
    AVAILABILITY_TRANSITIONS_FILE,
    index=False
)


estop_availability_summary.to_csv(
    ESTOP_AVAILABILITY_FILE,
    index=False
)


machine_state_transition_analysis.to_csv(
    MACHINE_STATE_TRANSITION_FILE,
    index=False
)


synchronized_transitions.to_csv(
    SYNCHRONIZED_TRANSITIONS_FILE,
    index=False
)


event_state_windows.to_csv(
    EVENT_WINDOW_FILE,
    index=False
)


asset_event_context.to_csv(
    ASSET_EVENT_CONTEXT_FILE,
    index=False
)


state_availability_relationships.to_csv(
    STATE_AVAILABILITY_FILE,
    index=False
)


# ----------------------------------------------------------------------
# 20. ANALYTICAL SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING ANALYTICAL SUMMARY")
print("-" * 70)


total_state_transitions = int(
    df["state_change"].sum()
)


availability_transition_count = int(
    availability_df["state_change"].sum()
)


# IMPORTANT:
#
# estop_df now retains state_change, so this calculation is valid.
# ----------------------------------------------------------------------

estop_transition_count = int(
    estop_df["state_change"].sum()
)


synchronized_window_count = len(
    synchronized_transitions
)


with open(
    ANALYTICAL_SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 EVENT / STATE ANALYTICAL SUMMARY\n"
    )

    report.write(
        "=" * 70 + "\n\n"
    )

    report.write(
        "DATASET\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Records loaded from combined file : "
        f"{records_loaded_from_file:,}\n"
    )

    report.write(
        f"Records analysed                  : "
        f"{len(df):,}\n"
    )

    if expected_records is not None:

        report.write(
            f"Expected records                  : "
            f"{expected_records:,}\n"
        )

    report.write(
        f"Unique signals                    : "
        f"{df['signal'].nunique():,}\n"
    )

    report.write(
        f"Total state transitions            : "
        f"{total_state_transitions:,}\n"
    )

    report.write("\n")

    report.write(
        "AVAILABILITY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Availability transitions           : "
        f"{availability_transition_count:,}\n"
    )

    report.write("\n")

    report.write(
        availability_transitions
        .to_string(
            index=False
        )
    )

    report.write("\n\n")

    report.write(
        "ESTOP / AVAILABILITY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        estop_availability_summary
        .to_string(
            index=False
        )
    )

    report.write("\n\n")

    report.write(
        "TOP MACHINE-STATE TRANSITIONS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        machine_state_transition_analysis
        .head(20)
        .to_string(
            index=False
        )
    )

    report.write("\n\n")

    report.write(
        "SYNCHRONIZED STATE-CHANGE WINDOWS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Windows containing 2+ transitions: "
        f"{synchronized_window_count:,}\n"
    )

    report.write("\n")

    report.write(
        synchronized_transitions
        .head(20)
        .to_string(
            index=False
        )
    )

    report.write("\n\n")

    report.write(
        "ESTOP TRANSITIONS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"ESTOP state transitions            : "
        f"{estop_transition_count:,}\n"
    )

    report.write("\n\n")

    report.write(
        "ASSET EVENT CONTEXT\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"Asset events                       : "
        f"{len(asset_events):,}\n"
    )

    report.write(
        f"Context observations               : "
        f"{len(asset_event_context):,}\n"
    )


# ----------------------------------------------------------------------
# 21. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 EVENT / STATE ANALYTICAL LAYER COMPLETE")
print("=" * 70)

print()
print(
    f"Records loaded                 : "
    f"{records_loaded_from_file:,}"
)

print(
    f"Records analysed               : "
    f"{len(df):,}"
)

print(
    f"Total state transitions        : "
    f"{total_state_transitions:,}"
)

print(
    f"Availability transitions       : "
    f"{availability_transition_count:,}"
)

print(
    f"ESTOP transitions              : "
    f"{estop_transition_count:,}"
)

print(
    f"Synchronized windows           : "
    f"{synchronized_window_count:,}"
)

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(
    AVAILABILITY_TRANSITIONS_FILE
)

print(
    ESTOP_AVAILABILITY_FILE
)

print(
    MACHINE_STATE_TRANSITION_FILE
)

print(
    SYNCHRONIZED_TRANSITIONS_FILE
)

print(
    EVENT_WINDOW_FILE
)

print(
    ASSET_EVENT_CONTEXT_FILE
)

print(
    STATE_AVAILABILITY_FILE
)

print(
    ANALYTICAL_SUMMARY_FILE
)

print()
print("=" * 70)
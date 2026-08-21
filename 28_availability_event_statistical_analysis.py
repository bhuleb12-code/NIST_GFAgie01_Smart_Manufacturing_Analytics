import os
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency, fisher_exact


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 AVAILABILITY EVENT STATISTICAL ANALYSIS
# STEP 28
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 AVAILABILITY EVENT STATISTICAL ANALYSIS")
print("STEP 28")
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

EVENT_WINDOW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_event_state_windows.csv"
)

STATE_AVAILABILITY_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_state_availability_relationships.csv"
)

ESTOP_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_estop_availability_analysis.csv"
)

AVAILABILITY_TRANSITION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_transitions_analysis.csv"
)


# ----------------------------------------------------------------------
# 3. OUTPUT FILES
# ----------------------------------------------------------------------

AVAILABILITY_EVENT_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_profile.csv"
)

PRE_EVENT_STATE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_pre_event_state_analysis.csv"
)

POST_EVENT_STATE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_post_event_state_analysis.csv"
)

PRECURSOR_TRANSITION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_precursor_transitions.csv"
)

EVENT_CONTEXT_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_context.csv"
)

STATISTICAL_ASSOCIATION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_statistical_associations.csv"
)

STATISTICAL_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_event_statistical_summary.txt"
)


# ----------------------------------------------------------------------
# 4. VERIFY INPUTS
# ----------------------------------------------------------------------

print()
print("VERIFYING INPUT DATA")
print("-" * 70)


required_files = [
    COMBINED_RAW_FILE,
    EVENT_WINDOW_FILE,
    STATE_AVAILABILITY_FILE,
    ESTOP_FILE,
    AVAILABILITY_TRANSITION_FILE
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
# 5. LOAD COMBINED EVENT DATA
# ----------------------------------------------------------------------

print()
print("LOADING COMBINED EVENT DATA")
print("-" * 70)


df = pd.read_csv(
    COMBINED_RAW_FILE,
    low_memory=False
)


print(
    f"Records loaded        : {len(df):,}"
)

print(
    f"Columns               : {', '.join(df.columns)}"
)


# ----------------------------------------------------------------------
# 6. NORMALISE DATA
# ----------------------------------------------------------------------

print()
print("NORMALISING EVENT DATA")
print("-" * 70)


# ------------------------------------------------------------------
# Preserve raw timestamp values for diagnostics
# ------------------------------------------------------------------

raw_timestamp = df["timestamp"].copy()


print()
print("ATTEMPTING MIXED-FORMAT TIMESTAMP PARSING")
print("-" * 70)


parsed_timestamp = pd.to_datetime(
    raw_timestamp,
    errors="coerce",
    utc=True,
    format="mixed"
)


invalid_timestamps = parsed_timestamp.isna().sum()


print(
    f"Invalid timestamps after primary parse : "
    f"{invalid_timestamps:,}"
)


print(
    f"Valid timestamps after primary parse   : "
    f"{parsed_timestamp.notna().sum():,}"
)


# ------------------------------------------------------------------
# Diagnostic fallback for any remaining invalid timestamps
# ------------------------------------------------------------------

if invalid_timestamps > 0:

    print()
    print(
        "EXAMPLES OF FAILED TIMESTAMP VALUES"
    )
    print("-" * 70)

    failed_values = (
        raw_timestamp[
            parsed_timestamp.isna()
        ]
        .head(20)
        .tolist()
    )

    for value in failed_values:

        print(
            repr(value)
        )


# ------------------------------------------------------------------
# Apply parsed timestamps
# ------------------------------------------------------------------

df["timestamp"] = parsed_timestamp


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


df = df.dropna(
    subset=["timestamp"]
)


df = df.sort_values(
    "timestamp"
).reset_index(
    drop=True
)


print()
print(
    f"Valid records after timestamp cleaning : "
    f"{len(df):,}"
)


# ----------------------------------------------------------------------
# 7. VALIDATE RECORD COUNT
# ----------------------------------------------------------------------

print()
print("VALIDATING RECORD COUNT")
print("-" * 70)


EXPECTED_RECORD_COUNT = 9_640_442


print(
    f"Expected records      : "
    f"{EXPECTED_RECORD_COUNT:,}"
)

print(
    f"Valid records loaded  : "
    f"{len(df):,}"
)


if len(df) != EXPECTED_RECORD_COUNT:

    print()
    print(
        "WARNING"
    )

    print(
        "Record count differs from the Step 26 analytical baseline."
    )

    print(
        "Step 28 will continue, but downstream event counts "
        "must be interpreted carefully."
    )

else:

    print(
        "Record count validation : PASSED"
    )


# ----------------------------------------------------------------------
# 8. DEFINE SIGNALS
# ----------------------------------------------------------------------

availability_signal = "avail"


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


# ----------------------------------------------------------------------
# 9. BUILD EVENT SEQUENCES
# ----------------------------------------------------------------------

print()
print("BUILDING AVAILABILITY EVENT SEQUENCES")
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


availability_df = df[
    df["signal"] == availability_signal
].copy()


availability_events = availability_df[
    availability_df["state_change"]
].copy()


availability_events[
    "availability_transition"
] = (
    availability_events["previous_value"]
    + " -> "
    + availability_events["value"]
)


availability_events[
    "event_type"
] = np.where(
    (
        availability_events["previous_value"]
        == "AVAILABLE"
    )
    &
    (
        availability_events["value"]
        == "UNAVAILABLE"
    ),
    "LOSS",
    np.where(
        (
            availability_events["previous_value"]
            == "UNAVAILABLE"
        )
        &
        (
            availability_events["value"]
            == "AVAILABLE"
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
    .reset_index(drop=True)
)


availability_events[
    "availability_event_id"
] = (
    availability_events.index + 1
)


print(
    f"Availability events detected : "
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
# 10. RECONCILE AGAINST STEP 26
# ----------------------------------------------------------------------

print()
print("RECONCILING AVAILABILITY EVENTS WITH STEP 26")
print("-" * 70)


step26_availability = pd.read_csv(
    AVAILABILITY_TRANSITION_FILE,
    low_memory=False
)


print(
    f"Step 26 availability records : "
    f"{len(step26_availability):,}"
)

print(
    f"Step 28 availability events   : "
    f"{len(availability_events):,}"
)


if len(step26_availability) == len(
    availability_events
):

    print(
        "Availability event reconciliation : PASSED"
    )

else:

    print()
    print(
        "WARNING: AVAILABILITY EVENT COUNT MISMATCH"
    )

    print(
        "Step 26 and Step 28 do not currently "
        "produce the same availability-event count."
    )

    print(
        "This must be investigated before "
        "interpreting event-level statistics."
    )


# ----------------------------------------------------------------------
# 11. BUILD AVAILABILITY EVENT PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING AVAILABILITY EVENT PROFILE")
print("-" * 70)


availability_event_profile = (
    availability_events
    .groupby(
        [
            "event_type",
            "previous_value",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="event_count"
    )
)


if not availability_event_profile.empty:

    availability_event_profile[
        "event_share_percent"
    ] = (
        availability_event_profile[
            "event_count"
        ]
        /
        availability_event_profile[
            "event_count"
        ].sum()
        *
        100
    )


print(
    availability_event_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 12. PREPARE MACHINE-STATE DATA
# ----------------------------------------------------------------------

print()
print("PREPARING MACHINE-STATE EVENT DATA")
print("-" * 70)


state_events = df[
    df["signal"].isin(
        machine_state_signals
    )
][
    [
        "timestamp",
        "signal",
        "value",
        "previous_value",
        "state_change"
    ]
].copy()


state_events = state_events.sort_values(
    [
        "signal",
        "timestamp"
    ]
).reset_index(
    drop=True
)


# ----------------------------------------------------------------------
# 13. BUILD EVENT-LEVEL STATE CONTEXT
# ----------------------------------------------------------------------

print()
print("BUILDING EVENT-LEVEL STATE CONTEXT")
print("-" * 70)


context_records = []


# ------------------------------------------------------------------
# Pre-sort state data by signal.
# This avoids repeatedly filtering the entire dataset.
# ------------------------------------------------------------------

state_by_signal = {
    signal_name:
        group.reset_index(drop=True)
    for signal_name, group
    in state_events.groupby("signal")
}


for _, event_row in availability_events.iterrows():

    event_id = event_row[
        "availability_event_id"
    ]

    event_time = event_row[
        "timestamp"
    ]

    event_type = event_row[
        "event_type"
    ]

    transition = event_row[
        "availability_transition"
    ]


    for signal_name in machine_state_signals:

        signal_states = state_by_signal.get(
            signal_name
        )


        if signal_states is None:

            continue


        timestamps = signal_states[
            "timestamp"
        ]


        # --------------------------------------------------------------
        # PRE-EVENT OBSERVATION
        # --------------------------------------------------------------

        pre_position = timestamps.searchsorted(
            event_time,
            side="right"
        ) - 1


        if pre_position >= 0:

            pre_row = signal_states.iloc[
                pre_position
            ]

            pre_timestamp = pre_row[
                "timestamp"
            ]

            pre_value = pre_row[
                "value"
            ]

            pre_offset = (
                pre_timestamp
                -
                event_time
            ).total_seconds()

        else:

            pre_timestamp = pd.NaT
            pre_value = np.nan
            pre_offset = np.nan


        # --------------------------------------------------------------
        # POST-EVENT OBSERVATION
        # --------------------------------------------------------------

        post_position = timestamps.searchsorted(
            event_time,
            side="right"
        )


        if post_position < len(
            signal_states
        ):

            post_row = signal_states.iloc[
                post_position
            ]

            post_timestamp = post_row[
                "timestamp"
            ]

            post_value = post_row[
                "value"
            ]

            post_offset = (
                post_timestamp
                -
                event_time
            ).total_seconds()

        else:

            post_timestamp = pd.NaT
            post_value = np.nan
            post_offset = np.nan


        context_records.append(
            {
                "availability_event_id":
                    event_id,

                "event_timestamp":
                    event_time,

                "event_type":
                    event_type,

                "availability_transition":
                    transition,

                "signal":
                    signal_name,

                "pre_state":
                    pre_value,

                "pre_state_timestamp":
                    pre_timestamp,

                "pre_offset_seconds":
                    pre_offset,

                "post_state":
                    post_value,

                "post_state_timestamp":
                    post_timestamp,

                "post_offset_seconds":
                    post_offset
            }
        )


event_context = pd.DataFrame(
    context_records
)


print(
    f"Event-state records : "
    f"{len(event_context):,}"
)


# ----------------------------------------------------------------------
# 14. LIMIT STATE CONTEXT TO EVENT WINDOW
# ----------------------------------------------------------------------

EVENT_WINDOW_SECONDS = 60


event_context[
    "pre_state_available"
] = (
    event_context[
        "pre_offset_seconds"
    ].notna()
    &
    (
        event_context[
            "pre_offset_seconds"
        ]
        >=
        -EVENT_WINDOW_SECONDS
    )
)


event_context[
    "post_state_available"
] = (
    event_context[
        "post_offset_seconds"
    ].notna()
    &
    (
        event_context[
            "post_offset_seconds"
        ]
        <=
        EVENT_WINDOW_SECONDS
    )
)


# ----------------------------------------------------------------------
# 15. PRE-EVENT STATE ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING PRE-EVENT MACHINE STATES")
print("-" * 70)


loss_pre_context = event_context[
    (
        event_context["event_type"]
        ==
        "LOSS"
    )
    &
    event_context[
        "pre_state_available"
    ]
].copy()


pre_event_state_analysis = (
    loss_pre_context
    .groupby(
        [
            "signal",
            "pre_state"
        ]
    )
    .size()
    .reset_index(
        name="loss_event_count"
    )
)


if not pre_event_state_analysis.empty:

    pre_event_state_analysis[
        "signal_total_loss_events"
    ] = (
        pre_event_state_analysis
        .groupby("signal")[
            "loss_event_count"
        ]
        .transform("sum")
    )


    pre_event_state_analysis[
        "loss_event_share_percent"
    ] = (
        pre_event_state_analysis[
            "loss_event_count"
        ]
        /
        pre_event_state_analysis[
            "signal_total_loss_events"
        ]
        *
        100
    )


    pre_event_state_analysis = (
        pre_event_state_analysis
        .sort_values(
            [
                "signal",
                "loss_event_count"
            ],
            ascending=[
                True,
                False
            ]
        )
    )


print(
    pre_event_state_analysis
    .head(40)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 16. POST-EVENT STATE ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING POST-EVENT MACHINE STATES")
print("-" * 70)


loss_post_context = event_context[
    (
        event_context["event_type"]
        ==
        "LOSS"
    )
    &
    event_context[
        "post_state_available"
    ]
].copy()


post_event_state_analysis = (
    loss_post_context
    .groupby(
        [
            "signal",
            "post_state"
        ]
    )
    .size()
    .reset_index(
        name="loss_event_count"
    )
)


if not post_event_state_analysis.empty:

    post_event_state_analysis[
        "signal_total_loss_events"
    ] = (
        post_event_state_analysis
        .groupby("signal")[
            "loss_event_count"
        ]
        .transform("sum")
    )


    post_event_state_analysis[
        "loss_event_share_percent"
    ] = (
        post_event_state_analysis[
            "loss_event_count"
        ]
        /
        post_event_state_analysis[
            "signal_total_loss_events"
        ]
        *
        100
    )


    post_event_state_analysis = (
        post_event_state_analysis
        .sort_values(
            [
                "signal",
                "loss_event_count"
            ],
            ascending=[
                True,
                False
            ]
        )
    )


print(
    post_event_state_analysis
    .head(40)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 17. IDENTIFY AVAILABILITY-LOSS PRECURSOR TRANSITIONS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING AVAILABILITY-LOSS PRECURSOR TRANSITIONS")
print("-" * 70)


transition_events = state_events[
    state_events["state_change"]
].copy()


loss_events_for_matching = availability_events[
    availability_events["event_type"]
    ==
    "LOSS"
][
    [
        "availability_event_id",
        "timestamp"
    ]
].rename(
    columns={
        "timestamp":
            "availability_loss_timestamp"
    }
)


precursor_records = []


for _, loss_row in loss_events_for_matching.iterrows():

    loss_id = loss_row[
        "availability_event_id"
    ]

    loss_time = loss_row[
        "availability_loss_timestamp"
    ]


    window_start = (
        loss_time
        -
        pd.Timedelta(
            seconds=EVENT_WINDOW_SECONDS
        )
    )


    nearby_transitions = transition_events[
        (
            transition_events[
                "timestamp"
            ]
            >=
            window_start
        )
        &
        (
            transition_events[
                "timestamp"
            ]
            <
            loss_time
        )
    ].copy()


    for _, transition_row in nearby_transitions.iterrows():

        offset = (
            transition_row[
                "timestamp"
            ]
            -
            loss_time
        ).total_seconds()


        precursor_records.append(
            {
                "availability_event_id":
                    loss_id,

                "availability_loss_timestamp":
                    loss_time,

                "state_transition_timestamp":
                    transition_row[
                        "timestamp"
                    ],

                "signal":
                    transition_row[
                        "signal"
                    ],

                "previous_state":
                    transition_row[
                        "previous_value"
                    ],

                "new_state":
                    transition_row[
                        "value"
                    ],

                "transition":
                    (
                        str(
                            transition_row[
                                "previous_value"
                            ]
                        )
                        +
                        " -> "
                        +
                        str(
                            transition_row[
                                "value"
                            ]
                        )
                    ),

                "offset_seconds":
                    offset
            }
        )


precursor_transitions = pd.DataFrame(
    precursor_records
)


if not precursor_transitions.empty:

    precursor_transitions = (
        precursor_transitions
        .sort_values(
            [
                "availability_event_id",
                "offset_seconds"
            ]
        )
        .reset_index(
            drop=True
        )
    )


print(
    f"Precursor transition records : "
    f"{len(precursor_transitions):,}"
)


# ----------------------------------------------------------------------
# 18. SUMMARISE PRECURSOR TRANSITIONS
# ----------------------------------------------------------------------

print()
print("SUMMARISING PRECURSOR TRANSITIONS")
print("-" * 70)


if not precursor_transitions.empty:

    precursor_transition_summary = (
        precursor_transitions
        .groupby(
            [
                "signal",
                "transition"
            ]
        )
        .agg(
            precursor_occurrences=(
                "availability_event_id",
                "size"
            ),
            unique_availability_events=(
                "availability_event_id",
                "nunique"
            ),
            mean_offset_seconds=(
                "offset_seconds",
                "mean"
            ),
            median_offset_seconds=(
                "offset_seconds",
                "median"
            )
        )
        .reset_index()
    )


    total_loss_events = len(
        loss_events_for_matching
    )


    if total_loss_events > 0:

        precursor_transition_summary[
            "event_coverage_percent"
        ] = (
            precursor_transition_summary[
                "unique_availability_events"
            ]
            /
            total_loss_events
            *
            100
        )

    else:

        precursor_transition_summary[
            "event_coverage_percent"
        ] = np.nan


    precursor_transition_summary = (
        precursor_transition_summary
        .sort_values(
            [
                "unique_availability_events",
                "precursor_occurrences"
            ],
            ascending=[
                False,
                False
            ]
        )
    )


else:

    precursor_transition_summary = pd.DataFrame(
        columns=[
            "signal",
            "transition",
            "precursor_occurrences",
            "unique_availability_events",
            "mean_offset_seconds",
            "median_offset_seconds",
            "event_coverage_percent"
        ]
    )


print(
    precursor_transition_summary
    .head(40)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 19. EVENT-LEVEL STATE ASSOCIATION TESTS
# ----------------------------------------------------------------------

print()
print("CALCULATING EVENT-LEVEL STATE ASSOCIATIONS")
print("-" * 70)


association_records = []


for signal_name in machine_state_signals:

    signal_context = event_context[
        (
            event_context[
                "signal"
            ]
            ==
            signal_name
        )
        &
        (
            event_context[
                "pre_state_available"
            ]
        )
    ].copy()


    if signal_context.empty:

        continue


    states = (
        signal_context[
            "pre_state"
        ]
        .dropna()
        .unique()
        .tolist()
    )


    for state_value in states:

        loss_present = (
            (
                signal_context[
                    "event_type"
                ]
                ==
                "LOSS"
            )
            &
            (
                signal_context[
                    "pre_state"
                ]
                ==
                state_value
            )
        ).sum()


        loss_absent = (
            (
                signal_context[
                    "event_type"
                ]
                ==
                "LOSS"
            )
            &
            (
                signal_context[
                    "pre_state"
                ]
                !=
                state_value
            )
        ).sum()


        recovery_present = (
            (
                signal_context[
                    "event_type"
                ]
                ==
                "RECOVERY"
            )
            &
            (
                signal_context[
                    "pre_state"
                ]
                ==
                state_value
            )
        ).sum()


        recovery_absent = (
            (
                signal_context[
                    "event_type"
                ]
                ==
                "RECOVERY"
            )
            &
            (
                signal_context[
                    "pre_state"
                ]
                !=
                state_value
            )
        ).sum()


        contingency = np.array(
            [
                [
                    loss_present,
                    loss_absent
                ],
                [
                    recovery_present,
                    recovery_absent
                ]
            ]
        )


        if contingency.sum() == 0:

            continue


        try:

            chi2_value, p_value, dof, expected = (
                chi2_contingency(
                    contingency,
                    correction=False
                )
            )

        except ValueError:

            chi2_value = np.nan
            p_value = np.nan
            dof = np.nan


        total_n = contingency.sum()


        if (
            total_n > 0
            and
            not np.isnan(chi2_value)
        ):

            cramers_v = np.sqrt(
                chi2_value
                /
                total_n
            )

        else:

            cramers_v = np.nan


        # --------------------------------------------------------------
        # ODDS RATIO
        # --------------------------------------------------------------

        if (
            loss_absent > 0
            and
            recovery_present > 0
        ):

            odds_ratio = (
                loss_present
                *
                recovery_absent
                /
                (
                    loss_absent
                    *
                    recovery_present
                )
            )

        elif (
            loss_present > 0
            and
            recovery_absent > 0
            and
            loss_absent == 0
            and
            recovery_present == 0
        ):

            odds_ratio = np.inf

        else:

            odds_ratio = np.nan


        # --------------------------------------------------------------
        # FISHER EXACT TEST
        # --------------------------------------------------------------

        try:

            fisher_odds_ratio, fisher_p = (
                fisher_exact(
                    contingency
                )
            )

        except ValueError:

            fisher_odds_ratio = np.nan
            fisher_p = np.nan


        loss_total = (
            loss_present
            +
            loss_absent
        )


        recovery_total = (
            recovery_present
            +
            recovery_absent
        )


        if loss_total > 0:

            loss_state_rate = (
                loss_present
                /
                loss_total
                *
                100
            )

        else:

            loss_state_rate = np.nan


        if recovery_total > 0:

            recovery_state_rate = (
                recovery_present
                /
                recovery_total
                *
                100
            )

        else:

            recovery_state_rate = np.nan


        association_records.append(
            {
                "signal":
                    signal_name,

                "state":
                    state_value,

                "loss_present":
                    int(loss_present),

                "loss_absent":
                    int(loss_absent),

                "recovery_present":
                    int(recovery_present),

                "recovery_absent":
                    int(recovery_absent),

                "loss_state_rate_percent":
                    loss_state_rate,

                "recovery_state_rate_percent":
                    recovery_state_rate,

                "chi_square":
                    chi2_value,

                "degrees_freedom":
                    dof,

                "chi_square_p_value":
                    p_value,

                "cramers_v":
                    cramers_v,

                "odds_ratio":
                    odds_ratio,

                "fisher_odds_ratio":
                    fisher_odds_ratio,

                "fisher_p_value":
                    fisher_p,

                "total_observations":
                    int(total_n)
            }
        )


statistical_associations = pd.DataFrame(
    association_records
)


# ----------------------------------------------------------------------
# 20. MULTIPLE-TEST CORRECTION
# ----------------------------------------------------------------------

if not statistical_associations.empty:

    number_tests = len(
        statistical_associations
    )


    statistical_associations[
        "bonferroni_threshold"
    ] = (
        0.05
        /
        number_tests
    )


    statistical_associations[
        "significant_uncorrected"
    ] = (
        statistical_associations[
            "fisher_p_value"
        ]
        <
        0.05
    )


    statistical_associations[
        "significant_bonferroni"
    ] = (
        statistical_associations[
            "fisher_p_value"
        ]
        <
        statistical_associations[
            "bonferroni_threshold"
        ]
    )


    statistical_associations[
        "effect_interpretation"
    ] = pd.cut(
        statistical_associations[
            "cramers_v"
        ],
        bins=[
            -np.inf,
            0.10,
            0.30,
            0.50,
            np.inf
        ],
        labels=[
            "Negligible / very weak",
            "Weak",
            "Moderate",
            "Strong"
        ]
    )


    statistical_associations = (
        statistical_associations
        .sort_values(
            [
                "fisher_p_value",
                "cramers_v"
            ],
            ascending=[
                True,
                False
            ]
        )
    )


# ----------------------------------------------------------------------
# 21. DISPLAY STATISTICAL RESULTS
# ----------------------------------------------------------------------

print()
print("TOP EVENT-LEVEL STATE ASSOCIATIONS")
print("-" * 70)


if not statistical_associations.empty:

    display_columns = [
        "signal",
        "state",
        "loss_present",
        "recovery_present",
        "loss_state_rate_percent",
        "recovery_state_rate_percent",
        "fisher_p_value",
        "cramers_v",
        "odds_ratio",
        "significant_bonferroni"
    ]


    print(
        statistical_associations[
            display_columns
        ]
        .head(30)
        .to_string(
            index=False
        )
    )

else:

    print(
        "No event-level statistical associations available."
    )


# ----------------------------------------------------------------------
# 22. IDENTIFY STRONGEST PRECURSOR STATES
# ----------------------------------------------------------------------

print()
print("IDENTIFYING STRONGEST PRECURSOR STATES")
print("-" * 70)


if not statistical_associations.empty:

    strongest_associations = (
        statistical_associations
        .sort_values(
            [
                "cramers_v",
                "fisher_p_value"
            ],
            ascending=[
                False,
                True
            ]
        )
        .head(10)
    )


    print(
        strongest_associations[
            [
                "signal",
                "state",
                "cramers_v",
                "fisher_p_value",
                "odds_ratio",
                "loss_state_rate_percent",
                "recovery_state_rate_percent"
            ]
        ]
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 23. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING AVAILABILITY EVENT ANALYTICAL DATASETS")
print("-" * 70)


availability_event_profile.to_csv(
    AVAILABILITY_EVENT_PROFILE_FILE,
    index=False
)


pre_event_state_analysis.to_csv(
    PRE_EVENT_STATE_FILE,
    index=False
)


post_event_state_analysis.to_csv(
    POST_EVENT_STATE_FILE,
    index=False
)


precursor_transition_summary.to_csv(
    PRECURSOR_TRANSITION_FILE,
    index=False
)


event_context.to_csv(
    EVENT_CONTEXT_FILE,
    index=False
)


statistical_associations.to_csv(
    STATISTICAL_ASSOCIATION_FILE,
    index=False
)


# ----------------------------------------------------------------------
# 24. GENERATE STATISTICAL SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING STATISTICAL SUMMARY")
print("-" * 70)


loss_count = int(
    (
        availability_events[
            "event_type"
        ]
        ==
        "LOSS"
    ).sum()
)


recovery_count = int(
    (
        availability_events[
            "event_type"
        ]
        ==
        "RECOVERY"
    ).sum()
)


if not statistical_associations.empty:

    significant_count = int(
        statistical_associations[
            "significant_uncorrected"
        ].sum()
    )


    bonferroni_count = int(
        statistical_associations[
            "significant_bonferroni"
        ].sum()
    )


    strongest_row = (
        statistical_associations
        .sort_values(
            [
                "cramers_v",
                "fisher_p_value"
            ],
            ascending=[
                False,
                True
            ]
        )
        .iloc[0]
    )

else:

    significant_count = 0
    bonferroni_count = 0
    strongest_row = None


# ----------------------------------------------------------------------
# Statistical reliability warning
# ----------------------------------------------------------------------

if loss_count < 10 or recovery_count < 10:

    statistical_reliability_note = (
        "CAUTION: Availability event sample size is very small. "
        "Effect sizes and exact-test results should not be treated "
        "as reliable evidence of general machine behaviour."
    )

else:

    statistical_reliability_note = (
        "Availability event sample size is sufficient for "
        "initial event-level statistical screening."
    )


# ----------------------------------------------------------------------
# WRITE SUMMARY
# ----------------------------------------------------------------------

with open(
    STATISTICAL_SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 AVAILABILITY EVENT STATISTICAL ANALYSIS\n"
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
        f"Records analysed              : "
        f"{len(df):,}\n"
    )


    report.write(
        f"Expected Step 26 records     : "
        f"{EXPECTED_RECORD_COUNT:,}\n"
    )


    report.write(
        f"Availability events           : "
        f"{len(availability_events):,}\n"
    )


    report.write(
        f"Step 26 availability records  : "
        f"{len(step26_availability):,}\n"
    )


    report.write(
        f"Availability-loss events      : "
        f"{loss_count:,}\n"
    )


    report.write(
        f"Availability-recovery events  : "
        f"{recovery_count:,}\n"
    )


    report.write("\n")


    report.write(
        "EVENT-LEVEL STATISTICAL ANALYSIS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    report.write(
        f"State association tests       : "
        f"{len(statistical_associations):,}\n"
    )


    report.write(
        f"Uncorrected significant tests : "
        f"{significant_count:,}\n"
    )


    report.write(
        f"Bonferroni-significant tests  : "
        f"{bonferroni_count:,}\n"
    )


    report.write("\n")


    report.write(
        "STATISTICAL RELIABILITY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        statistical_reliability_note
        +
        "\n\n"
    )


    if strongest_row is not None:

        report.write(
            "STRONGEST ASSOCIATION BY EFFECT SIZE\n"
        )

        report.write(
            "-" * 70 + "\n"
        )


        report.write(
            f"Signal                       : "
            f"{strongest_row['signal']}\n"
        )


        report.write(
            f"State                        : "
            f"{strongest_row['state']}\n"
        )


        report.write(
            f"Cramer's V                   : "
            f"{strongest_row['cramers_v']:.6f}\n"
        )


        report.write(
            f"Fisher p-value               : "
            f"{strongest_row['fisher_p_value']:.6g}\n"
        )


        report.write(
            f"Odds ratio                   : "
            f"{strongest_row['odds_ratio']}\n"
        )


        report.write("\n")


    report.write(
        "TOP PRECURSOR TRANSITIONS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not precursor_transition_summary.empty:

        report.write(
            precursor_transition_summary
            .head(20)
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No precursor transitions identified."
        )


    report.write("\n\n")


    report.write(
        "TOP PRE-EVENT MACHINE STATES\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not pre_event_state_analysis.empty:

        report.write(
            pre_event_state_analysis
            .head(30)
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No pre-event machine states identified."
        )


    report.write("\n\n")


    report.write(
        "INTERPRETATION NOTE\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    report.write(
        "These analyses identify statistical associations and "
        "temporal precursor patterns. They do not establish "
        "causation. A state transition occurring before an "
        "availability loss should be treated as a candidate "
        "precursor rather than proof that the transition caused "
        "the availability loss.\n"
    )


    report.write(
        "Effect sizes based on very small numbers of availability "
        "events can appear artificially extreme. Statistical "
        "interpretation should therefore be based on adequate "
        "event counts and should be reconciled against upstream "
        "analytical layers.\n"
    )


# ----------------------------------------------------------------------
# 25. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 AVAILABILITY EVENT STATISTICAL ANALYSIS COMPLETE")
print("=" * 70)

print()


print(
    f"Availability events          : "
    f"{len(availability_events):,}"
)


print(
    f"Availability-loss events     : "
    f"{loss_count:,}"
)


print(
    f"Availability-recovery events : "
    f"{recovery_count:,}"
)


print(
    f"Statistical tests            : "
    f"{len(statistical_associations):,}"
)


print(
    f"Uncorrected significant      : "
    f"{significant_count:,}"
)


print(
    f"Bonferroni-significant       : "
    f"{bonferroni_count:,}"
)


if strongest_row is not None:

    print(
        f"Strongest effect-size signal : "
        f"{strongest_row['signal']} / "
        f"{strongest_row['state']}"
    )


    print(
        f"Strongest Cramer's V         : "
        f"{strongest_row['cramers_v']:.6f}"
    )


print()
print(
    "STATISTICAL RELIABILITY"
)
print("-" * 70)


print(
    statistical_reliability_note
)


print()
print(
    "OUTPUT DATASETS"
)
print("-" * 70)


print(
    AVAILABILITY_EVENT_PROFILE_FILE
)

print(
    PRE_EVENT_STATE_FILE
)

print(
    POST_EVENT_STATE_FILE
)

print(
    PRECURSOR_TRANSITION_FILE
)

print(
    EVENT_CONTEXT_FILE
)

print(
    STATISTICAL_ASSOCIATION_FILE
)

print(
    STATISTICAL_SUMMARY_FILE
)


print()
print("=" * 70)
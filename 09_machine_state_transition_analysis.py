import pandas as pd
from pathlib import Path


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 MACHINE STATE TRANSITION ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. FILE PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_FILE = (
    BASE_DIR
    / "raw"
    / "GFAgie01"
    / "GFAgie01-20160502-20160503.txt"
)

ANALYSIS_DIR = (
    BASE_DIR
    / "03_Analysis_Data"
)

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ----------------------------------------------------------------------
# 2. READ RAW NIST DATA
# ----------------------------------------------------------------------
# Normal records:
#
# timestamp | data_item | value
#
# Event records:
#
# timestamp | data_item | severity | code | ... | message
#
# We preserve both machine-state records and event records.

records = []

with open(
    RAW_FILE,
    "r",
    encoding="utf-8",
    errors="replace"
) as f:

    for line_number, line in enumerate(
        f,
        start=1
    ):

        line = line.rstrip(
            "\r\n"
        )

        if not line:
            continue

        parts = line.split("|")

        if len(parts) == 3:

            records.append(
                {
                    "timestamp": parts[0],
                    "data_item": parts[1],
                    "value": parts[2],
                    "code": None,
                    "message": None
                }
            )

        elif len(parts) >= 4:

            message = None

            for item in reversed(parts[4:]):

                if item.strip():

                    message = item.strip()

                    break

            records.append(
                {
                    "timestamp": parts[0],
                    "data_item": parts[1],
                    "value": parts[2],
                    "code": parts[3],
                    "message": message
                }
            )


df = pd.DataFrame(records)


# ----------------------------------------------------------------------
# 3. CLEAN DATA
# ----------------------------------------------------------------------

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True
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
print("RAW DATA")
print("-" * 70)

print(
    f"Rows : {len(df):,}"
)


# ----------------------------------------------------------------------
# 4. EXTRACT EXECUTION STATES
# ----------------------------------------------------------------------

execution = df[
    df["data_item"].astype(str).str.lower()
    == "execution"
].copy()

execution = execution[
    execution["value"].notna()
].copy()

execution = execution[
    execution["value"].astype(str).str.upper()
    != "UNAVAILABLE"
].copy()

execution = execution.sort_values(
    "timestamp"
).reset_index(
    drop=True
)


print()
print("EXECUTION STATES")
print("-" * 70)

print(
    f"State records : {len(execution):,}"
)

print(
    execution[
        "value"
    ].value_counts().to_string()
)


# ----------------------------------------------------------------------
# 5. CREATE STATE TRANSITIONS
# ----------------------------------------------------------------------
# Each execution record represents a machine state.
#
# We compare the current state with the next state.
#
# Example:
#
# READY -> ACTIVE
# ACTIVE -> READY
# ACTIVE -> INTERRUPTED
#
# The duration represents how long the machine remained
# in the current state before the next transition.

execution["next_timestamp"] = (
    execution["timestamp"].shift(-1)
)

execution["next_state"] = (
    execution["value"].shift(-1)
)

execution["duration_seconds"] = (
    execution["next_timestamp"]
    - execution["timestamp"]
).dt.total_seconds()


transitions = execution[
    execution["next_state"].notna()
].copy()


# ----------------------------------------------------------------------
# 6. STATE TRANSITION PROFILE
# ----------------------------------------------------------------------

transition_summary = (
    transitions
    .groupby(
        [
            "value",
            "next_state"
        ]
    )
    .agg(
        transition_count=(
            "next_state",
            "count"
        ),
        total_duration_seconds=(
            "duration_seconds",
            "sum"
        ),
        average_duration_seconds=(
            "duration_seconds",
            "mean"
        ),
        minimum_duration_seconds=(
            "duration_seconds",
            "min"
        ),
        maximum_duration_seconds=(
            "duration_seconds",
            "max"
        )
    )
    .reset_index()
    .rename(
        columns={
            "value": "from_state",
            "next_state": "to_state"
        }
    )
    .sort_values(
        "transition_count",
        ascending=False
    )
)


print()
print("MACHINE STATE TRANSITION PROFILE")
print("-" * 70)

print(
    transition_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 7. TRANSITION COUNTS
# ----------------------------------------------------------------------

print()
print("TRANSITION COUNTS")
print("-" * 70)

for _, row in transition_summary.iterrows():

    print(
        f"{str(row['from_state']):15s}"
        f" -> "
        f"{str(row['to_state']):15s}"
        f" : "
        f"{int(row['transition_count'])}"
    )


# ----------------------------------------------------------------------
# 8. STATE TRANSITION MATRIX
# ----------------------------------------------------------------------

transition_matrix = pd.crosstab(
    transitions["value"],
    transitions["next_state"]
)


print()
print("STATE TRANSITION MATRIX")
print("-" * 70)

print(
    transition_matrix.to_string()
)


# ----------------------------------------------------------------------
# 9. STATE-TO-STATE PROBABILITIES
# ----------------------------------------------------------------------
# For each starting state, calculate the probability of moving
# to each next state.
#
# This is useful for understanding machine behavior as a
# transition system.

transition_probability = (
    pd.crosstab(
        transitions["value"],
        transitions["next_state"],
        normalize="index"
    )
    * 100
)


print()
print("STATE TRANSITION PROBABILITIES")
print("-" * 70)

print(
    transition_probability.round(
        2
    ).to_string()
)


# ----------------------------------------------------------------------
# 10. IMPORTANT PRODUCTION TRANSITIONS
# ----------------------------------------------------------------------

important_pairs = [
    ("READY", "ACTIVE"),
    ("ACTIVE", "READY"),
    ("ACTIVE", "INTERRUPTED"),
    ("INTERRUPTED", "READY"),
    ("READY", "INTERRUPTED"),
    ("INTERRUPTED", "ACTIVE")
]


important_rows = []

for from_state, to_state in important_pairs:

    matches = transitions[
        (
            transitions["value"]
            .astype(str)
            .str.upper()
            == from_state
        )
        &
        (
            transitions["next_state"]
            .astype(str)
            .str.upper()
            == to_state
        )
    ]

    if not matches.empty:

        important_rows.append(
            {
                "from_state": from_state,
                "to_state": to_state,
                "transition_count": len(matches),
                "average_seconds": (
                    matches[
                        "duration_seconds"
                    ].mean()
                ),
                "minimum_seconds": (
                    matches[
                        "duration_seconds"
                    ].min()
                ),
                "maximum_seconds": (
                    matches[
                        "duration_seconds"
                    ].max()
                )
            }
        )


important_transitions = pd.DataFrame(
    important_rows
)


print()
print("IMPORTANT PRODUCTION TRANSITIONS")
print("-" * 70)

if important_transitions.empty:

    print(
        "No important production transitions observed."
    )

else:

    print(
        important_transitions.to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 11. INTERRUPTION TRANSITIONS
# ----------------------------------------------------------------------

interruption_transitions = transitions[
    transitions["next_state"]
    .astype(str)
    .str.upper()
    == "INTERRUPTED"
].copy()


print()
print("INTERRUPTION TRANSITIONS")
print("-" * 70)

print(
    f"Transitions into INTERRUPTED : "
    f"{len(interruption_transitions)}"
)

if not interruption_transitions.empty:

    print(
        interruption_transitions[
            [
                "timestamp",
                "value",
                "next_state",
                "duration_seconds"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 12. READY TRANSITIONS
# ----------------------------------------------------------------------

ready_transitions = transitions[
    transitions["next_state"]
    .astype(str).str.upper()
    == "READY"
].copy()


print()
print("TRANSITIONS INTO READY")
print("-" * 70)

print(
    f"Transitions into READY : "
    f"{len(ready_transitions)}"
)

if not ready_transitions.empty:

    print(
        ready_transitions[
            [
                "timestamp",
                "value",
                "next_state",
                "duration_seconds"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 13. ACTIVE TRANSITIONS
# ----------------------------------------------------------------------

active_transitions = transitions[
    transitions["value"]
    .astype(str).str.upper()
    == "ACTIVE"
].copy()


print()
print("TRANSITIONS FROM ACTIVE")
print("-" * 70)

if not active_transitions.empty:

    print(
        active_transitions[
            [
                "timestamp",
                "value",
                "next_state",
                "duration_seconds"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 14. STATE DURATION PROFILE
# ----------------------------------------------------------------------

state_duration = (
    transitions
    .groupby("value")[
        "duration_seconds"
    ]
    .agg(
        observations="count",
        total_seconds="sum",
        average_seconds="mean",
        minimum_seconds="min",
        maximum_seconds="max"
    )
    .reset_index()
    .rename(
        columns={
            "value": "state"
        }
    )
    .sort_values(
        "total_seconds",
        ascending=False
    )
)


print()
print("STATE DURATION PROFILE")
print("-" * 70)

print(
    state_duration.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 15. RAPID STATE CHANGES
# ----------------------------------------------------------------------
# Identify state periods shorter than 10 seconds.
#
# These may represent brief machine interventions,
# transient states, or operational micro-events.

rapid_changes = transitions[
    transitions["duration_seconds"] < 10
].copy()


print()
print("RAPID STATE CHANGES")
print("-" * 70)

print(
    f"State periods shorter than 10 seconds : "
    f"{len(rapid_changes)}"
)

if not rapid_changes.empty:

    print(
        rapid_changes[
            [
                "timestamp",
                "value",
                "next_state",
                "duration_seconds"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 16. ACTIVE -> INTERRUPTED ANALYSIS
# ----------------------------------------------------------------------

active_interrupted = transitions[
    (
        transitions["value"]
        .astype(str)
        .str.upper()
        == "ACTIVE"
    )
    &
    (
        transitions["next_state"]
        .astype(str)
        .str.upper()
        == "INTERRUPTED"
    )
].copy()


print()
print("ACTIVE -> INTERRUPTED ANALYSIS")
print("-" * 70)

print(
    f"ACTIVE -> INTERRUPTED transitions : "
    f"{len(active_interrupted)}"
)

if not active_interrupted.empty:

    print(
        active_interrupted[
            [
                "timestamp",
                "duration_seconds",
                "next_state"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 17. ACTIVE -> READY ANALYSIS
# ----------------------------------------------------------------------

active_ready = transitions[
    (
        transitions["value"]
        .astype(str)
        .str.upper()
        == "ACTIVE"
    )
    &
    (
        transitions["next_state"]
        .astype(str)
        .str.upper()
        == "READY"
    )
].copy()


print()
print("ACTIVE -> READY ANALYSIS")
print("-" * 70)

print(
    f"ACTIVE -> READY transitions : "
    f"{len(active_ready)}"
)

if not active_ready.empty:

    print(
        active_ready[
            [
                "timestamp",
                "duration_seconds",
                "next_state"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 18. TRANSITION RISK PROFILE
# ----------------------------------------------------------------------
# Rank transitions that terminate ACTIVE operation.
#
# This does not claim causality.
# It identifies machine-state outcomes associated with the
# end of ACTIVE periods.

risk_rows = []

active_total = len(
    transitions[
        transitions["value"]
        .astype(str)
        .str.upper()
        == "ACTIVE"
    ]
)

if active_total > 0:

    active_destinations = (
        transitions[
            transitions["value"]
            .astype(str)
            .str.upper()
            == "ACTIVE"
        ]
        .groupby(
            "next_state"
        )
        .size()
        .reset_index(
            name="transition_count"
        )
    )

    active_destinations[
        "transition_share_percent"
    ] = (
        active_destinations[
            "transition_count"
        ]
        / active_total
        * 100
    )

    risk_rows = active_destinations[
        [
            "next_state",
            "transition_count",
            "transition_share_percent"
        ]
    ].copy()


print()
print()
print("ACTIVE STATE DESTINATION PROFILE")
print("-" * 70)

if not risk_rows.empty:

    print(
        risk_rows.to_string(
            index=False
        )
    )

else:

    print(
        "No ACTIVE state transitions available."
    )


# ----------------------------------------------------------------------
# 19. SAVE OUTPUTS
# ----------------------------------------------------------------------

transition_file = (
    ANALYSIS_DIR
    / "GFAgie01_machine_state_transitions.csv"
)

transition_summary_file = (
    ANALYSIS_DIR
    / "GFAgie01_machine_state_transition_summary.csv"
)

transition_probability_file = (
    ANALYSIS_DIR
    / "GFAgie01_machine_state_transition_probabilities.csv"
)

state_duration_file = (
    ANALYSIS_DIR
    / "GFAgie01_machine_state_duration_profile.csv"
)

important_transition_file = (
    ANALYSIS_DIR
    / "GFAgie01_important_machine_transitions.csv"
)


transitions.to_csv(
    transition_file,
    index=False
)

transition_summary.to_csv(
    transition_summary_file,
    index=False
)

transition_probability.to_csv(
    transition_probability_file
)

state_duration.to_csv(
    state_duration_file,
    index=False
)

important_transitions.to_csv(
    important_transition_file,
    index=False
)


# ----------------------------------------------------------------------
# 20. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("MACHINE STATE TRANSITION ANALYSIS COMPLETE")
print("=" * 70)

print()
print("Key observations:")

print(
    f"1. Execution state records : "
    f"{len(execution)}"
)

print(
    f"2. State transitions : "
    f"{len(transitions)}"
)

print(
    f"3. Unique transition types : "
    f"{len(transition_summary)}"
)

print(
    f"4. ACTIVE -> READY transitions : "
    f"{len(active_ready)}"
)

print(
    f"5. ACTIVE -> INTERRUPTED transitions : "
    f"{len(active_interrupted)}"
)

print(
    f"6. Rapid state periods (<10 sec) : "
    f"{len(rapid_changes)}"
)

if not transition_summary.empty:

    top_transition = (
        transition_summary.iloc[0]
    )

    print(
        f"7. Most frequent transition : "
        f"{top_transition['from_state']} "
        f"-> "
        f"{top_transition['to_state']}"
    )

    print(
        f"8. Transition count : "
        f"{int(top_transition['transition_count'])}"
    )


print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Transitions : {transition_file}"
)

print(
    f"Transition summary : "
    f"{transition_summary_file}"
)

print(
    f"Transition probabilities : "
    f"{transition_probability_file}"
)

print(
    f"State duration profile : "
    f"{state_duration_file}"
)

print(
    f"Important transitions : "
    f"{important_transition_file}"
)

print()
print("=" * 70)
import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT SEQUENCE ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = BASE_DIR / "raw" / "GFAgie01"
ANALYSIS_DIR = BASE_DIR / "03_Analysis_Data"

raw_file = RAW_DIR / "GFAgie01-20160502-20160503.txt"

active_file = (
    ANALYSIS_DIR
    / "GFAgie01_active_periods.csv"
)

event_context_file = (
    ANALYSIS_DIR
    / "GFAgie01_event_root_cause_analysis.csv"
)

# ----------------------------------------------------------------------
# 2. LOAD RAW EVENT DATA
# ----------------------------------------------------------------------
# The NIST file contains both machine-state records and event records.
#
# Normal record:
# timestamp | data_item | value
#
# Event record:
# timestamp | data_item | severity | code | ... | message
#
# We parse manually so that event structure is preserved.

records = []

with open(
    raw_file,
    "r",
    encoding="utf-8",
    errors="replace"
) as f:

    for line_number, line in enumerate(f, start=1):

        line = line.rstrip("\r\n")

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

raw = pd.DataFrame(records)

raw["timestamp"] = pd.to_datetime(
    raw["timestamp"],
    errors="coerce",
    utc=True
)

raw = (
    raw
    .dropna(subset=["timestamp"])
    .sort_values("timestamp")
    .reset_index(drop=True)
)

print()
print("RAW DATA")
print("-" * 70)

print(
    f"Rows : {len(raw):,}"
)

# ----------------------------------------------------------------------
# 3. LOAD ACTIVE PERIODS
# ----------------------------------------------------------------------

active = pd.read_csv(
    active_file
)

active["active_start"] = pd.to_datetime(
    active["active_start"],
    errors="coerce",
    utc=True
)

active["active_end"] = pd.to_datetime(
    active["active_end"],
    errors="coerce",
    utc=True
)

active["duration_seconds"] = pd.to_numeric(
    active["duration_seconds"],
    errors="coerce"
)

active = (
    active
    .sort_values("active_start")
    .reset_index(drop=True)
)

print()
print("ACTIVE PERIOD DATA")
print("-" * 70)

print(
    f"Active periods : {len(active)}"
)

# ----------------------------------------------------------------------
# 4. EXTRACT EVENTS
# ----------------------------------------------------------------------
# Events are records containing a message.
#
# This deliberately uses the raw event records rather than relying
# exclusively on the output of script 07.

events = raw[
    raw["message"].notna()
].copy()

events = (
    events
    .sort_values("timestamp")
    .reset_index(drop=True)
)

print()
print("EVENT DATA")
print("-" * 70)

print(
    f"Events : {len(events)}"
)

# ----------------------------------------------------------------------
# 5. ASSIGN EVENT TO ACTIVE PERIOD
# ----------------------------------------------------------------------

def find_active_period(timestamp):

    matches = active[
        (active["active_start"] <= timestamp)
        &
        (
            active["active_end"].isna()
            |
            (active["active_end"] >= timestamp)
        )
    ]

    if matches.empty:

        return None

    return matches.index[0]


event_period_ids = []

for timestamp in events["timestamp"]:

    event_period_ids.append(
        find_active_period(timestamp)
    )

events["active_period_id"] = event_period_ids

# ----------------------------------------------------------------------
# 6. ADD MACHINE CONTEXT
# ----------------------------------------------------------------------
# For every event we identify:
#
# - execution state
# - program
# - operating mode
#
# These are state-at-event-time values, not causal classifications.

execution = raw[
    raw["data_item"].astype(str).str.lower()
    == "execution"
].copy()

program = raw[
    raw["data_item"].astype(str).str.lower()
    == "program"
].copy()

mode = raw[
    raw["data_item"].astype(str).str.lower()
    == "mode"
].copy()


def state_at_time(events_df, timestamp):

    matching = events_df[
        events_df["timestamp"] <= timestamp
    ]

    if matching.empty:

        return "UNKNOWN"

    return matching.iloc[-1]["value"]


events["execution_state"] = events[
    "timestamp"
].apply(
    lambda x:
        state_at_time(execution, x)
)

events["program"] = events[
    "timestamp"
].apply(
    lambda x:
        state_at_time(program, x)
)

events["mode"] = events[
    "timestamp"
].apply(
    lambda x:
        state_at_time(mode, x)
)

# ----------------------------------------------------------------------
# 7. EVENT-TO-EVENT SEQUENCE
# ----------------------------------------------------------------------
# For every event we identify the immediately preceding and following
# event in chronological order.
#
# This allows us to study temporal event chains.

events["previous_event_timestamp"] = (
    events["timestamp"].shift(1)
)

events["previous_event_code"] = (
    events["code"].shift(1)
)

events["previous_event_message"] = (
    events["message"].shift(1)
)

events["previous_event_severity"] = (
    events["value"].shift(1)
)

events["next_event_timestamp"] = (
    events["timestamp"].shift(-1)
)

events["next_event_code"] = (
    events["code"].shift(-1)
)

events["next_event_message"] = (
    events["message"].shift(-1)
)

events["next_event_severity"] = (
    events["value"].shift(-1)
)

events["seconds_since_previous_event"] = (
    events["timestamp"]
    - events["previous_event_timestamp"]
).dt.total_seconds()

events["seconds_until_next_event"] = (
    events["next_event_timestamp"]
    - events["timestamp"]
).dt.total_seconds()

# ----------------------------------------------------------------------
# 8. DETERMINE WHETHER EVENT PRECEDED A STATE CHANGE
# ----------------------------------------------------------------------
# We compare the event's execution state with the next execution
# state following the event.
#
# This is temporal association, not causal proof.

execution_events = execution[
    [
        "timestamp",
        "value"
    ]
].copy()

execution_events = (
    execution_events
    .sort_values("timestamp")
    .reset_index(drop=True)
)

next_states = []

seconds_to_state_change = []

for timestamp in events["timestamp"]:

    future_states = execution_events[
        execution_events["timestamp"] > timestamp
    ]

    if future_states.empty:

        next_states.append(None)
        seconds_to_state_change.append(None)

    else:

        next_state = future_states.iloc[0]

        next_states.append(
            next_state["value"]
        )

        seconds_to_state_change.append(
            (
                next_state["timestamp"]
                - timestamp
            ).total_seconds()
        )

events["next_execution_state"] = next_states

events["seconds_to_next_state_change"] = (
    seconds_to_state_change
)

events["state_changed_after_event"] = (
    events["next_execution_state"]
    .notna()
    &
    (
        events["next_execution_state"]
        != events["execution_state"]
    )
)

# ----------------------------------------------------------------------
# 9. DETERMINE WHETHER EVENT PRECEDED INTERRUPTION
# ----------------------------------------------------------------------
# We look for the next execution state after the event.
#
# If that state is INTERRUPTED, the event immediately preceded an
# interruption at the execution-state level.

events["preceded_interruption"] = (
    events["next_execution_state"]
    .astype(str)
    .str.upper()
    .eq("INTERRUPTED")
)

events["preceded_ready"] = (
    events["next_execution_state"]
    .astype(str)
    .str.upper()
    .eq("READY")
)

# ----------------------------------------------------------------------
# 10. EVENT SEQUENCE DATASET
# ----------------------------------------------------------------------

sequence_columns = [
    "timestamp",
    "value",
    "code",
    "message",
    "execution_state",
    "program",
    "mode",
    "active_period_id",
    "previous_event_timestamp",
    "previous_event_severity",
    "previous_event_code",
    "previous_event_message",
    "seconds_since_previous_event",
    "next_event_timestamp",
    "next_event_severity",
    "next_event_code",
    "next_event_message",
    "seconds_until_next_event",
    "next_execution_state",
    "seconds_to_next_state_change",
    "state_changed_after_event",
    "preceded_interruption",
    "preceded_ready"
]

sequence = events[
    sequence_columns
].copy()

sequence = sequence.rename(
    columns={
        "timestamp": "event_timestamp",
        "value": "severity"
    }
)

# ----------------------------------------------------------------------
# 11. EVENT SEQUENCE PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT SEQUENCE PROFILE")
print("-" * 70)

sequence_pairs = sequence[
    sequence["next_event_code"].notna()
].copy()

if sequence_pairs.empty:

    print(
        "No event-to-event sequences available."
    )

else:

    print(
        f"Event transitions : "
        f"{len(sequence_pairs)}"
    )

    print()
    print(
        sequence_pairs[
            [
                "event_timestamp",
                "severity",
                "code",
                "message",
                "seconds_until_next_event",
                "next_event_severity",
                "next_event_code",
                "next_event_message"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 12. EVENT TRANSITION SUMMARY
# ----------------------------------------------------------------------
# Example:
#
# 81000046 -> 81000046
#
# or
#
# 81000046 -> 454A
#
# This gives us the most common event-to-event transitions.

transition_summary = pd.DataFrame()

if not sequence_pairs.empty:

    transition_summary = (
        sequence_pairs
        .groupby(
            [
                "code",
                "next_event_code"
            ]
        )
        .agg(
            transition_count=(
                "event_timestamp",
                "count"
            ),
            average_seconds_between_events=(
                "seconds_until_next_event",
                "mean"
            ),
            minimum_seconds_between_events=(
                "seconds_until_next_event",
                "min"
            ),
            maximum_seconds_between_events=(
                "seconds_until_next_event",
                "max"
            )
        )
        .reset_index()
        .sort_values(
            "transition_count",
            ascending=False
        )
    )

print()
print("EVENT TRANSITION SUMMARY")
print("-" * 70)

if transition_summary.empty:

    print(
        "No event transitions available."
    )

else:

    print(
        transition_summary.to_string(
            index=False
        )
    )

# ----------------------------------------------------------------------
# 13. EVENT CLUSTER ANALYSIS
# ----------------------------------------------------------------------
# We classify events occurring within 60 seconds of one another as
# belonging to the same temporal cluster.
#
# This is deliberately a simple analytical threshold.
# It is not being presented as a proven causal threshold.

CLUSTER_THRESHOLD_SECONDS = 60

cluster_ids = []

current_cluster = 0

for i, timestamp in enumerate(
    sequence["event_timestamp"]
):

    if i == 0:

        current_cluster = 1

    else:

        previous_timestamp = sequence.loc[
            i - 1,
            "event_timestamp"
        ]

        gap = (
            timestamp - previous_timestamp
        ).total_seconds()

        if gap > CLUSTER_THRESHOLD_SECONDS:

            current_cluster += 1

    cluster_ids.append(
        current_cluster
    )

sequence["event_cluster_id"] = cluster_ids

cluster_summary = (
    sequence
    .groupby("event_cluster_id")
    .agg(
        cluster_start=(
            "event_timestamp",
            "min"
        ),
        cluster_end=(
            "event_timestamp",
            "max"
        ),
        event_count=(
            "event_timestamp",
            "count"
        ),
        fault_count=(
            "severity",
            lambda x:
                x.astype(str)
                .str.upper()
                .eq("FAULT")
                .sum()
        ),
        warning_count=(
            "severity",
            lambda x:
                x.astype(str)
                .str.upper()
                .eq("WARNING")
                .sum()
        )
    )
    .reset_index()
)

cluster_summary["cluster_duration_seconds"] = (
    cluster_summary["cluster_end"]
    - cluster_summary["cluster_start"]
).dt.total_seconds()

cluster_summary = cluster_summary.sort_values(
    "event_count",
    ascending=False
)

print()
print("EVENT CLUSTERS")
print("-" * 70)

print(
    cluster_summary.to_string(
        index=False
    )
)

# ----------------------------------------------------------------------
# 14. EVENTS PRECEDING INTERRUPTIONS
# ----------------------------------------------------------------------

interruption_events = sequence[
    sequence["preceded_interruption"]
].copy()

print()
print("EVENTS PRECEDING INTERRUPTIONS")
print("-" * 70)

if interruption_events.empty:

    print(
        "No events immediately preceded an "
        "INTERRUPTED execution state."
    )

else:

    print(
        interruption_events[
            [
                "event_timestamp",
                "severity",
                "code",
                "message",
                "execution_state",
                "next_execution_state",
                "seconds_to_next_state_change",
                "program",
                "mode"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 15. EVENTS PRECEDING READY
# ----------------------------------------------------------------------

ready_events = sequence[
    sequence["preceded_ready"]
].copy()

print()
print("EVENTS PRECEDING READY")
print("-" * 70)

if ready_events.empty:

    print(
        "No events immediately preceded "
        "a READY execution state."
    )

else:

    print(
        ready_events[
            [
                "event_timestamp",
                "severity",
                "code",
                "message",
                "execution_state",
                "next_execution_state",
                "seconds_to_next_state_change"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 16. EVENT DENSITY / CLUSTER RISK
# ----------------------------------------------------------------------
# We calculate the number of events in each active period and the
# corresponding event rate.

period_event_counts = (
    sequence
    .dropna(subset=["active_period_id"])
    .groupby("active_period_id")
    .agg(
        event_count=(
            "event_timestamp",
            "count"
        ),
        fault_count=(
            "severity",
            lambda x:
                x.astype(str)
                .str.upper()
                .eq("FAULT")
                .sum()
        ),
        warning_count=(
            "severity",
            lambda x:
                x.astype(str)
                .str.upper()
                .eq("WARNING")
                .sum()
        )
    )
)

period_analysis = active.copy()

period_analysis["active_period_id"] = (
    period_analysis.index
)

period_analysis = period_analysis.merge(
    period_event_counts,
    on="active_period_id",
    how="left"
)

period_analysis[
    [
        "event_count",
        "fault_count",
        "warning_count"
    ]
] = (
    period_analysis[
        [
            "event_count",
            "fault_count",
            "warning_count"
        ]
    ]
    .fillna(0)
)

period_analysis["events_per_active_minute"] = (
    period_analysis["event_count"]
    /
    (
        period_analysis["duration_seconds"]
        / 60
    )
)

print()
print("EVENT DENSITY BY ACTIVE PERIOD")
print("-" * 70)

print(
    period_analysis[
        [
            "active_period_id",
            "active_start",
            "active_end",
            "duration_seconds",
            "event_count",
            "fault_count",
            "warning_count",
            "events_per_active_minute",
            "mode",
            "program",
            "end_state"
        ]
    ]
    .sort_values(
        "event_count",
        ascending=False
    )
    .to_string(index=False)
)

# ----------------------------------------------------------------------
# 17. ROOT-CAUSE SEQUENCE CANDIDATES
# ----------------------------------------------------------------------
# We identify repeated temporal patterns that deserve investigation.
#
# This section does NOT declare causality.
#
# A candidate pattern is:
#
# event
#   ->
# another event within 60 seconds
#   ->
# machine state change
#
# These are operational investigation candidates.

candidates = sequence[
    (
        sequence["seconds_until_next_event"].notna()
    )
    &
    (
        sequence["seconds_until_next_event"]
        <= CLUSTER_THRESHOLD_SECONDS
    )
    &
    (
        sequence["state_changed_after_event"]
    )
].copy()

print()
print("ROOT-CAUSE SEQUENCE CANDIDATES")
print("-" * 70)

if candidates.empty:

    print(
        "No event sequences met the investigation criteria."
    )

else:

    print(
        candidates[
            [
                "event_timestamp",
                "severity",
                "code",
                "message",
                "seconds_until_next_event",
                "next_event_code",
                "next_event_message",
                "next_execution_state",
                "seconds_to_next_state_change",
                "program",
                "mode"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 18. OUTPUT FILES
# ----------------------------------------------------------------------

sequence_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_sequence_analysis.csv"
)

transition_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_transition_summary.csv"
)

cluster_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_clusters.csv"
)

period_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_sequence_period_analysis.csv"
)

candidate_output = (
    ANALYSIS_DIR
    / "GFAgie01_root_cause_sequence_candidates.csv"
)

sequence.to_csv(
    sequence_output,
    index=False
)

transition_summary.to_csv(
    transition_output,
    index=False
)

cluster_summary.to_csv(
    cluster_output,
    index=False
)

period_analysis.to_csv(
    period_output,
    index=False
)

candidates.to_csv(
    candidate_output,
    index=False
)

# ----------------------------------------------------------------------
# 19. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("EVENT SEQUENCE ANALYSIS COMPLETE")
print("=" * 70)

print()
print("Key observations:")

print(
    f"1. Total events : "
    f"{len(sequence)}"
)

print(
    f"2. Event transitions : "
    f"{len(sequence_pairs)}"
)

print(
    f"3. Event clusters : "
    f"{len(cluster_summary)}"
)

print(
    f"4. Events preceding interruptions : "
    f"{len(interruption_events)}"
)

print(
    f"5. Events preceding READY : "
    f"{len(ready_events)}"
)

print(
    f"6. Root-cause sequence candidates : "
    f"{len(candidates)}"
)

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Sequence analysis : "
    f"{sequence_output}"
)

print(
    f"Transition summary : "
    f"{transition_output}"
)

print(
    f"Event clusters : "
    f"{cluster_output}"
)

print(
    f"Period analysis : "
    f"{period_output}"
)

print(
    f"Root-cause candidates : "
    f"{candidate_output}"
)

print()
print("=" * 70)
import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT ROOT CAUSE ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = BASE_DIR / "raw" / "GFAgie01"
ANALYSIS_DIR = BASE_DIR / "03_Analysis_Data"

raw_event_file = (
    RAW_DIR
    / "GFAgie01-20160502-20160503.txt"
)

active_file = (
    ANALYSIS_DIR
    / "GFAgie01_active_periods.csv"
)

# ----------------------------------------------------------------------
# 2. LOAD ACTIVE PERIODS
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

print()
print("ACTIVE PERIOD DATA")
print("-" * 70)

print(
    f"Active periods : {len(active)}"
)

print(
    f"Completed active periods : "
    f"{active['duration_seconds'].notna().sum()}"
)

# ----------------------------------------------------------------------
# 3. READ RAW NIST EVENT STREAM
# ----------------------------------------------------------------------
#
# Normal records:
#
# timestamp | data_item | value
#
# Event records:
#
# timestamp | data_item | severity | code | ... | message
#
# We retain the event structure rather than treating the raw file
# as a conventional CSV file.
# ----------------------------------------------------------------------

records = []

with open(
    raw_event_file,
    "r",
    encoding="utf-8",
    errors="replace"
) as f:

    for line_number, line in enumerate(
        f,
        start=1
    ):

        line = line.rstrip("\r\n")

        if not line:
            continue

        parts = line.split("|")

        if len(parts) < 4:
            continue

        message = None

        for item in reversed(parts[4:]):

            if item.strip():

                message = item.strip()
                break

        records.append(
            {
                "timestamp": parts[0],
                "data_item": parts[1],
                "severity": parts[2],
                "code": parts[3],
                "message": message
            }
        )

events = pd.DataFrame(records)

events["timestamp"] = pd.to_datetime(
    events["timestamp"],
    errors="coerce",
    utc=True
)

events = events.dropna(
    subset=["timestamp"]
).copy()

# Keep only records that contain an actual event message.

events = events[
    events["message"].notna()
].copy()

events = events.sort_values(
    "timestamp"
).reset_index(
    drop=True
)

print()
print("EVENT DATA")
print("-" * 70)

print(
    f"Events : {len(events):,}"
)

# ----------------------------------------------------------------------
# 4. STANDARDIZE EVENT FIELDS
# ----------------------------------------------------------------------

events["severity"] = (
    events["severity"]
    .astype(str)
    .str.strip()
    .str.upper()
)

events["code"] = (
    events["code"]
    .astype(str)
    .str.strip()
)

events["message"] = (
    events["message"]
    .astype(str)
    .str.strip()
)

# ----------------------------------------------------------------------
# 5. EVENT SEVERITY PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT SEVERITY PROFILE")
print("-" * 70)

severity_summary = (
    events
    .groupby("severity")
    .size()
    .reset_index(
        name="event_count"
    )
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    severity_summary.to_string(
        index=False
    )
)

# ----------------------------------------------------------------------
# 6. EVENT CODE PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT CODE PROFILE")
print("-" * 70)

code_summary = (
    events
    .groupby(
        ["severity", "code"]
    )
    .size()
    .reset_index(
        name="event_count"
    )
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    code_summary.to_string(
        index=False
    )
)

# ----------------------------------------------------------------------
# 7. EVENT MESSAGE PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT MESSAGE PROFILE")
print("-" * 70)

message_summary = (
    events
    .groupby(
        ["severity", "code", "message"]
    )
    .size()
    .reset_index(
        name="event_count"
    )
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    message_summary.to_string(
        index=False
    )
)

# ----------------------------------------------------------------------
# 8. ASSOCIATE EVENTS WITH ACTIVE PERIODS
# ----------------------------------------------------------------------
#
# An event is associated with an ACTIVE period when:
#
# active_start <= event_timestamp <= active_end
#
# This establishes temporal association.
#
# It does NOT establish causality.
# ----------------------------------------------------------------------

event_context = []

for _, event in events.iterrows():

    matches = active[
        (active["active_start"] <= event["timestamp"])
        &
        (
            active["active_end"].isna()
            |
            (
                active["active_end"]
                >= event["timestamp"]
            )
        )
    ]

    if matches.empty:

        event_context.append(
            {
                "event_timestamp":
                    event["timestamp"],
                "severity":
                    event["severity"],
                "code":
                    event["code"],
                "message":
                    event["message"],
                "associated_with_active":
                    False,
                "active_start":
                    pd.NaT,
                "active_end":
                    pd.NaT,
                "active_duration_seconds":
                    None,
                "end_state":
                    None,
                "mode":
                    None,
                "program":
                    None
            }
        )

    else:

        period = matches.iloc[0]

        event_context.append(
            {
                "event_timestamp":
                    event["timestamp"],
                "severity":
                    event["severity"],
                "code":
                    event["code"],
                "message":
                    event["message"],
                "associated_with_active":
                    True,
                "active_start":
                    period["active_start"],
                "active_end":
                    period["active_end"],
                "active_duration_seconds":
                    period["duration_seconds"],
                "end_state":
                    period["end_state"],
                "mode":
                    period["mode"],
                "program":
                    period["program"]
            }
        )

event_context = pd.DataFrame(
    event_context
)

# ----------------------------------------------------------------------
# 9. ASSOCIATION PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT / ACTIVE PERIOD ASSOCIATION")
print("-" * 70)

associated_count = (
    event_context["associated_with_active"]
    .sum()
)

unassociated_count = (
    len(event_context)
    - associated_count
)

print(
    f"Total events : {len(event_context)}"
)

print(
    f"Events during ACTIVE periods : "
    f"{associated_count}"
)

print(
    f"Events outside ACTIVE periods : "
    f"{unassociated_count}"
)

if len(event_context) > 0:

    associated_pct = (
        associated_count
        / len(event_context)
        * 100
    )

else:

    associated_pct = 0

print(
    f"Share of events during ACTIVE periods : "
    f"{associated_pct:.2f} %"
)

# ----------------------------------------------------------------------
# 10. EVENT-ASSOCIATED ACTIVE PERIODS
# ----------------------------------------------------------------------

associated = event_context[
    event_context["associated_with_active"]
].copy()

print()
print("EVENT-ASSOCIATED ACTIVE PERIODS")
print("-" * 70)

if associated.empty:

    print(
        "No events occurred during ACTIVE periods."
    )

else:

    affected_periods = (
        associated[
            [
                "active_start",
                "active_end",
                "active_duration_seconds",
                "mode",
                "program"
            ]
        ]
        .drop_duplicates()
        .sort_values("active_start")
    )

    print(
        affected_periods.to_string(
            index=False
        )
    )

# ----------------------------------------------------------------------
# 11. EVENT-ASSOCIATED ACTIVE TIME
# ----------------------------------------------------------------------

print()
print("EVENT-ASSOCIATED ACTIVE TIME")
print("-" * 70)

if not associated.empty:

    affected_periods = (
        associated[
            [
                "active_start",
                "active_end",
                "active_duration_seconds"
            ]
        ]
        .drop_duplicates()
    )

    affected_active_seconds = (
        affected_periods[
            "active_duration_seconds"
        ]
        .sum()
    )

    total_active_seconds = (
        active["duration_seconds"]
        .sum()
    )

    print(
        f"Affected active periods : "
        f"{len(affected_periods)}"
    )

    print(
        f"Associated active time : "
        f"{affected_active_seconds:.2f} seconds"
    )

    print(
        f"Associated active time : "
        f"{affected_active_seconds / 60:.2f} minutes"
    )

    if total_active_seconds > 0:

        affected_pct = (
            affected_active_seconds
            / total_active_seconds
            * 100
        )

    else:

        affected_pct = 0

    print(
        f"Share of active time : "
        f"{affected_pct:.2f} %"
    )

else:

    affected_active_seconds = 0
    affected_pct = 0

    print(
        "No event-associated active time."
    )

# ----------------------------------------------------------------------
# 12. EVENTS BY PROGRAM
# ----------------------------------------------------------------------

print()
print("EVENTS BY PROGRAM")
print("-" * 70)

program_event_summary = (
    associated
    .groupby("program")
    .agg(
        event_count=("message", "count"),
        fault_count=(
            "severity",
            lambda x:
                (x == "FAULT").sum()
        ),
        warning_count=(
            "severity",
            lambda x:
                (x == "WARNING").sum()
        ),
        affected_active_periods=(
            "active_start",
            "nunique"
        ),
        affected_active_seconds=(
            "active_duration_seconds",
            "sum"
        )
    )
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    program_event_summary.to_string()
)

# ----------------------------------------------------------------------
# 13. EVENTS BY OPERATING MODE
# ----------------------------------------------------------------------

print()
print("EVENTS BY OPERATING MODE")
print("-" * 70)

mode_event_summary = (
    associated
    .groupby("mode")
    .agg(
        event_count=("message", "count"),
        fault_count=(
            "severity",
            lambda x:
                (x == "FAULT").sum()
        ),
        warning_count=(
            "severity",
            lambda x:
                (x == "WARNING").sum()
        ),
        affected_active_periods=(
            "active_start",
            "nunique"
        ),
        affected_active_seconds=(
            "active_duration_seconds",
            "sum"
        )
    )
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    mode_event_summary.to_string()
)

# ----------------------------------------------------------------------
# 14. EVENTS BY ACTIVE PERIOD
# ----------------------------------------------------------------------

print()
print("EVENTS BY ACTIVE PERIOD")
print("-" * 70)

period_event_summary = (
    associated
    .groupby(
        [
            "active_start",
            "active_end",
            "program",
            "mode",
            "end_state"
        ]
    )
    .agg(
        event_count=("message", "count"),
        fault_count=(
            "severity",
            lambda x:
                (x == "FAULT").sum()
        ),
        warning_count=(
            "severity",
            lambda x:
                (x == "WARNING").sum()
        ),
        active_duration_seconds=(
            "active_duration_seconds",
            "first"
        )
    )
    .reset_index()
    .sort_values(
        "event_count",
        ascending=False
    )
)

print(
    period_event_summary.to_string(
        index=False
    )
)

# ----------------------------------------------------------------------
# 15. INTERRUPTED PERIOD EVENT ANALYSIS
# ----------------------------------------------------------------------

print()
print("INTERRUPTED PERIOD EVENT ANALYSIS")
print("-" * 70)

interrupted_events = associated[
    associated["end_state"]
    .astype(str)
    .str.upper()
    .eq("INTERRUPTED")
].copy()

if interrupted_events.empty:

    print(
        "No events associated with interrupted "
        "active periods."
    )

else:

    print(
        interrupted_events[
            [
                "event_timestamp",
                "severity",
                "code",
                "message",
                "active_duration_seconds",
                "mode",
                "program"
            ]
        ].to_string(
            index=False
        )
    )

# ----------------------------------------------------------------------
# 16. EVENT CONCENTRATION / ROOT CAUSE RANKING
# ----------------------------------------------------------------------
#
# Ranking is based on observed event frequency.
#
# This is a diagnostic prioritization, not a causal ranking.
# ----------------------------------------------------------------------

print()
print("EVENT ROOT CAUSE PRIORITY PROFILE")
print("-" * 70)

root_cause_summary = (
    associated
    .groupby(
        [
            "severity",
            "code",
            "message"
        ]
    )
    .agg(
        event_count=("message", "count"),
        affected_active_periods=(
            "active_start",
            "nunique"
        ),
        affected_active_seconds=(
            "active_duration_seconds",
            "sum"
        )
    )
    .reset_index()
)

if not root_cause_summary.empty:

    root_cause_summary[
        "event_share_percent"
    ] = (
        root_cause_summary["event_count"]
        / root_cause_summary["event_count"].sum()
        * 100
    )

    root_cause_summary = (
        root_cause_summary
        .sort_values(
            [
                "event_count",
                "affected_active_seconds"
            ],
            ascending=False
        )
        .reset_index(
            drop=True
        )
    )

    root_cause_summary[
        "priority_rank"
    ] = (
        root_cause_summary.index + 1
    )

    print(
        root_cause_summary[
            [
                "priority_rank",
                "severity",
                "code",
                "message",
                "event_count",
                "event_share_percent",
                "affected_active_periods",
                "affected_active_seconds"
            ]
        ].to_string(
            index=False
        )
    )

else:

    print(
        "No active-period events available "
        "for root-cause ranking."
    )

# ----------------------------------------------------------------------
# 17. EVENT DENSITY BY ACTIVE PERIOD
# ----------------------------------------------------------------------

print()
print("EVENT DENSITY BY ACTIVE PERIOD")
print("-" * 70)

if not period_event_summary.empty:

    period_event_summary[
        "events_per_active_minute"
    ] = (
        period_event_summary["event_count"]
        /
        (
            period_event_summary[
                "active_duration_seconds"
            ]
            / 60
        )
    )

    period_event_summary[
        "events_per_active_minute"
    ] = (
        period_event_summary[
            "events_per_active_minute"
        ]
        .replace(
            [float("inf"), -float("inf")],
            pd.NA
        )
    )

    print(
        period_event_summary[
            [
                "active_start",
                "program",
                "mode",
                "active_duration_seconds",
                "event_count",
                "fault_count",
                "warning_count",
                "events_per_active_minute"
            ]
        ]
        .sort_values(
            "events_per_active_minute",
            ascending=False
        )
        .to_string(
            index=False
        )
    )

# ----------------------------------------------------------------------
# 18. PROGRAM EVENT RISK PROFILE
# ----------------------------------------------------------------------

print()
print("PROGRAM EVENT RISK PROFILE")
print("-" * 70)

if not associated.empty:

    program_risk = (
        associated
        .groupby("program")
        .agg(
            events=("message", "count"),
            faults=(
                "severity",
                lambda x:
                    (x == "FAULT").sum()
            ),
            warnings=(
                "severity",
                lambda x:
                    (x == "WARNING").sum()
            ),
            affected_periods=(
                "active_start",
                "nunique"
            ),
            affected_active_seconds=(
                "active_duration_seconds",
                "sum"
            )
        )
        .reset_index()
    )

    program_risk[
        "events_per_affected_period"
    ] = (
        program_risk["events"]
        /
        program_risk["affected_periods"]
    )

    print(
        program_risk
        .sort_values(
            "events",
            ascending=False
        )
        .to_string(
            index=False
        )
    )

else:

    program_risk = pd.DataFrame()

    print(
        "No active-period events available."
    )

# ----------------------------------------------------------------------
# 19. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

event_context_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_root_cause_analysis.csv"
)

event_context.to_csv(
    event_context_output,
    index=False
)

event_summary_output = (
    ANALYSIS_DIR
    / "GFAgie01_event_summary.csv"
)

root_cause_summary.to_csv(
    event_summary_output,
    index=False
)

program_summary_output = (
    ANALYSIS_DIR
    / "GFAgie01_program_event_summary.csv"
)

program_event_summary.reset_index().to_csv(
    program_summary_output,
    index=False
)

period_summary_output = (
    ANALYSIS_DIR
    / "GFAgie01_active_period_event_summary.csv"
)

period_event_summary.to_csv(
    period_summary_output,
    index=False
)

# ----------------------------------------------------------------------
# 20. FINAL MANAGEMENT SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("EVENT ROOT CAUSE ANALYSIS COMPLETE")
print("=" * 70)

print()
print("Key observations:")

print(
    f"1. Total events : "
    f"{len(events)}"
)

print(
    f"2. Events during ACTIVE periods : "
    f"{associated_count}"
)

print(
    f"3. Events outside ACTIVE periods : "
    f"{unassociated_count}"
)

print(
    f"4. Event-associated active time : "
    f"{affected_active_seconds / 60:.2f} minutes"
)

print(
    f"5. Share of active time in "
    f"event-associated periods : "
    f"{affected_pct:.2f} %"
)

print(
    f"6. Interrupted active periods "
    f"with events : "
    f"{interrupted_events['active_start'].nunique()}"
)

if not root_cause_summary.empty:

    top_event = root_cause_summary.iloc[0]

    print(
        f"7. Highest-frequency event : "
        f"{top_event['message']}"
    )

    print(
        f"8. Highest-frequency event count : "
        f"{int(top_event['event_count'])}"
    )

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Event context : "
    f"{event_context_output}"
)

print(
    f"Event summary : "
    f"{event_summary_output}"
)

print(
    f"Program summary : "
    f"{program_summary_output}"
)

print(
    f"Period summary : "
    f"{period_summary_output}"
)

print()
print("=" * 70)
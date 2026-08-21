import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRODUCTION LOSS ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = BASE_DIR / "raw" / "GFAgie01"
ANALYSIS_DIR = BASE_DIR / "03_Analysis_Data"

input_file = (
    RAW_DIR
    / "GFAgie01-20160502-20160503.txt"
)

active_file = (
    ANALYSIS_DIR
    / "GFAgie01_active_periods.csv"
)

# ----------------------------------------------------------------------
# 2. READ NIST RAW DATA
# ----------------------------------------------------------------------
# The NIST source contains:
#
# Normal records:
# timestamp | data_item | value
#
# Event records:
# timestamp | data_item | severity | code | ... | message
#
# We use the same parser established in script 05 so that the
# production-loss analysis is based on exactly the same raw source.

records = []

with open(
    input_file,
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

# ----------------------------------------------------------------------
# 3. DATAFRAME
# ----------------------------------------------------------------------

raw = pd.DataFrame(records)

raw["timestamp"] = pd.to_datetime(
    raw["timestamp"],
    errors="coerce",
    utc=True
)

raw = raw.dropna(
    subset=["timestamp"]
)

raw = raw.sort_values(
    "timestamp"
).reset_index(drop=True)

print()
print("RAW DATA")
print("-" * 70)

print(
    f"Rows : {len(raw):,}"
)

# ----------------------------------------------------------------------
# 4. MACHINE TIME RANGE
# ----------------------------------------------------------------------

machine_start = raw["timestamp"].min()

machine_end = raw["timestamp"].max()

total_seconds = (
    machine_end - machine_start
).total_seconds()

print()
print("MACHINE TIME")
print("-" * 70)

print(
    f"Start : {machine_start}"
)

print(
    f"End   : {machine_end}"
)

print(
    f"Total machine observation time : "
    f"{total_seconds / 60:.2f} minutes"
)

print(
    f"Total machine observation time : "
    f"{total_seconds / 3600:.2f} hours"
)

# ----------------------------------------------------------------------
# 5. EXECUTION STATE DURATIONS
# ----------------------------------------------------------------------

execution = raw[
    raw["data_item"].eq("execution")
].copy()

execution = execution[
    execution["value"].notna()
].copy()

execution = execution[
    execution["value"].ne("UNAVAILABLE")
].copy()

execution = execution.sort_values(
    "timestamp"
).reset_index(drop=True)

execution["next_timestamp"] = (
    execution["timestamp"].shift(-1)
)

execution["duration_seconds"] = (
    execution["next_timestamp"]
    - execution["timestamp"]
).dt.total_seconds()

execution = execution.dropna(
    subset=["duration_seconds"]
)

state_duration = (
    execution
    .groupby("value")["duration_seconds"]
    .sum()
    .sort_values(
        ascending=False
    )
)

print()
print("EXECUTION STATE TIME")
print("-" * 70)

for state, seconds in state_duration.items():

    print(
        f"{str(state):15s} : "
        f"{seconds:10.2f} sec | "
        f"{seconds / 60:8.2f} min | "
        f"{seconds / 3600:6.2f} hr"
    )

# ----------------------------------------------------------------------
# 6. EXECUTION STATE PROPORTIONS
# ----------------------------------------------------------------------

print()
print("EXECUTION STATE PROPORTIONS")
print("-" * 70)

state_total_seconds = (
    state_duration.sum()
)

for state, seconds in state_duration.items():

    percentage = (
        seconds
        / state_total_seconds
        * 100
        if state_total_seconds > 0
        else 0
    )

    print(
        f"{str(state):15s} : "
        f"{percentage:6.2f} %"
    )

# ----------------------------------------------------------------------
# 7. LOAD ACTIVE PERIODS FROM SCRIPT 05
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
print("ACTIVE PRODUCTION TIME")
print("-" * 70)

active_periods = len(active)

total_active = (
    active["duration_seconds"]
    .sum()
)

print(
    f"Active periods : "
    f"{active_periods}"
)

print(
    f"Total active time : "
    f"{total_active:.2f} seconds"
)

print(
    f"Total active time : "
    f"{total_active / 60:.2f} minutes"
)

print(
    f"Total active time : "
    f"{total_active / 3600:.2f} hours"
)

# ----------------------------------------------------------------------
# 8. ACTIVE TIME BY OPERATING MODE
# ----------------------------------------------------------------------

automatic_active = active.loc[
    active["mode"]
    .astype(str)
    .str.upper()
    .eq("AUTOMATIC"),
    "duration_seconds"
].sum()

manual_active = active.loc[
    active["mode"]
    .astype(str)
    .str.upper()
    .eq("MANUAL"),
    "duration_seconds"
].sum()

manual_input_active = active.loc[
    active["mode"]
    .astype(str)
    .str.upper()
    .eq("MANUAL_DATA_INPUT"),
    "duration_seconds"
].sum()

print()
print("ACTIVE TIME BY OPERATING MODE")
print("-" * 70)

print(
    f"AUTOMATIC          : "
    f"{automatic_active / 60:.2f} minutes"
)

print(
    f"MANUAL             : "
    f"{manual_active / 60:.2f} minutes"
)

print(
    f"MANUAL_DATA_INPUT  : "
    f"{manual_input_active / 60:.2f} minutes"
)

# ----------------------------------------------------------------------
# 9. MACHINE STATE COMPONENTS
# ----------------------------------------------------------------------

available_seconds = state_duration.get(
    "AVAILABLE",
    0
)

unavailable_seconds = state_duration.get(
    "UNAVAILABLE",
    0
)

ready_seconds = state_duration.get(
    "READY",
    0
)

interrupted_state_seconds = state_duration.get(
    "INTERRUPTED",
    0
)

# ----------------------------------------------------------------------
# 10. UTILIZATION
# ----------------------------------------------------------------------
# IMPORTANT:
#
# We only calculate utilization against AVAILABLE time if the source
# actually contains an AVAILABLE execution state.
#
# This prevents an artificial utilization percentage if AVAILABLE
# is not represented in this particular dataset.

if available_seconds > 0:

    utilization = (
        total_active
        / available_seconds
        * 100
    )

else:

    utilization = None

print()
print("MACHINE UTILIZATION")
print("-" * 70)

print(
    f"Available time : "
    f"{available_seconds / 60:.2f} minutes"
)

print(
    f"Active time : "
    f"{total_active / 60:.2f} minutes"
)

if utilization is not None:

    print(
        f"Utilization : "
        f"{utilization:.2f} %"
    )

else:

    print(
        "Utilization : "
        "NOT CALCULATED - AVAILABLE state not observed"
    )

# ----------------------------------------------------------------------
# 11. READY / WAITING TIME
# ----------------------------------------------------------------------

print()
print("READY / WAITING TIME")
print("-" * 70)

print(
    f"READY time : "
    f"{ready_seconds / 60:.2f} minutes"
)

if available_seconds > 0:

    ready_percentage = (
        ready_seconds
        / available_seconds
        * 100
    )

    print(
        f"READY proportion of available time : "
        f"{ready_percentage:.2f} %"
    )

else:

    ready_percentage = None

    print(
        "READY proportion of available time : "
        "NOT CALCULATED"
    )

print(
    "\nNOTE: READY is an observed machine state. "
    "It is not automatically classified as business downtime."
)

# ----------------------------------------------------------------------
# 12. INTERRUPTION ANALYSIS
# ----------------------------------------------------------------------

interrupted = active[
    active["end_state"]
    .astype(str)
    .str.upper()
    .eq("INTERRUPTED")
].copy()

print()
print("INTERRUPTION ANALYSIS")
print("-" * 70)

print(
    f"Interrupted active periods : "
    f"{len(interrupted)}"
)

if not interrupted.empty:

    interrupted_active_seconds = (
        interrupted["duration_seconds"]
        .sum()
    )

else:

    interrupted_active_seconds = 0

print(
    f"Interrupted active time : "
    f"{interrupted_active_seconds:.2f} seconds"
)

print(
    f"Interrupted active time : "
    f"{interrupted_active_seconds / 60:.2f} minutes"
)

# ----------------------------------------------------------------------
# 13. FAULT / WARNING EVENTS
# ----------------------------------------------------------------------
# Event records are already preserved by the raw parser.
#
# The 'value' field contains severity.
# The 'code' field contains the event code.
# The 'message' field contains the event description.

events = raw[
    raw["message"].notna()
].copy()

print()
print("FAULT / WARNING EVENTS")
print("-" * 70)

print(
    f"Total events : "
    f"{len(events)}"
)

faults = (
    events["value"]
    .astype(str)
    .str.upper()
    .eq("FAULT")
    .sum()
)

warnings = (
    events["value"]
    .astype(str)
    .str.upper()
    .eq("WARNING")
    .sum()
)

print(
    f"Faults : {faults}"
)

print(
    f"Warnings : {warnings}"
)

# ----------------------------------------------------------------------
# 14. EVENT RATE
# ----------------------------------------------------------------------

if total_active > 0:

    events_per_active_hour = (
        len(events)
        / (total_active / 3600)
    )

else:

    events_per_active_hour = 0

print()
print("EVENT RATE")
print("-" * 70)

print(
    f"Events per active hour : "
    f"{events_per_active_hour:.2f}"
)

# ----------------------------------------------------------------------
# 15. ASSOCIATE EVENTS WITH ACTIVE PERIODS
# ----------------------------------------------------------------------

associated_records = []

if not active.empty and not events.empty:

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

        for _, period in matches.iterrows():

            associated_records.append(
                {
                    "event_timestamp":
                        event["timestamp"],

                    "severity":
                        event["value"],

                    "code":
                        event["code"],

                    "message":
                        event["message"],

                    "active_start":
                        period["active_start"],

                    "active_end":
                        period["active_end"],

                    "active_duration_seconds":
                        period["duration_seconds"],

                    "mode":
                        period["mode"],

                    "program":
                        period["program"]
                }
            )

associated_events = pd.DataFrame(
    associated_records
)

# ----------------------------------------------------------------------
# 16. EVENT-ASSOCIATED ACTIVE TIME
# ----------------------------------------------------------------------

print()
print("EVENT-ASSOCIATED ACTIVE TIME")
print("-" * 70)

if not associated_events.empty:

    affected_periods = (
        associated_events[
            [
                "active_start",
                "active_end"
            ]
        ]
        .drop_duplicates()
    )

    affected_active_seconds = (
        affected_periods
        .merge(
            active[
                [
                    "active_start",
                    "active_end",
                    "duration_seconds"
                ]
            ],
            on=[
                "active_start",
                "active_end"
            ],
            how="left"
        )["duration_seconds"]
        .sum()
    )

    print(
        f"Active periods associated with events : "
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

    if total_active > 0:

        affected_percentage = (
            affected_active_seconds
            / total_active
            * 100
        )

        print(
            f"Share of active time in event-associated "
            f"periods : {affected_percentage:.2f} %"
        )

    else:

        affected_percentage = 0

else:

    affected_active_seconds = 0
    affected_percentage = 0

    print(
        "No events were associated with active periods."
    )

# ----------------------------------------------------------------------
# 17. PROGRAM ANALYSIS
# ----------------------------------------------------------------------

program_analysis = (
    active
    .groupby("program")
    .agg(
        active_periods=(
            "duration_seconds",
            "count"
        ),

        active_seconds=(
            "duration_seconds",
            "sum"
        ),

        average_seconds=(
            "duration_seconds",
            "mean"
        )
    )
    .sort_values(
        "active_seconds",
        ascending=False
    )
)

print()
print("ACTIVE TIME BY PROGRAM")
print("-" * 70)

print(
    program_analysis
)

# ----------------------------------------------------------------------
# 18. SHORT ACTIVE PERIOD ANALYSIS
# ----------------------------------------------------------------------

short_periods = active[
    active["duration_seconds"] < 10
].copy()

print()
print("SHORT ACTIVE PERIODS")
print("-" * 70)

print(
    f"Periods shorter than 10 seconds : "
    f"{len(short_periods)}"
)

if not short_periods.empty:

    short_seconds = (
        short_periods["duration_seconds"]
        .sum()
    )

    print(
        f"Total short-period active time : "
        f"{short_seconds:.2f} seconds"
    )

    print(
        f"Average short-period duration : "
        f"{short_periods['duration_seconds'].mean():.2f} seconds"
    )

# ----------------------------------------------------------------------
# 19. LONG ACTIVE PERIOD ANALYSIS
# ----------------------------------------------------------------------

long_periods = active[
    active["duration_seconds"] >= 60
].copy()

print()
print("LONG ACTIVE PERIODS")
print("-" * 70)

print(
    f"Periods >= 60 seconds : "
    f"{len(long_periods)}"
)

if not long_periods.empty:

    long_seconds = (
        long_periods["duration_seconds"]
        .sum()
    )

    print(
        f"Total long-period active time : "
        f"{long_seconds / 60:.2f} minutes"
    )

# ----------------------------------------------------------------------
# 20. PRODUCTION LOSS PROFILE
# ----------------------------------------------------------------------

print()
print("PRODUCTION LOSS PROFILE")
print("-" * 70)

if available_seconds > 0:

    active_pct = (
        total_active
        / available_seconds
        * 100
    )

    ready_pct = (
        ready_seconds
        / available_seconds
        * 100
    )

    interrupted_pct = (
        interrupted_active_seconds
        / available_seconds
        * 100
    )

    print(
        f"Active / available       : "
        f"{active_pct:.2f} %"
    )

    print(
        f"READY / available        : "
        f"{ready_pct:.2f} %"
    )

    print(
        f"Interrupted / available  : "
        f"{interrupted_pct:.2f} %"
    )

else:

    print(
        "Available-time loss profile cannot be "
        "calculated because AVAILABLE was not observed."
    )

# ----------------------------------------------------------------------
# 21. SAVE EVENT ASSOCIATION DATA
# ----------------------------------------------------------------------

event_context_output = (
    ANALYSIS_DIR
    / "GFAgie01_loss_event_context.csv"
)

associated_events.to_csv(
    event_context_output,
    index=False
)

# ----------------------------------------------------------------------
# 22. SAVE PROGRAM ANALYSIS
# ----------------------------------------------------------------------

program_output = (
    ANALYSIS_DIR
    / "GFAgie01_program_loss_analysis.csv"
)

program_analysis.to_csv(
    program_output
)

# ----------------------------------------------------------------------
# 23. SAVE SUMMARY DATASET
# ----------------------------------------------------------------------

summary = pd.DataFrame(
    [
        {
            "machine":
                "GFAgie01",

            "observation_seconds":
                total_seconds,

            "available_seconds":
                available_seconds,

            "unavailable_seconds":
                unavailable_seconds,

            "ready_seconds":
                ready_seconds,

            "active_seconds":
                total_active,

            "interrupted_state_seconds":
                interrupted_state_seconds,

            "interrupted_active_seconds":
                interrupted_active_seconds,

            "active_periods":
                active_periods,

            "automatic_active_seconds":
                automatic_active,

            "manual_active_seconds":
                manual_active,

            "manual_data_input_seconds":
                manual_input_active,

            "faults":
                faults,

            "warnings":
                warnings,

            "events_total":
                len(events),

            "events_per_active_hour":
                events_per_active_hour,

            "utilization_percent":
                utilization,

            "ready_percent_of_available":
                ready_percentage,

            "event_associated_active_seconds":
                affected_active_seconds,

            "event_associated_active_percent":
                affected_percentage
        }
    ]
)

output_file = (
    ANALYSIS_DIR
    / "GFAgie01_production_loss_summary.csv"
)

summary.to_csv(
    output_file,
    index=False
)

# ----------------------------------------------------------------------
# 24. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("PRODUCTION LOSS ANALYSIS COMPLETE")
print("=" * 70)

print()
print("Key observations:")

print(
    f"1. Active periods : "
    f"{active_periods}"
)

print(
    f"2. Active time : "
    f"{total_active / 60:.2f} minutes"
)

print(
    f"3. READY time : "
    f"{ready_seconds / 60:.2f} minutes"
)

print(
    f"4. Interrupted active time : "
    f"{interrupted_active_seconds / 60:.2f} minutes"
)

print(
    f"5. Faults : "
    f"{faults}"
)

print(
    f"6. Warnings : "
    f"{warnings}"
)

print(
    f"7. Event-associated active time : "
    f"{affected_active_seconds / 60:.2f} minutes"
)

if utilization is not None:

    print(
        f"8. Machine utilization : "
        f"{utilization:.2f} %"
    )

else:

    print(
        "8. Machine utilization : "
        "Not calculated - AVAILABLE state not observed"
    )

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Summary : "
    f"{output_file}"
)

print(
    f"Event context : "
    f"{event_context_output}"
)

print(
    f"Program analysis : "
    f"{program_output}"
)

print()
print("=" * 70)
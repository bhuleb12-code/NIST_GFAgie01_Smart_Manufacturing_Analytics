import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRODUCTION CYCLE ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE PATH
# ----------------------------------------------------------------------

base_folder = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

input_file = (
    base_folder
    / "raw"
    / "GFAgie01"
    / "GFAgie01-20160502-20160503.txt"
)

# ----------------------------------------------------------------------
# 2. READ RAW DATA
# ----------------------------------------------------------------------
# The raw NIST file contains:
#
# Normal records:
# timestamp | data_item | value
#
# Event records:
# timestamp | data_item | severity | code | ... | message
#
# We parse these manually so that event records are preserved.

records = []

with open(
    input_file,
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

# ----------------------------------------------------------------------
# 3. DATAFRAME
# ----------------------------------------------------------------------

df = pd.DataFrame(records)

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True
)

df = df.sort_values("timestamp").reset_index(drop=True)

print()
print("RAW DATA")
print("-" * 70)
print(f"Rows : {len(df):,}")

# ----------------------------------------------------------------------
# 4. EXTRACT IMPORTANT MACHINE SIGNALS
# ----------------------------------------------------------------------

execution = df[
    df["data_item"].eq("execution")
].copy()

program = df[
    df["data_item"].eq("program")
].copy()

mode = df[
    df["data_item"].eq("mode")
].copy()

move = df[
    df["data_item"].eq("move")
].copy()

line = df[
    df["data_item"].eq("line")
].copy()

fovr = df[
    df["data_item"].eq("Fovr")
].copy()

sovr = df[
    df["data_item"].eq("Sovr")
].copy()

# ----------------------------------------------------------------------
# 5. EXECUTION EVENTS
# ----------------------------------------------------------------------

execution = execution[
    execution["value"].notna()
].copy()

execution = execution[
    execution["value"].ne("UNAVAILABLE")
].copy()

print()
print("EXECUTION EVENTS")
print("-" * 70)

print(
    execution[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 6. IDENTIFY ACTIVE PERIODS
# ----------------------------------------------------------------------
# An ACTIVE period starts when execution becomes ACTIVE.
#
# It ends when the next execution state occurs.
#
# We deliberately do not call these "completed production cycles"
# yet. They are machine ACTIVE periods.
# ----------------------------------------------------------------------

active_periods = []

for i in range(len(execution)):

    current = execution.iloc[i]

    if current["value"] != "ACTIVE":
        continue

    start_time = current["timestamp"]

    if i + 1 < len(execution):

        next_event = execution.iloc[i + 1]

        end_time = next_event["timestamp"]
        end_state = next_event["value"]

        duration = (
            end_time - start_time
        ).total_seconds()

    else:

        end_time = pd.NaT
        end_state = None
        duration = None

    active_periods.append(
        {
            "active_start": start_time,
            "active_end": end_time,
            "duration_seconds": duration,
            "end_state": end_state
        }
    )

active = pd.DataFrame(active_periods)

# ----------------------------------------------------------------------
# 7. ADD PROGRAM CONTEXT
# ----------------------------------------------------------------------

def state_at_time(events, timestamp):

    events = events[
        events["timestamp"] <= timestamp
    ]

    if events.empty:
        return "UNKNOWN"

    return events.iloc[-1]["value"]


if not active.empty:

    active["program"] = active["active_start"].apply(
        lambda x: state_at_time(program, x)
    )

    active["mode"] = active["active_start"].apply(
        lambda x: state_at_time(mode, x)
    )

# ----------------------------------------------------------------------
# 8. ACTIVE PERIOD SUMMARY
# ----------------------------------------------------------------------

print()
print("ACTIVE MACHINE PERIODS")
print("-" * 70)

print(
    active[
        [
            "active_start",
            "active_end",
            "duration_seconds",
            "end_state",
            "mode",
            "program"
        ]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 9. ACTIVE PERIOD STATISTICS
# ----------------------------------------------------------------------

print()
print("ACTIVE PERIOD STATISTICS")
print("-" * 70)

if not active.empty:

    completed_active = active[
        active["duration_seconds"].notna()
    ].copy()

    print(
        f"Active periods : {len(completed_active)}"
    )

    print(
        f"Total active time : "
        f"{completed_active['duration_seconds'].sum():,.2f} seconds"
    )

    print(
        f"Total active time : "
        f"{completed_active['duration_seconds'].sum() / 60:,.2f} minutes"
    )

    print(
        f"Average active period : "
        f"{completed_active['duration_seconds'].mean():,.2f} seconds"
    )

    print(
        f"Minimum active period : "
        f"{completed_active['duration_seconds'].min():,.2f} seconds"
    )

    print(
        f"Maximum active period : "
        f"{completed_active['duration_seconds'].max():,.2f} seconds"
    )

# ----------------------------------------------------------------------
# 10. ACTIVE PERIODS BY PROGRAM
# ----------------------------------------------------------------------

print()
print("ACTIVE TIME BY PROGRAM")
print("-" * 70)

if not active.empty:

    program_summary = (
        active[
            active["duration_seconds"].notna()
        ]
        .groupby("program")["duration_seconds"]
        .agg(
            periods="count",
            total_seconds="sum",
            average_seconds="mean",
            minimum_seconds="min",
            maximum_seconds="max"
        )
        .sort_values(
            "total_seconds",
            ascending=False
        )
    )

    print(program_summary)

# ----------------------------------------------------------------------
# 11. ACTIVE PERIODS BY OPERATING MODE
# ----------------------------------------------------------------------

print()
print("ACTIVE TIME BY OPERATING MODE")
print("-" * 70)

if not active.empty:

    mode_summary = (
        active[
            active["duration_seconds"].notna()
        ]
        .groupby("mode")["duration_seconds"]
        .agg(
            periods="count",
            total_seconds="sum",
            average_seconds="mean"
        )
        .sort_values(
            "total_seconds",
            ascending=False
        )
    )

    print(mode_summary)

# ----------------------------------------------------------------------
# 12. ACTIVE PERIODS ENDING IN INTERRUPTED
# ----------------------------------------------------------------------

print()
print("INTERRUPTED ACTIVE PERIODS")
print("-" * 70)

interrupted = active[
    active["end_state"].eq("INTERRUPTED")
].copy()

if interrupted.empty:

    print("No active periods ended in INTERRUPTED.")

else:

    print(
        interrupted[
            [
                "active_start",
                "active_end",
                "duration_seconds",
                "mode",
                "program"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 13. ACTIVE PERIODS ENDING IN READY
# ----------------------------------------------------------------------

print()
print("ACTIVE PERIODS RETURNING TO READY")
print("-" * 70)

returned_ready = active[
    active["end_state"].eq("READY")
].copy()

if returned_ready.empty:

    print("No ACTIVE → READY periods found.")

else:

    print(
        returned_ready[
            [
                "active_start",
                "active_end",
                "duration_seconds",
                "mode",
                "program"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 14. FEED OVERRIDE CONTEXT
# ----------------------------------------------------------------------
# We identify the minimum and maximum observed feed override during
# each ACTIVE period.
#
# This is not yet a causal analysis. It simply establishes the
# operating conditions associated with each active period.

print()
print("FEED OVERRIDE BY ACTIVE PERIOD")
print("-" * 70)

fovr["numeric_value"] = pd.to_numeric(
    fovr["value"],
    errors="coerce"
)

fovr = fovr[
    fovr["numeric_value"].notna()
].copy()

active["feed_min"] = None
active["feed_max"] = None
active["feed_mean"] = None
active["feed_observations"] = 0

for idx, period in active.iterrows():

    if pd.isna(period["active_end"]):
        continue

    readings = fovr[
        (fovr["timestamp"] >= period["active_start"])
        &
        (fovr["timestamp"] <= period["active_end"])
    ]["numeric_value"]

    if not readings.empty:

        active.loc[idx, "feed_min"] = readings.min()
        active.loc[idx, "feed_max"] = readings.max()
        active.loc[idx, "feed_mean"] = readings.mean()
        active.loc[idx, "feed_observations"] = len(readings)

print(
    active[
        [
            "active_start",
            "duration_seconds",
            "feed_min",
            "feed_max",
            "feed_mean",
            "feed_observations",
            "program"
        ]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 15. EVENT ASSOCIATION
# ----------------------------------------------------------------------
# Associate faults/warnings with ACTIVE periods.
#
# An event belongs to an ACTIVE period if its timestamp falls between
# the ACTIVE start and ACTIVE end.

events = df[
    df["message"].notna()
].copy()

event_context = []

for _, event in events.iterrows():

    matching = active[
        (active["active_start"] <= event["timestamp"])
        &
        (
            active["active_end"].isna()
            |
            (active["active_end"] >= event["timestamp"])
        )
    ]

    if not matching.empty:

        period = matching.iloc[0]

        event_context.append(
            {
                "event_timestamp": event["timestamp"],
                "severity": event["value"],
                "code": event["code"],
                "message": event["message"],
                "active_start": period["active_start"],
                "active_duration_seconds": period[
                    "duration_seconds"
                ],
                "program": period["program"],
                "mode": period["mode"]
            }
        )

event_context = pd.DataFrame(event_context)

# ----------------------------------------------------------------------
# 16. EVENTS ASSOCIATED WITH ACTIVE PERIODS
# ----------------------------------------------------------------------

print()
print("EVENTS ASSOCIATED WITH ACTIVE PERIODS")
print("-" * 70)

if event_context.empty:

    print("No events associated with active periods.")

else:

    print(
        event_context.to_string(index=False)
    )

# ----------------------------------------------------------------------
# 17. OUTPUT
# ----------------------------------------------------------------------

output_folder = (
    base_folder
    / "03_Analysis_Data"
)

output_folder.mkdir(
    parents=True,
    exist_ok=True
)

active_output = (
    output_folder
    / "GFAgie01_active_periods.csv"
)

active.to_csv(
    active_output,
    index=False
)

event_output = (
    output_folder
    / "GFAgie01_active_event_context.csv"
)

event_context.to_csv(
    event_output,
    index=False
)

# ----------------------------------------------------------------------
# 18. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("PRODUCTION ACTIVITY ANALYSIS COMPLETE")
print("=" * 70)

if not active.empty:

    completed = active[
        active["duration_seconds"].notna()
    ]

    print()
    print("Key observations:")

    print(
        f"1. Active machine periods : "
        f"{len(completed)}"
    )

    print(
        f"2. Total active time : "
        f"{completed['duration_seconds'].sum() / 60:.2f} minutes"
    )

    print(
        f"3. Average active period : "
        f"{completed['duration_seconds'].mean():.2f} seconds"
    )

    print(
        f"4. Longest active period : "
        f"{completed['duration_seconds'].max():.2f} seconds"
    )

    print(
        f"5. Interrupted periods : "
        f"{len(interrupted)}"
    )

    print(
        f"6. Active periods returning to READY : "
        f"{len(returned_ready)}"
    )

print()
print(f"Saved : {active_output}")
print(f"Saved : {event_output}")

print()
print("=" * 70)
import pandas as pd
import numpy as np


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 MACHINE EVENT ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. FILE PATH
# ----------------------------------------------------------------------

input_file = (
    r"raw\GFAgie01\GFAgie01-20160502-20160503.txt"
)


# ----------------------------------------------------------------------
# 2. LOAD RAW DATA
# ----------------------------------------------------------------------

records = []

with open(input_file, "r", encoding="utf-8") as file:

    for line in file:

        line = line.rstrip("\n\r")

        if not line:
            continue

        parts = line.split("|")

        timestamp = parts[0]
        data_item = parts[1]
        value = parts[2]

        code = ""
        message = ""

        if len(parts) >= 4:
            code = parts[3]

        if len(parts) >= 7:
            message = parts[6]

        records.append(
            [
                timestamp,
                data_item,
                value,
                code,
                message
            ]
        )


df = pd.DataFrame(
    records,
    columns=[
        "timestamp",
        "data_item",
        "value",
        "code",
        "message"
    ]
)


# ----------------------------------------------------------------------
# 3. DATA TYPES
# ----------------------------------------------------------------------

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    utc=True
)

df["value"] = df["value"].astype(str)


df = df.sort_values("timestamp").reset_index(drop=True)


# ----------------------------------------------------------------------
# 4. MACHINE TIME RANGE
# ----------------------------------------------------------------------

print()
print("MACHINE TIME RANGE")
print("-" * 70)

print("Start :", df["timestamp"].min())
print("End   :", df["timestamp"].max())

machine_span = (
    df["timestamp"].max()
    - df["timestamp"].min()
)

print("Span  :", machine_span)


# ----------------------------------------------------------------------
# 5. FUNCTION TO BUILD STATE INTERVALS
# ----------------------------------------------------------------------

def build_intervals(data, item):

    events = (
        data[data["data_item"] == item]
        [["timestamp", "value"]]
        .copy()
    )

    events = events.sort_values("timestamp")

    events["next_timestamp"] = (
        events["timestamp"].shift(-1)
    )

    events["duration_seconds"] = (
        events["next_timestamp"]
        - events["timestamp"]
    ).dt.total_seconds()

    return events


# ----------------------------------------------------------------------
# 6. EXECUTION STATE INTERVALS
# ----------------------------------------------------------------------

execution = build_intervals(
    df,
    "execution"
)


print()
print("EXECUTION STATE DURATIONS")
print("-" * 70)

execution_summary = (
    execution
    .groupby("value")["duration_seconds"]
    .agg(
        ["count", "sum", "mean", "min", "max"]
    )
    .sort_values("sum", ascending=False)
)

print(execution_summary)


# ----------------------------------------------------------------------
# 7. EXECUTION EVENT DETAILS
# ----------------------------------------------------------------------

print()
print("EXECUTION EVENT DETAILS")
print("-" * 70)

execution_display = execution[
    [
        "timestamp",
        "value",
        "duration_seconds"
    ]
].copy()

print(execution_display.to_string(index=False))


# ----------------------------------------------------------------------
# 8. OPERATING MODE DURATIONS
# ----------------------------------------------------------------------

mode = build_intervals(
    df,
    "mode"
)


print()
print("OPERATING MODE DURATIONS")
print("-" * 70)

mode_summary = (
    mode
    .groupby("value")["duration_seconds"]
    .agg(
        ["count", "sum", "mean", "min", "max"]
    )
    .sort_values("sum", ascending=False)
)

print(mode_summary)


# ----------------------------------------------------------------------
# 9. AVAILABILITY DURATIONS
# ----------------------------------------------------------------------

availability = build_intervals(
    df,
    "avail"
)


print()
print("AVAILABILITY DURATIONS")
print("-" * 70)

availability_summary = (
    availability
    .groupby("value")["duration_seconds"]
    .agg(
        ["count", "sum", "mean", "min", "max"]
    )
    .sort_values("sum", ascending=False)
)

print(availability_summary)


# ----------------------------------------------------------------------
# 10. PROGRAM INTERVALS
# ----------------------------------------------------------------------

program = build_intervals(
    df,
    "program"
)


print()
print("PROGRAM INTERVALS")
print("-" * 70)

program_display = program[
    [
        "timestamp",
        "value",
        "duration_seconds"
    ]
].copy()

print(program_display.to_string(index=False))


# ----------------------------------------------------------------------
# 11. FAULT / WARNING EVENTS
# ----------------------------------------------------------------------

events = df[
    df["value"].isin(
        ["Fault", "Warning"]
    )
].copy()


print()
print("FAULT / WARNING EVENTS")
print("-" * 70)

if len(events) > 0:

    events_display = events[
        [
            "timestamp",
            "data_item",
            "value",
            "code",
            "message"
        ]
    ]

    print(
        events_display.to_string(
            index=False
        )
    )

else:

    print("No fault or warning events found.")


# ----------------------------------------------------------------------
# 12. FAULT / WARNING COUNT
# ----------------------------------------------------------------------

print()
print("FAULT / WARNING SUMMARY")
print("-" * 70)

if len(events) > 0:

    print(
        events["value"]
        .value_counts()
    )

    print()
    print("By data item:")

    print(
        events["data_item"]
        .value_counts()
    )

    print()
    print("By code:")

    print(
        events["code"]
        .value_counts()
    )


# ----------------------------------------------------------------------
# 13. INTERRUPTION ANALYSIS
# ----------------------------------------------------------------------

interruptions = execution[
    execution["value"] == "INTERRUPTED"
].copy()


print()
print("INTERRUPTION ANALYSIS")
print("-" * 70)

print(
    "Interrupted periods :",
    len(interruptions)
)

if len(interruptions) > 0:

    print(
        interruptions[
            [
                "timestamp",
                "duration_seconds"
            ]
        ].to_string(index=False)
    )


# ----------------------------------------------------------------------
# 14. ACTIVE MACHINING TIME
# ----------------------------------------------------------------------

active = execution[
    execution["value"] == "ACTIVE"
].copy()


active_seconds = (
    active["duration_seconds"]
    .sum()
)


print()
print("ACTIVE MACHINE TIME")
print("-" * 70)

print(
    "Active time (seconds) :",
    round(active_seconds, 2)
)

print(
    "Active time (minutes) :",
    round(active_seconds / 60, 2)
)

print(
    "Active time (hours)   :",
    round(active_seconds / 3600, 2)
)


# ----------------------------------------------------------------------
# 15. READY TIME
# ----------------------------------------------------------------------

ready = execution[
    execution["value"] == "READY"
].copy()


ready_seconds = (
    ready["duration_seconds"]
    .sum()
)


print()
print("READY MACHINE TIME")
print("-" * 70)

print(
    "Ready time (seconds) :",
    round(ready_seconds, 2)
)

print(
    "Ready time (minutes) :",
    round(ready_seconds / 60, 2)
)

print(
    "Ready time (hours)   :",
    round(ready_seconds / 3600, 2)
)


# ----------------------------------------------------------------------
# 16. ACTIVE VS READY
# ----------------------------------------------------------------------

total_known_operating_time = (
    active_seconds
    + ready_seconds
)


if total_known_operating_time > 0:

    active_ratio = (
        active_seconds
        / total_known_operating_time
        * 100
    )

else:

    active_ratio = np.nan


print()
print("ACTIVE VS READY")
print("-" * 70)

print(
    "Active proportion :",
    round(active_ratio, 2),
    "%"
)


# ----------------------------------------------------------------------
# 17. FAULTS DURING ACTIVE PERIODS
# ----------------------------------------------------------------------

print()
print("FAULT CONTEXT")
print("-" * 70)


for _, fault in events.iterrows():

    prior_execution = execution[
        execution["timestamp"]
        <= fault["timestamp"]
    ]

    if len(prior_execution) == 0:
        machine_state = "UNKNOWN"
    else:
        machine_state = (
            prior_execution.iloc[-1]["value"]
        )

    print()
    print("Timestamp :", fault["timestamp"])
    print("Event     :", fault["value"])
    print("Data item :", fault["data_item"])
    print("Code      :", fault["code"])
    print("Message   :", fault["message"])
    print("Machine state at event :", machine_state)


# ----------------------------------------------------------------------
# 18. POSITION DATA VOLUME
# ----------------------------------------------------------------------

position_items = [
    "Xposition",
    "Yposition",
    "Zposition",
    "Aposition",
    "Cposition",
    "path_pos"
]


position_data = df[
    df["data_item"].isin(position_items)
]


print()
print("POSITION DATA")
print("-" * 70)

print(
    position_data["data_item"]
    .value_counts()
)


# ----------------------------------------------------------------------
# 19. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("MACHINE EVENT ANALYSIS COMPLETE")
print("=" * 70)

print()
print("Key observations:")

print(
    "1. Active machine time:",
    round(active_seconds / 60, 2),
    "minutes"
)

print(
    "2. Ready machine time:",
    round(ready_seconds / 60, 2),
    "minutes"
)

print(
    "3. Active proportion:",
    round(active_ratio, 2),
    "%"
)

print(
    "4. Fault/warning events:",
    len(events)
)

print(
    "5. Interruptions:",
    len(interruptions)
)

print(
    "6. Position observations:",
    len(position_data)
)

print()
print("=" * 70)
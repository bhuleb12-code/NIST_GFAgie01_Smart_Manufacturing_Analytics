import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT CONTEXT ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE PATH
# ----------------------------------------------------------------------

input_file = (
    Path(r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed")
    / "raw"
    / "GFAgie01"
    / "GFAgie01-20160502-20160503.txt"
)

# ----------------------------------------------------------------------
# 2. READ RAW FILE SAFELY
# ----------------------------------------------------------------------
# The NIST file contains two structures:
#
# Normal record:
# timestamp | data_item | value
#
# Event/fault record:
# timestamp | data_item | severity | code | blank | blank | message
#
# We therefore parse each line manually.

records = []

with open(input_file, "r", encoding="utf-8", errors="replace") as f:

    for line_number, line in enumerate(f, start=1):

        line = line.rstrip("\n\r")

        if not line:
            continue

        parts = line.split("|")

        # --------------------------------------------------------------
        # Normal 3-field record
        # --------------------------------------------------------------

        if len(parts) == 3:

            timestamp = parts[0]
            data_item = parts[1]
            value = parts[2]

            records.append(
                {
                    "timestamp": timestamp,
                    "data_item": data_item,
                    "value": value,
                    "code": None,
                    "message": None
                }
            )

        # --------------------------------------------------------------
        # Event record
        # --------------------------------------------------------------

        elif len(parts) >= 4:

            timestamp = parts[0]
            data_item = parts[1]
            value = parts[2]

            code = parts[3] if len(parts) > 3 else None

            # The message is the final non-empty field.
            message = None

            for item in reversed(parts[4:]):
                if item.strip():
                    message = item.strip()
                    break

            records.append(
                {
                    "timestamp": timestamp,
                    "data_item": data_item,
                    "value": value,
                    "code": code,
                    "message": message
                }
            )

        else:

            print(
                f"WARNING: Unrecognised record on line {line_number}"
            )


# ----------------------------------------------------------------------
# 3. CREATE DATAFRAME
# ----------------------------------------------------------------------

df = pd.DataFrame(records)

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True
)

print()
print("DATASET")
print("-" * 70)
print(f"Rows : {len(df):,}")
print(f"Columns : {len(df.columns)}")

# ----------------------------------------------------------------------
# 4. MACHINE TIME RANGE
# ----------------------------------------------------------------------

print()
print("MACHINE TIME RANGE")
print("-" * 70)

print(f"Start : {df['timestamp'].min()}")
print(f"End   : {df['timestamp'].max()}")
print(
    f"Span  : "
    f"{df['timestamp'].max() - df['timestamp'].min()}"
)

# ----------------------------------------------------------------------
# 5. IDENTIFY MACHINE STATE EVENTS
# ----------------------------------------------------------------------

execution = df[
    df["data_item"].eq("execution")
].copy()

mode = df[
    df["data_item"].eq("mode")
].copy()

availability = df[
    df["data_item"].eq("avail")
].copy()

program = df[
    df["data_item"].eq("program")
].copy()

# ----------------------------------------------------------------------
# 6. CREATE STATE LOOKUP FUNCTION
# ----------------------------------------------------------------------

def state_at_time(events, timestamp):

    events = events[
        events["timestamp"] <= timestamp
    ]

    if events.empty:
        return "UNKNOWN"

    return events.iloc[-1]["value"]


# ----------------------------------------------------------------------
# 7. FAULT / WARNING EVENTS
# ----------------------------------------------------------------------

events = df[
    df["message"].notna()
].copy()

print()
print("FAULT / WARNING EVENTS")
print("-" * 70)

if events.empty:

    print("No fault or warning events found.")

else:

    for _, event in events.iterrows():

        machine_state = state_at_time(
            execution,
            event["timestamp"]
        )

        machine_mode = state_at_time(
            mode,
            event["timestamp"]
        )

        print()
        print(f"Timestamp : {event['timestamp']}")
        print(f"Data item : {event['data_item']}")
        print(f"Severity  : {event['value']}")
        print(f"Code      : {event['code']}")
        print(f"Message   : {event['message']}")
        print(f"Execution : {machine_state}")
        print(f"Mode      : {machine_mode}")


# ----------------------------------------------------------------------
# 8. EVENT CONTEXT TABLE
# ----------------------------------------------------------------------

context_records = []

for _, event in events.iterrows():

    machine_state = state_at_time(
        execution,
        event["timestamp"]
    )

    machine_mode = state_at_time(
        mode,
        event["timestamp"]
    )

    availability_state = state_at_time(
        availability,
        event["timestamp"]
    )

    current_program = state_at_time(
        program,
        event["timestamp"]
    )

    context_records.append(
        {
            "timestamp": event["timestamp"],
            "data_item": event["data_item"],
            "severity": event["value"],
            "code": event["code"],
            "message": event["message"],
            "execution_state": machine_state,
            "operating_mode": machine_mode,
            "availability": availability_state,
            "program": current_program
        }
    )

context = pd.DataFrame(context_records)

# ----------------------------------------------------------------------
# 9. EVENT SUMMARY
# ----------------------------------------------------------------------

print()
print("EVENT SUMMARY")
print("-" * 70)

if not context.empty:

    print()
    print("By severity:")
    print(context["severity"].value_counts())

    print()
    print("By execution state:")
    print(context["execution_state"].value_counts())

    print()
    print("By operating mode:")
    print(context["operating_mode"].value_counts())

    print()
    print("By event code:")
    print(context["code"].value_counts())

    print()
    print("By data item:")
    print(context["data_item"].value_counts())


# ----------------------------------------------------------------------
# 10. FAULT CONTEXT
# ----------------------------------------------------------------------

print()
print("FAULT CONTEXT")
print("-" * 70)

faults = context[
    context["severity"].eq("Fault")
]

if faults.empty:

    print("No faults found.")

else:

    print(
        faults[
            [
                "timestamp",
                "code",
                "message",
                "execution_state",
                "operating_mode",
                "program"
            ]
        ].to_string(index=False)
    )


# ----------------------------------------------------------------------
# 11. WARNING CONTEXT
# ----------------------------------------------------------------------

print()
print("WARNING CONTEXT")
print("-" * 70)

warnings = context[
    context["severity"].eq("Warning")
]

if warnings.empty:

    print("No warnings found.")

else:

    print(
        warnings[
            [
                "timestamp",
                "code",
                "message",
                "execution_state",
                "operating_mode",
                "program"
            ]
        ].to_string(index=False)
    )


# ----------------------------------------------------------------------
# 12. ACTIVE VS READY EVENTS
# ----------------------------------------------------------------------

print()
print("EVENTS DURING ACTIVE MACHINE OPERATION")
print("-" * 70)

active_events = context[
    context["execution_state"].eq("ACTIVE")
]

if active_events.empty:

    print("No events occurred while machine was ACTIVE.")

else:

    print(
        active_events[
            [
                "timestamp",
                "severity",
                "code",
                "message",
                "operating_mode",
                "program"
            ]
        ].to_string(index=False)
    )


print()
print("EVENTS WHILE MACHINE WAS READY")
print("-" * 70)

ready_events = context[
    context["execution_state"].eq("READY")
]

if ready_events.empty:

    print("No events occurred while machine was READY.")

else:

    print(
        ready_events[
            [
                "timestamp",
                "severity",
                "code",
                "message",
                "operating_mode",
                "program"
            ]
        ].to_string(index=False)
    )


# ----------------------------------------------------------------------
# 13. SAVE OUTPUT
# ----------------------------------------------------------------------

output_folder = (
    Path(r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed")
    / "03_Analysis_Data"
)

output_folder.mkdir(
    parents=True,
    exist_ok=True
)

output_file = (
    output_folder
    / "GFAgie01_event_context.csv"
)

context.to_csv(
    output_file,
    index=False
)

print()
print("OUTPUT")
print("-" * 70)
print(f"Saved : {output_file}")


print()
print("=" * 70)
print("EVENT CONTEXT ANALYSIS COMPLETE")
print("=" * 70)
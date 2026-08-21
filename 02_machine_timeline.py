import pandas as pd

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 MACHINE TIMELINE ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE
# ----------------------------------------------------------------------

input_file = (
    r"raw\GFAgie01\GFAgie01-20160502-20160503.txt"
)

# ----------------------------------------------------------------------
# 2. LOAD RAW DATA
# ----------------------------------------------------------------------

df = pd.read_csv(
    input_file,
    sep="|",
    header=None,
    names=[
        "timestamp",
        "data_item",
        "value",
        "code",
        "field_5",
        "field_6",
        "message"
    ]
)

# Remove unused placeholder fields
df = df.drop(columns=["field_5", "field_6"])

# Convert timestamp
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    utc=True
)

# Sort chronologically
df = df.sort_values(
    "timestamp"
).reset_index(drop=True)

# ----------------------------------------------------------------------
# 3. BASIC TIME RANGE
# ----------------------------------------------------------------------

print("\nTIME RANGE")
print("-" * 70)

print(f"Start : {df['timestamp'].min()}")
print(f"End   : {df['timestamp'].max()}")

duration = (
    df["timestamp"].max()
    - df["timestamp"].min()
)

print(f"Span  : {duration}")

# ----------------------------------------------------------------------
# 4. EXECUTION STATES
# ----------------------------------------------------------------------

execution = df[
    df["data_item"] == "execution"
].copy()

print("\nEXECUTION EVENTS")
print("-" * 70)

print(f"Records : {len(execution):,}")

print(
    execution[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 5. OPERATING MODE
# ----------------------------------------------------------------------

mode = df[
    df["data_item"] == "mode"
].copy()

print("\nOPERATING MODE EVENTS")
print("-" * 70)

print(f"Records : {len(mode):,}")

print(
    mode[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 6. AVAILABILITY
# ----------------------------------------------------------------------

availability = df[
    df["data_item"] == "avail"
].copy()

print("\nAVAILABILITY EVENTS")
print("-" * 70)

print(
    availability[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 7. ACTIVE PROGRAMS
# ----------------------------------------------------------------------

program = df[
    df["data_item"] == "program"
].copy()

print("\nPROGRAM EVENTS")
print("-" * 70)

print(
    program[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 8. FAULTS / WARNINGS
# ----------------------------------------------------------------------

events = df[
    df["message"].notna()
].copy()

print("\nFAULT / WARNING EVENTS")
print("-" * 70)

if len(events) == 0:

    print("No fault or warning events found.")

else:

    print(
        events[
            [
                "timestamp",
                "data_item",
                "value",
                "code",
                "message"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 9. MACHINE HEALTH EVENTS
# ----------------------------------------------------------------------

health_items = [
    "system",
    "logic",
    "motion",
    "servo",
    "comms",
    "pneumatic",
    "hydraulic",
    "cnc_temp"
]

health = df[
    df["data_item"].isin(health_items)
].copy()

health_events = health[
    ~health["value"].isin(
        ["Normal", "UNAVAILABLE"]
    )
]

print("\nNON-NORMAL MACHINE HEALTH EVENTS")
print("-" * 70)

if len(health_events) == 0:

    print("No non-normal health events found.")

else:

    print(
        health_events[
            [
                "timestamp",
                "data_item",
                "value",
                "code",
                "message"
            ]
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 10. FEED / SPINDLE OVERRIDE EVENTS
# ----------------------------------------------------------------------

feed = df[
    df["data_item"] == "Fovr"
].copy()

spindle = df[
    df["data_item"] == "Sovr"
].copy()

print("\nFEED OVERRIDE OBSERVATIONS")
print("-" * 70)

print(
    feed[
        ["timestamp", "value"]
    ].to_string(index=False)
)

print("\nSPINDLE OVERRIDE OBSERVATIONS")
print("-" * 70)

print(
    spindle[
        ["timestamp", "value"]
    ].to_string(index=False)
)

# ----------------------------------------------------------------------
# 11. POSITION OBSERVATIONS
# ----------------------------------------------------------------------

position_items = [
    "Xposition",
    "Yposition",
    "Zposition",
    "Aposition",
    "Cposition",
    "path_pos"
]

positions = df[
    df["data_item"].isin(position_items)
].copy()

print("\nPOSITION OBSERVATIONS")
print("-" * 70)

print(f"Records : {len(positions):,}")

print(
    positions[
        "data_item"
    ].value_counts().to_string()
)

# ----------------------------------------------------------------------
# 12. MACHINE STATE SUMMARY
# ----------------------------------------------------------------------

print("\nSTATE SUMMARY")
print("-" * 70)

print("\nExecution states:")
print(
    execution["value"]
    .value_counts()
    .to_string()
)

print("\nOperating modes:")
print(
    mode["value"]
    .value_counts()
    .to_string()
)

print("\nAvailability states:")
print(
    availability["value"]
    .value_counts()
    .to_string()
)

# ----------------------------------------------------------------------
# 13. COMPLETE
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("TIMELINE ANALYSIS COMPLETE")
print("=" * 70)
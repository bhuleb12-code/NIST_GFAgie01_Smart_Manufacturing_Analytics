from pathlib import Path
import pandas as pd


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRE-FAULT CONTEXT ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 PRE-FAULT CONTEXT ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = BASE_DIR / "raw" / "GFAgie01"
ANALYSIS_DIR = BASE_DIR / "03_Analysis_Data"

EVENT_FILE = (
    ANALYSIS_DIR /
    "GFAgie01_diagnostic_events.csv"
)

OUTPUT_FILE = (
    ANALYSIS_DIR /
    "GFAgie01_prefault_context.csv"
)

PROFILE_FILE = (
    ANALYSIS_DIR /
    "GFAgie01_prefault_profile.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD EVENTS
# ----------------------------------------------------------------------

print("\nLOADING DIAGNOSTIC EVENTS")
print("-" * 70)

events = pd.read_csv(EVENT_FILE)

print("Event columns:")
print(", ".join(events.columns))


# ----------------------------------------------------------------------
# 3. IDENTIFY TIMESTAMP COLUMN
# ----------------------------------------------------------------------

timestamp_candidates = [
    "timestamp",
    "event_timestamp",
    "datetime",
    "date_time",
    "time"
]

timestamp_column = None

for column in timestamp_candidates:
    if column in events.columns:
        timestamp_column = column
        break

if timestamp_column is None:

    raise KeyError(
        "\nCould not identify the timestamp column.\n"
        "Available columns are:\n"
        + "\n".join(events.columns)
    )

print(
    f"\nTimestamp column identified : "
    f"{timestamp_column}"
)


# ----------------------------------------------------------------------
# 4. NORMALISE TIMESTAMP
# ----------------------------------------------------------------------

events[timestamp_column] = pd.to_datetime(
    events[timestamp_column],
    errors="coerce",
    utc=True
)

events = events.dropna(
    subset=[timestamp_column]
)


# ----------------------------------------------------------------------
# 5. IDENTIFY FAULTS
# ----------------------------------------------------------------------

if "severity" not in events.columns:

    raise KeyError(
        "The diagnostic dataset does not contain "
        "a 'severity' column."
    )

faults = events[
    events["severity"]
    .astype(str)
    .str.upper()
    == "FAULT"
].copy()

faults = faults.sort_values(
    timestamp_column
).reset_index(drop=True)

print(f"Diagnostic events : {len(events):,}")
print(f"Fault events      : {len(faults):,}")


# ----------------------------------------------------------------------
# 6. MACHINE SIGNALS
# ----------------------------------------------------------------------

signals = {
    "execution": "execution_state",
    "mode": "operating_mode",
    "avail": "availability",
    "estop": "emergency_stop",
    "move": "movement_state",
    "program": "active_program",
}


# ----------------------------------------------------------------------
# 7. INITIAL MACHINE STATE
# ----------------------------------------------------------------------

state = {
    "execution_state": "UNKNOWN",
    "operating_mode": "UNKNOWN",
    "availability": "UNKNOWN",
    "emergency_stop": "UNKNOWN",
    "movement_state": "UNKNOWN",
    "active_program": "UNKNOWN",
}


context_rows = []


# ----------------------------------------------------------------------
# 8. RECONSTRUCT MACHINE CONTEXT
# ----------------------------------------------------------------------

print("\nRECONSTRUCTING MACHINE STATE")
print("-" * 70)

files = sorted(
    RAW_DIR.glob("*.txt")
)

print(
    f"Files to process : {len(files):,}"
)


for file_number, file_path in enumerate(
    files,
    start=1
):

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="replace"
        ) as f:

            for line in f:

                line = line.strip()

                if not line or "|" not in line:
                    continue

                parts = line.split("|")

                if len(parts) < 3:
                    continue

                timestamp_text = parts[0]
                signal = parts[1]

                value = "|".join(
                    parts[2:]
                ).strip()

                if signal not in signals:
                    continue

                timestamp = pd.to_datetime(
                    timestamp_text,
                    errors="coerce",
                    utc=True
                )

                if pd.isna(timestamp):
                    continue

                state[
                    signals[signal]
                ] = value

                context_rows.append(
                    {
                        "context_timestamp": timestamp,

                        "execution_state":
                            state["execution_state"],

                        "operating_mode":
                            state["operating_mode"],

                        "availability":
                            state["availability"],

                        "emergency_stop":
                            state["emergency_stop"],

                        "movement_state":
                            state["movement_state"],

                        "active_program":
                            state["active_program"],
                    }
                )

    except Exception as e:

        print(
            f"Warning: could not process "
            f"{file_path.name}: {e}"
        )

    if (
        file_number % 100 == 0
        or file_number == len(files)
    ):

        print(
            f"Processed files : "
            f"{file_number:,} / {len(files):,}"
        )


# ----------------------------------------------------------------------
# 9. BUILD CONTEXT DATASET
# ----------------------------------------------------------------------

print("\nBUILDING MACHINE CONTEXT TABLE")
print("-" * 70)

context = pd.DataFrame(
    context_rows
)

if context.empty:

    raise RuntimeError(
        "No machine context records were reconstructed."
    )

context = (
    context
    .sort_values("context_timestamp")
    .drop_duplicates(
        "context_timestamp",
        keep="last"
    )
    .reset_index(drop=True)
)

print(
    f"Context records : "
    f"{len(context):,}"
)


# ----------------------------------------------------------------------
# 10. ASSOCIATE EACH FAULT WITH LAST KNOWN STATE
# ----------------------------------------------------------------------

print(
    "\nASSOCIATING FAULTS WITH "
    "PRE-FAULT MACHINE STATE"
)
print("-" * 70)

prefault = pd.merge_asof(
    faults.sort_values(timestamp_column),
    context.sort_values("context_timestamp"),
    left_on=timestamp_column,
    right_on="context_timestamp",
    direction="backward"
)


# ----------------------------------------------------------------------
# 11. CALCULATE CONTEXT LAG
# ----------------------------------------------------------------------

prefault["context_lag_seconds"] = (
    prefault[timestamp_column]
    - prefault["context_timestamp"]
).dt.total_seconds()


# ----------------------------------------------------------------------
# 12. PRE-FAULT EXECUTION STATE
# ----------------------------------------------------------------------

print("\nPRE-FAULT EXECUTION STATE")
print("-" * 70)

execution_profile = (
    prefault
    .groupby(
        "execution_state",
        dropna=False
    )
    .size()
    .reset_index(
        name="fault_count"
    )
    .sort_values(
        "fault_count",
        ascending=False
    )
)

execution_profile[
    "fault_share_percent"
] = (
    execution_profile["fault_count"]
    / len(prefault)
    * 100
)

print(
    execution_profile.to_string(
        index=False,
        formatters={
            "fault_share_percent":
                "{:.2f}".format
        }
    )
)


# ----------------------------------------------------------------------
# 13. PRE-FAULT OPERATING MODE
# ----------------------------------------------------------------------

print("\nPRE-FAULT OPERATING MODE")
print("-" * 70)

mode_profile = (
    prefault
    .groupby(
        "operating_mode",
        dropna=False
    )
    .size()
    .reset_index(
        name="fault_count"
    )
    .sort_values(
        "fault_count",
        ascending=False
    )
)

mode_profile[
    "fault_share_percent"
] = (
    mode_profile["fault_count"]
    / len(prefault)
    * 100
)

print(
    mode_profile.to_string(
        index=False,
        formatters={
            "fault_share_percent":
                "{:.2f}".format
        }
    )
)


# ----------------------------------------------------------------------
# 14. PRE-FAULT MACHINE STATE COMBINATIONS
# ----------------------------------------------------------------------

print(
    "\nTOP PRE-FAULT STATE COMBINATIONS"
)
print("-" * 70)

combination_columns = [
    "execution_state",
    "operating_mode",
    "availability",
    "emergency_stop",
    "movement_state",
]

combination_profile = (
    prefault
    .groupby(
        combination_columns,
        dropna=False
    )
    .size()
    .reset_index(
        name="fault_count"
    )
    .sort_values(
        "fault_count",
        ascending=False
    )
)

combination_profile[
    "fault_share_percent"
] = (
    combination_profile["fault_count"]
    / len(prefault)
    * 100
)

print(
    combination_profile
    .head(20)
    .to_string(
        index=False,
        formatters={
            "fault_share_percent":
                "{:.2f}".format
        }
    )
)


# ----------------------------------------------------------------------
# 15. FAULT CODE BY PRE-FAULT EXECUTION STATE
# ----------------------------------------------------------------------

print(
    "\nTOP FAULTS BY PRE-FAULT EXECUTION STATE"
)
print("-" * 70)

fault_state_profile = (
    prefault
    .groupby(
        [
            "execution_state",
            "diagnostic_code",
            "diagnostic_message",
        ],
        dropna=False
    )
    .size()
    .reset_index(
        name="fault_count"
    )
    .sort_values(
        "fault_count",
        ascending=False
    )
)

print(
    fault_state_profile
    .head(30)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 16. ACTIVE-STATE FAULT PROFILE
# ----------------------------------------------------------------------

print(
    "\nACTIVE-STATE PRE-FAULT PROFILE"
)
print("-" * 70)

active_faults = prefault[
    prefault["execution_state"]
    .astype(str)
    .str.upper()
    == "ACTIVE"
].copy()

if not active_faults.empty:

    active_profile = (
        active_faults
        .groupby(
            [
                "diagnostic_code",
                "diagnostic_message",
                "operating_mode",
                "movement_state",
            ],
            dropna=False
        )
        .size()
        .reset_index(
            name="fault_count"
        )
        .sort_values(
            "fault_count",
            ascending=False
        )
    )

    print(
        active_profile
        .head(30)
        .to_string(index=False)
    )

else:

    print(
        "No ACTIVE-state faults found."
    )


# ----------------------------------------------------------------------
# 17. CONTEXT COVERAGE
# ----------------------------------------------------------------------

print("\nPRE-FAULT CONTEXT COVERAGE")
print("-" * 70)

for column in [
    "execution_state",
    "operating_mode",
    "availability",
    "emergency_stop",
    "movement_state",
    "active_program",
]:

    known = (
        prefault[column]
        .notna()
        & (
            prefault[column]
            .astype(str)
            .str.upper()
            != "UNKNOWN"
        )
    ).sum()

    percentage = (
        known
        / len(prefault)
        * 100
    )

    print(
        f"{column:<25}"
        f"{known:>6,} / {len(prefault):,}"
        f" ({percentage:6.2f}%)"
    )


# ----------------------------------------------------------------------
# 18. KEY FINDINGS
# ----------------------------------------------------------------------

print("\nKEY FINDINGS")
print("-" * 70)

if not execution_profile.empty:

    top_execution = execution_profile.iloc[0]

    print(
        f"1. Most common pre-fault execution state : "
        f"{top_execution['execution_state']}"
    )

    print(
        f"2. Faults in that state : "
        f"{int(top_execution['fault_count']):,}"
    )

    print(
        f"3. Share of all faults : "
        f"{top_execution['fault_share_percent']:.2f}%"
    )


if not mode_profile.empty:

    top_mode = mode_profile.iloc[0]

    print(
        f"4. Most common pre-fault operating mode : "
        f"{top_mode['operating_mode']}"
    )

    print(
        f"5. Faults in that mode : "
        f"{int(top_mode['fault_count']):,}"
    )


if not active_faults.empty:

    print(
        f"6. ACTIVE-state faults analysed : "
        f"{len(active_faults):,}"
    )

    top_active_code = (
        active_faults["diagnostic_code"]
        .value_counts()
        .head(1)
    )

    if not top_active_code.empty:

        print(
            f"7. Most common ACTIVE-state "
            f"fault code : "
            f"{top_active_code.index[0]}"
        )

        print(
            f"8. Occurrences : "
            f"{int(top_active_code.iloc[0]):,}"
        )


# ----------------------------------------------------------------------
# 19. SAVE
# ----------------------------------------------------------------------

print("\nSAVING OUTPUT DATASETS")
print("-" * 70)

prefault.to_csv(
    OUTPUT_FILE,
    index=False
)

execution_profile.to_csv(
    PROFILE_FILE,
    index=False
)

print(
    f"Pre-fault context : "
    f"{OUTPUT_FILE}"
)

print(
    f"Pre-fault profile : "
    f"{PROFILE_FILE}"
)


# ----------------------------------------------------------------------
# COMPLETE
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("PRE-FAULT CONTEXT ANALYSIS COMPLETE")
print("=" * 70)
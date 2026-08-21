from pathlib import Path

import pandas as pd


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 EVENT CONTEXT ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT CONTEXT ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------------------------------------

PROJECT_ROOT = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = PROJECT_ROOT / "raw" / "GFAgie01"

ANALYSIS_DIR = (
    PROJECT_ROOT
    / "03_Analysis_Data"
)

EVENT_FILE = (
    ANALYSIS_DIR
    / "GFAgie01_diagnostic_events.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD DIAGNOSTIC EVENTS
# ----------------------------------------------------------------------

print()
print("LOADING DIAGNOSTIC EVENTS")
print("-" * 70)

events = pd.read_csv(
    EVENT_FILE
)

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"],
    errors="coerce",
    utc=True
)

events = (
    events
    .dropna(
        subset=["event_timestamp"]
    )
    .sort_values(
        "event_timestamp"
    )
    .reset_index(
        drop=True
    )
)

print(
    f"Diagnostic events : {len(events):,}"
)


# ----------------------------------------------------------------------
# 3. CONTEXT SIGNALS
# ----------------------------------------------------------------------

context_signals = {
    "execution",
    "mode",
    "program",
    "avail",
    "estop",
    "move"
}


# ----------------------------------------------------------------------
# 4. READ RAW FILES
# ----------------------------------------------------------------------

print()
print("RECONSTRUCTING MACHINE CONTEXT")
print("-" * 70)

files = sorted(
    RAW_DIR.glob("*.txt")
)

print(
    f"Files to process : {len(files):,}"
)


context_records = []


for file_number, file in enumerate(
    files,
    start=1
):

    with open(
        file,
        "r",
        encoding="utf-8",
        errors="replace"
    ) as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            parts = line.split("|")

            if len(parts) < 3:
                continue

            timestamp_text = (
                parts[0].strip()
            )

            signal = (
                parts[1].strip()
            )

            if signal not in context_signals:
                continue

            value = (
                "|".join(parts[2:])
                .strip()
            )

            timestamp = pd.to_datetime(
                timestamp_text,
                errors="coerce",
                utc=True
            )

            if pd.isna(timestamp):
                continue

            context_records.append(
                {
                    "context_timestamp":
                        timestamp,

                    "signal":
                        signal,

                    "value":
                        value
                }
            )

    if (
        file_number % 100 == 0
        or file_number == len(files)
    ):

        print(
            f"Processed files : "
            f"{file_number:,} / "
            f"{len(files):,}"
        )


# ----------------------------------------------------------------------
# 5. BUILD CONTEXT DATAFRAME
# ----------------------------------------------------------------------

print()
print("BUILDING CONTEXT TABLE")
print("-" * 70)

context = pd.DataFrame(
    context_records
)

print(
    f"Context records : {len(context):,}"
)


context = (
    context
    .sort_values(
        "context_timestamp"
    )
    .reset_index(
        drop=True
    )
)


# ----------------------------------------------------------------------
# 6. PIVOT MACHINE CONTEXT
# ----------------------------------------------------------------------

print()
print("PIVOTING MACHINE CONTEXT")
print("-" * 70)

context = (
    context
    .drop_duplicates(
        subset=[
            "context_timestamp",
            "signal"
        ],
        keep="last"
    )
)

context_wide = (
    context
    .pivot(
        index="context_timestamp",
        columns="signal",
        values="value"
    )
    .reset_index()
)


context_wide.columns.name = None


# ----------------------------------------------------------------------
# 7. SORT EVENTS AND CONTEXT
# ----------------------------------------------------------------------

events = (
    events
    .sort_values(
        "event_timestamp"
    )
    .reset_index(
        drop=True
    )
)

context_wide = (
    context_wide
    .sort_values(
        "context_timestamp"
    )
    .reset_index(
        drop=True
    )
)


# ----------------------------------------------------------------------
# 8. AS-OF MERGE
# ----------------------------------------------------------------------

print()
print("ASSOCIATING EVENTS WITH MACHINE CONTEXT")
print("-" * 70)

event_context = pd.merge_asof(
    events,
    context_wide,
    left_on="event_timestamp",
    right_on="context_timestamp",
    direction="backward"
)


# ----------------------------------------------------------------------
# 9. RENAME CONTEXT COLUMNS
# ----------------------------------------------------------------------

event_context = event_context.rename(
    columns={
        "execution": "execution_state",
        "mode": "operating_mode",
        "program": "active_program",
        "avail": "availability",
        "estop": "emergency_stop",
        "move": "movement_state"
    }
)


# ----------------------------------------------------------------------
# 10. CONTEXT COVERAGE
# ----------------------------------------------------------------------

print()
print("CONTEXT COVERAGE")
print("-" * 70)

context_columns = [
    "execution_state",
    "operating_mode",
    "active_program",
    "availability",
    "emergency_stop",
    "movement_state"
]


for column in context_columns:

    if column in event_context.columns:

        known = (
            event_context[column]
            .notna()
            .sum()
        )

        total = len(event_context)

        percentage = (
            known
            / total
            * 100
        )

        print(
            f"{column:<25}"
            f"{known:>8,} / {total:,}"
            f" ({percentage:6.2f}%)"
        )


# ----------------------------------------------------------------------
# 11. NORMALISE CONTEXT TEXT
# ----------------------------------------------------------------------

for column in context_columns:

    if column in event_context.columns:

        event_context[column] = (
            event_context[column]
            .fillna("UNKNOWN")
            .astype(str)
            .str.strip()
        )


# ----------------------------------------------------------------------
# 12. EVENT PROFILE BY EXECUTION STATE
# ----------------------------------------------------------------------

print()
print("EVENT PROFILE BY EXECUTION STATE")
print("-" * 70)

execution_profile = (
    event_context
    .groupby(
        [
            "execution_state",
            "severity"
        ]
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
    execution_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 13. FAULT PROFILE BY EXECUTION STATE
# ----------------------------------------------------------------------

print()
print("FAULT PROFILE BY EXECUTION STATE")
print("-" * 70)

fault_execution_profile = (
    event_context[
        event_context["severity"]
        == "FAULT"
    ]
    .groupby(
        "execution_state"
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
    fault_execution_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. FAULT PROFILE BY OPERATING MODE
# ----------------------------------------------------------------------

print()
print("FAULT PROFILE BY OPERATING MODE")
print("-" * 70)

fault_mode_profile = (
    event_context[
        event_context["severity"]
        == "FAULT"
    ]
    .groupby(
        "operating_mode"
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
    fault_mode_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 15. TOP FAULTS BY EXECUTION STATE
# ----------------------------------------------------------------------

print()
print("TOP FAULTS BY EXECUTION STATE")
print("-" * 70)

fault_state_code_profile = (
    event_context[
        event_context["severity"]
        == "FAULT"
    ]
    .groupby(
        [
            "execution_state",
            "diagnostic_code",
            "diagnostic_message"
        ]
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
    fault_state_code_profile
    .head(30)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 16. OUTPUT FILES
# ----------------------------------------------------------------------

event_context_file = (
    ANALYSIS_DIR
    / "GFAgie01_event_context.csv"
)

execution_file = (
    ANALYSIS_DIR
    / "GFAgie01_event_execution_profile.csv"
)

fault_execution_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_execution_profile.csv"
)

fault_mode_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_mode_profile.csv"
)

fault_state_code_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_state_code_profile.csv"
)


event_context.to_csv(
    event_context_file,
    index=False
)

execution_profile.to_csv(
    execution_file,
    index=False
)

fault_execution_profile.to_csv(
    fault_execution_file,
    index=False
)

fault_mode_profile.to_csv(
    fault_mode_file,
    index=False
)

fault_state_code_profile.to_csv(
    fault_state_code_file,
    index=False
)


# ----------------------------------------------------------------------
# 17. COMPLETION
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("EVENT CONTEXT ANALYSIS COMPLETE")
print("=" * 70)

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Event context : {event_context_file}"
)

print(
    f"Execution profile : {execution_file}"
)

print(
    f"Fault execution profile : "
    f"{fault_execution_file}"
)

print(
    f"Fault mode profile : "
    f"{fault_mode_file}"
)

print(
    f"Fault/state profile : "
    f"{fault_state_code_file}"
)

print()
print("=" * 70)
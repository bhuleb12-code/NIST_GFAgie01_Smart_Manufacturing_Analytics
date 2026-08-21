from pathlib import Path

import pandas as pd


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 DIAGNOSTIC EVENT DATASET
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 DIAGNOSTIC EVENT DATASET")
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

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ----------------------------------------------------------------------
# 2. FIND RAW FILES
# ----------------------------------------------------------------------

files = sorted(
    RAW_DIR.glob("*.txt")
)


print()
print("RAW DATA")
print("-" * 70)
print(f"GFAgie01 files found : {len(files):,}")


if len(files) == 0:

    raise FileNotFoundError(
        "No GFAgie01 .txt files found."
    )


# ----------------------------------------------------------------------
# 3. TARGET DIAGNOSTIC SIGNALS
# ----------------------------------------------------------------------

diagnostic_signals = {
    "logic",
    "system"
}


# ----------------------------------------------------------------------
# 4. PARSE RAW FILES
# ----------------------------------------------------------------------

events = []

total_lines = 0
diagnostic_lines = 0


for file_number, file in enumerate(files, start=1):

    with open(
        file,
        "r",
        encoding="utf-8",
        errors="replace"
    ) as f:

        for line in f:

            total_lines += 1

            line = line.strip()

            if not line:
                continue

            parts = line.split("|")

            if len(parts) < 3:
                continue

            timestamp = parts[0].strip()
            signal = parts[1].strip()

            if signal not in diagnostic_signals:
                continue

            value = "|".join(
                parts[2:]
            ).strip()

            # ----------------------------------------------------------
            # Only diagnostic records containing a severity are kept
            # ----------------------------------------------------------

            value_parts = value.split("|")

            if len(value_parts) == 0:
                continue

            severity = (
                value_parts[0]
                .strip()
                .upper()
            )

            if severity not in {
                "FAULT",
                "WARNING",
                "NORMAL"
            }:
                continue

            diagnostic_lines += 1

            diagnostic_code = ""

            diagnostic_message = ""

            # ----------------------------------------------------------
            # Extract diagnostic code and message
            # ----------------------------------------------------------

            if len(value_parts) >= 2:

                diagnostic_code = (
                    value_parts[1]
                    .strip()
                )

            if len(value_parts) >= 4:

                diagnostic_message = (
                    value_parts[3]
                    .strip()
                )

            elif len(value_parts) >= 3:

                diagnostic_message = (
                    value_parts[2]
                    .strip()
                )

            events.append(
                {
                    "event_timestamp": timestamp,
                    "source_file": file.name,
                    "signal": signal,
                    "severity": severity,
                    "diagnostic_code": diagnostic_code,
                    "diagnostic_message": diagnostic_message,
                }
            )

    # --------------------------------------------------------------
    # Progress indicator
    # --------------------------------------------------------------

    if (
        file_number % 100 == 0
        or file_number == len(files)
    ):

        print(
            f"Processed files : "
            f"{file_number:,} / {len(files):,}"
        )


# ----------------------------------------------------------------------
# 5. CREATE DATAFRAME
# ----------------------------------------------------------------------

print()
print("BUILDING EVENT DATASET")
print("-" * 70)

event_data = pd.DataFrame(
    events
)


if event_data.empty:

    raise ValueError(
        "No diagnostic events were identified."
    )


# ----------------------------------------------------------------------
# 6. NORMALISE TIMESTAMP
# ----------------------------------------------------------------------

event_data["event_timestamp"] = (
    pd.to_datetime(
        event_data["event_timestamp"],
        errors="coerce",
        utc=True
    )
)


event_data = event_data.dropna(
    subset=["event_timestamp"]
)


# ----------------------------------------------------------------------
# 7. CLEAN TEXT FIELDS
# ----------------------------------------------------------------------

text_columns = [
    "source_file",
    "signal",
    "severity",
    "diagnostic_code",
    "diagnostic_message"
]


for column in text_columns:

    event_data[column] = (
        event_data[column]
        .astype(str)
        .str.strip()
    )


# ----------------------------------------------------------------------
# 8. SORT EVENTS CHRONOLOGICALLY
# ----------------------------------------------------------------------

event_data = (
    event_data
    .sort_values(
        "event_timestamp"
    )
    .reset_index(
        drop=True
    )
)


# ----------------------------------------------------------------------
# 9. EVENT IDENTIFIER
# ----------------------------------------------------------------------

event_data.insert(
    0,
    "event_id",
    range(
        1,
        len(event_data) + 1
    )
)


# ----------------------------------------------------------------------
# 10. EVENT PROFILE
# ----------------------------------------------------------------------

print()
print("EVENT DATASET PROFILE")
print("-" * 70)

print(
    f"Total raw lines processed : "
    f"{total_lines:,}"
)

print(
    f"Diagnostic records found  : "
    f"{diagnostic_lines:,}"
)

print(
    f"Clean event records       : "
    f"{len(event_data):,}"
)


# ----------------------------------------------------------------------
# 11. SEVERITY PROFILE
# ----------------------------------------------------------------------

print()
print("SEVERITY PROFILE")
print("-" * 70)

severity_profile = (
    event_data
    .groupby(
        "severity"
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
    severity_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 12. SIGNAL PROFILE
# ----------------------------------------------------------------------

print()
print("DIAGNOSTIC SIGNAL PROFILE")
print("-" * 70)

signal_profile = (
    event_data
    .groupby(
        [
            "signal",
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
    signal_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 13. TOP DIAGNOSTIC CODES
# ----------------------------------------------------------------------

print()
print("TOP DIAGNOSTIC CODES")
print("-" * 70)

code_profile = (
    event_data[
        event_data["diagnostic_code"]
        != ""
    ]
    .groupby(
        [
            "signal",
            "severity",
            "diagnostic_code",
            "diagnostic_message"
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
    code_profile
    .head(30)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. FAULT PROFILE
# ----------------------------------------------------------------------

print()
print("FAULT PROFILE")
print("-" * 70)

fault_profile = (
    event_data[
        event_data["severity"]
        == "FAULT"
    ]
    .groupby(
        [
            "signal",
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


if fault_profile.empty:

    print(
        "No FAULT events identified."
    )

else:

    print(
        fault_profile
        .head(30)
        .to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 15. OUTPUT FILES
# ----------------------------------------------------------------------

event_file = (
    ANALYSIS_DIR
    / "GFAgie01_diagnostic_events.csv"
)

severity_file = (
    ANALYSIS_DIR
    / "GFAgie01_event_severity_profile.csv"
)

signal_file = (
    ANALYSIS_DIR
    / "GFAgie01_diagnostic_signal_profile.csv"
)

code_file = (
    ANALYSIS_DIR
    / "GFAgie01_diagnostic_code_profile.csv"
)


event_data.to_csv(
    event_file,
    index=False
)

severity_profile.to_csv(
    severity_file,
    index=False
)

signal_profile.to_csv(
    signal_file,
    index=False
)

code_profile.to_csv(
    code_file,
    index=False
)


# ----------------------------------------------------------------------
# 16. COMPLETION
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("DIAGNOSTIC EVENT DATASET COMPLETE")
print("=" * 70)

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Diagnostic events : {event_file}"
)

print(
    f"Severity profile  : {severity_file}"
)

print(
    f"Signal profile    : {signal_file}"
)

print(
    f"Code profile      : {code_file}"
)

print()
print("=" * 70)
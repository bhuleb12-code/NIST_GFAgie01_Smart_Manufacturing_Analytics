import os
import glob
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 EVENT / STATE CORRELATION ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 EVENT / STATE CORRELATION ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

RAW_DIR = os.path.join(
    BASE_DIR,
    "raw",
    "GFAgie01"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ----------------------------------------------------------------------
# 2. OUTPUT FILES
# ----------------------------------------------------------------------

COMBINED_RAW_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_combined_raw_events.csv"
)

SIGNAL_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_signal_profile.csv"
)

SIGNAL_VALUE_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_signal_value_profile.csv"
)

STATE_TRANSITIONS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_machine_state_transitions.csv"
)

POSITION_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_position_profile.csv"
)

CONTROL_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_control_signal_profile.csv"
)

ASSET_EVENT_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_asset_event_profile.csv"
)

ESTOP_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_estop_profile.csv"
)

AVAILABILITY_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_availability_profile.csv"
)

DAILY_EVENT_PROFILE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_daily_event_profile.csv"
)

SIGNAL_COMPLETENESS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_signal_completeness.csv"
)

RAW_REPORT_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_raw_event_profile_report.txt"
)


# ----------------------------------------------------------------------
# 3. FIND RAW FILES
# ----------------------------------------------------------------------

raw_files = sorted(
    glob.glob(
        os.path.join(
            RAW_DIR,
            "GFAgie01-*.txt"
        )
    )
)

if not raw_files:

    print()
    print("ERROR")
    print("-" * 70)
    print("Could not locate GFAgie01 raw TXT files.")
    print()
    print("Expected files inside:")
    print(RAW_DIR)
    print()

    raise SystemExit(1)


print()
print("RAW DATA DISCOVERY")
print("-" * 70)
print(f"Raw files found        : {len(raw_files):,}")
print(f"Raw directory           : {RAW_DIR}")


# ----------------------------------------------------------------------
# 4. READ RAW EVENTS
#
# Important:
#
# GFAgie01 contains records with both:
#
# timestamp|signal|value
#
# and:
#
# timestamp|signal|value||||
#
# We only require the first three fields for the event model.
# ----------------------------------------------------------------------

print()
print("READING RAW EVENT FILES")
print("-" * 70)

records = []

files_read = 0
files_with_errors = 0
files_with_short_records = 0

three_field_records = 0
extended_records = 0
invalid_records = 0


for file_number, file_path in enumerate(raw_files, start=1):

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="replace"
        ) as f:

            for line in f:

                line = line.strip()

                if not line:
                    continue

                parts = line.split("|")

                # ------------------------------------------------------
                # We require at least:
                #
                # timestamp
                # signal
                # value
                # ------------------------------------------------------

                if len(parts) < 3:

                    invalid_records += 1
                    files_with_errors += 1

                    continue

                timestamp = parts[0].strip()
                signal = parts[1].strip()
                value = parts[2].strip()

                if len(parts) == 3:

                    three_field_records += 1

                else:

                    extended_records += 1

                records.append(
                    {
                        "timestamp": timestamp,
                        "signal": signal,
                        "value": value
                    }
                )

        files_read += 1

    except Exception as e:

        files_with_errors += 1

        print(
            f"WARNING: Could not read "
            f"{os.path.basename(file_path)}: {e}"
        )


print()
print("RAW INGESTION SUMMARY")
print("-" * 70)

print(
    f"Files successfully read : {files_read:,}"
)

print(
    f"Files with issues       : {files_with_errors:,}"
)

print(
    f"3-field records         : {three_field_records:,}"
)

print(
    f"Extended records        : {extended_records:,}"
)

print(
    f"Invalid records         : {invalid_records:,}"
)

print(
    f"Raw records loaded      : {len(records):,}"
)


# ----------------------------------------------------------------------
# 5. CREATE DATAFRAME
# ----------------------------------------------------------------------

if not records:

    print()
    print("ERROR")
    print("-" * 70)
    print("No usable records were loaded.")

    raise SystemExit(1)


df = pd.DataFrame(records)


# ----------------------------------------------------------------------
# 6. NORMALISE TIMESTAMPS
# ----------------------------------------------------------------------

print()
print("NORMALISING RAW EVENTS")
print("-" * 70)

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True
)

invalid_timestamps = df["timestamp"].isna().sum()

if invalid_timestamps:

    print(
        f"Invalid timestamps removed : "
        f"{invalid_timestamps:,}"
    )

    df = df.dropna(
        subset=["timestamp"]
    )


df["signal"] = (
    df["signal"]
    .astype(str)
    .str.strip()
)

df["value"] = (
    df["value"]
    .astype(str)
    .str.strip()
)


df = df.sort_values(
    "timestamp"
).reset_index(
    drop=True
)


print(
    f"Valid timestamp records: "
    f"{len(df):,}"
)

print(
    f"Unique signals        : "
    f"{df['signal'].nunique():,}"
)


# ----------------------------------------------------------------------
# 7. DATA COVERAGE
# ----------------------------------------------------------------------

print()
print("CALCULATING DATA COVERAGE")
print("-" * 70)

first_timestamp = df["timestamp"].min()
last_timestamp = df["timestamp"].max()

observed_duration = (
    last_timestamp - first_timestamp
)

print(
    f"First event            : {first_timestamp}"
)

print(
    f"Last event             : {last_timestamp}"
)

print(
    f"Observed duration      : {observed_duration}"
)


# ----------------------------------------------------------------------
# 8. SIGNAL PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING SIGNAL PROFILE")
print("-" * 70)


def classify_signal(signal):

    signal_lower = signal.lower()

    if signal_lower in {
        "aposition",
        "cposition",
        "xposition",
        "yposition",
        "zposition",
        "path_pos"
    }:

        return "POSITION"

    if signal_lower in {
        "fovr",
        "sovr",
        "cnc_temp"
    }:

        return "CONTROL"

    if signal_lower in {
        "servo",
        "comms",
        "pneumatic",
        "hydraulic",
        "logic",
        "motion"
    }:

        return "MACHINE_STATE"

    if signal_lower in {
        "avail",
        "estop"
    }:

        return "MACHINE_STATUS"

    if signal_lower in {
        "system",
        "execution",
        "mode",
        "program",
        "line",
        "move"
    }:

        return "MACHINE_STATE"

    if signal_lower in {
        "gfagie01_asset_chg",
        "gfagie01_asset_rem"
    }:

        return "ASSET_EVENT"

    return "OTHER"


df["signal_type"] = df["signal"].apply(
    classify_signal
)


signal_profile = (
    df.groupby("signal")
    .agg(
        records=("value", "size"),
        unique_values=("value", "nunique"),
        first_timestamp=("timestamp", "min"),
        last_timestamp=("timestamp", "max")
    )
    .reset_index()
)


unavailable_values = {
    "UNAVAILABLE",
    "Unavailable",
    "unavailable"
}


signal_profile["unavailable_records"] = (
    df.assign(
        unavailable=df["value"].isin(
            unavailable_values
        )
    )
    .groupby("signal")["unavailable"]
    .sum()
    .values
)


signal_profile["unavailable_share_percent"] = (
    signal_profile["unavailable_records"]
    /
    signal_profile["records"]
    * 100
)


signal_type_lookup = (
    df[
        [
            "signal",
            "signal_type"
        ]
    ]
    .drop_duplicates()
)


signal_profile = signal_profile.merge(
    signal_type_lookup,
    on="signal",
    how="left"
)


signal_profile = signal_profile.sort_values(
    [
        "records",
        "signal"
    ],
    ascending=[
        False,
        True
    ]
)


print(
    signal_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 9. SIGNAL VALUE PROFILE
# ----------------------------------------------------------------------

print()
print("BUILDING SIGNAL VALUE PROFILE")
print("-" * 70)


signal_value_profile = (
    df.groupby(
        [
            "signal",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="occurrences"
    )
)


signal_value_profile = signal_value_profile.sort_values(
    [
        "signal",
        "occurrences"
    ],
    ascending=[
        True,
        False
    ]
)


# ----------------------------------------------------------------------
# 10. DOMINANT SIGNAL STATES
# ----------------------------------------------------------------------

print()
print("CALCULATING DOMINANT SIGNAL STATES")
print("-" * 70)


dominant_values = (
    signal_value_profile
    .sort_values(
        [
            "signal",
            "occurrences"
        ],
        ascending=[
            True,
            False
        ]
    )
    .drop_duplicates(
        "signal"
    )
    .rename(
        columns={
            "value": "dominant_value",
            "occurrences": "dominant_value_occurrences"
        }
    )
)


# ----------------------------------------------------------------------
# 11. STATE CHANGES
# ----------------------------------------------------------------------

print()
print("CALCULATING STATE CHANGES")
print("-" * 70)


df["previous_value"] = (
    df.groupby("signal")["value"]
    .shift(1)
)


df["state_change"] = (
    df["previous_value"].notna()
    &
    (
        df["previous_value"]
        !=
        df["value"]
    )
)


state_changes = df[
    df["state_change"]
].copy()


# ----------------------------------------------------------------------
# 12. MACHINE STATE TRANSITIONS
# ----------------------------------------------------------------------

print()
print("ANALYSING MACHINE-STATE SIGNALS")
print("-" * 70)


machine_state_signals = [
    "servo",
    "comms",
    "pneumatic",
    "hydraulic",
    "logic",
    "motion",
    "avail",
    "execution",
    "mode",
    "program",
    "line",
    "move",
    "system"
]


machine_state_df = df[
    df["signal"].isin(
        machine_state_signals
    )
].copy()


machine_state_transitions = (
    machine_state_df[
        machine_state_df["state_change"]
    ]
    .groupby(
        [
            "signal",
            "previous_value",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="transition_count"
    )
)


# ----------------------------------------------------------------------
# 13. POSITION SIGNAL ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING POSITION SIGNALS")
print("-" * 70)


position_signals = [
    "Aposition",
    "Cposition",
    "Xposition",
    "Yposition",
    "Zposition",
    "path_pos"
]


position_df = df[
    df["signal"].isin(
        position_signals
    )
].copy()


position_profile = (
    position_df
    .groupby("signal")
    .agg(
        records=("value", "size"),
        unique_values=("value", "nunique"),
        first_value=("value", "first"),
        last_value=("value", "last"),
        state_changes=("state_change", "sum")
    )
    .reset_index()
)


# ----------------------------------------------------------------------
# 14. CNC / OVERRIDE / CONTROL SIGNAL ANALYSIS
# ----------------------------------------------------------------------

print()
print("ANALYSING CNC / OVERRIDE SIGNALS")
print("-" * 70)


control_signals = [
    "cnc_temp",
    "Fovr",
    "Sovr"
]


control_df = df[
    df["signal"].isin(
        control_signals
    )
].copy()


control_profile = (
    control_df
    .groupby("signal")
    .agg(
        records=("value", "size"),
        unique_values=("value", "nunique"),
        first_value=("value", "first"),
        last_value=("value", "last"),
        state_changes=("state_change", "sum")
    )
    .reset_index()
)


# ----------------------------------------------------------------------
# 15. ASSET EVENTS
# ----------------------------------------------------------------------

print()
print("ANALYSING ASSET EVENTS")
print("-" * 70)


asset_signals = [
    "GFAgie01_asset_chg",
    "GFAgie01_asset_rem"
]


asset_df = df[
    df["signal"].isin(
        asset_signals
    )
].copy()


asset_event_profile = (
    asset_df
    .groupby(
        [
            "signal",
            "value"
        ]
    )
    .size()
    .reset_index(
        name="occurrences"
    )
)


print(
    asset_event_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 16. ESTOP EVENTS
# ----------------------------------------------------------------------

print()
print("ANALYSING ESTOP EVENTS")
print("-" * 70)


estop_df = df[
    df["signal"] == "estop"
].copy()


estop_profile = (
    estop_df
    .groupby("value")
    .size()
    .reset_index(
        name="occurrences"
    )
)


print(
    estop_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 17. MACHINE AVAILABILITY
# ----------------------------------------------------------------------

print()
print("ANALYSING MACHINE AVAILABILITY")
print("-" * 70)


availability_df = df[
    df["signal"] == "avail"
].copy()


availability_profile = (
    availability_df
    .groupby("value")
    .size()
    .reset_index(
        name="occurrences"
    )
)


print(
    availability_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 18. MACHINE STATE TRANSITIONS
# ----------------------------------------------------------------------

print()
print("CALCULATING MACHINE STATE TRANSITIONS")
print("-" * 70)


state_transitions = (
    machine_state_transitions
    .sort_values(
        "transition_count",
        ascending=False
    )
)


# ----------------------------------------------------------------------
# 19. EVENT DENSITY
# ----------------------------------------------------------------------

print()
print("CALCULATING EVENT DENSITY")
print("-" * 70)


df["date"] = (
    df["timestamp"]
    .dt.date
)


daily_event_profile = (
    df.groupby("date")
    .agg(
        event_count=("value", "size"),
        unique_signals=("signal", "nunique")
    )
    .reset_index()
)


# ----------------------------------------------------------------------
# 20. SIGNAL COMPLETENESS
# ----------------------------------------------------------------------

print()
print("CALCULATING SIGNAL COMPLETENESS")
print("-" * 70)


signal_completeness = (
    df.groupby("signal")
    .agg(
        records=("value", "size"),
        unavailable_records=(
            "value",
            lambda x: x.isin(
                unavailable_values
            ).sum()
        ),
        unique_values=("value", "nunique")
    )
    .reset_index()
)


signal_completeness["available_records"] = (
    signal_completeness["records"]
    -
    signal_completeness["unavailable_records"]
)


signal_completeness["availability_percent"] = (
    signal_completeness["available_records"]
    /
    signal_completeness["records"]
    * 100
)


# ----------------------------------------------------------------------
# 21. TOP MACHINE STATE TRANSITIONS
# ----------------------------------------------------------------------

print()
print("TOP MACHINE STATE TRANSITIONS")
print("-" * 70)


if state_transitions.empty:

    print("No machine-state transitions detected.")

else:

    print(
        state_transitions.head(20)
        .to_string(index=False)
    )


# ----------------------------------------------------------------------
# 22. SIGNAL SUMMARY
# ----------------------------------------------------------------------

signal_summary = (
    signal_profile
    .merge(
        dominant_values[
            [
                "signal",
                "dominant_value",
                "dominant_value_occurrences"
            ]
        ],
        on="signal",
        how="left"
    )
)


state_change_counts = (
    df.groupby("signal")["state_change"]
    .sum()
    .reset_index(
        name="state_changes"
    )
)


signal_summary = signal_summary.merge(
    state_change_counts,
    on="signal",
    how="left"
)


signal_summary = signal_summary[
    [
        "signal",
        "records",
        "unique_values",
        "dominant_value",
        "dominant_value_occurrences",
        "state_changes",
        "signal_type"
    ]
]


signal_summary = signal_summary.sort_values(
    [
        "records",
        "signal"
    ],
    ascending=[
        False,
        True
    ]
)


print()
print("SIGNAL SUMMARY")
print("-" * 70)

print(
    signal_summary.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 23. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)


df[
    [
        "timestamp",
        "signal",
        "value",
        "signal_type"
    ]
].to_csv(
    COMBINED_RAW_FILE,
    index=False
)


signal_profile.to_csv(
    SIGNAL_PROFILE_FILE,
    index=False
)


signal_value_profile.to_csv(
    SIGNAL_VALUE_PROFILE_FILE,
    index=False
)


state_transitions.to_csv(
    STATE_TRANSITIONS_FILE,
    index=False
)


position_profile.to_csv(
    POSITION_PROFILE_FILE,
    index=False
)


control_profile.to_csv(
    CONTROL_PROFILE_FILE,
    index=False
)


asset_event_profile.to_csv(
    ASSET_EVENT_PROFILE_FILE,
    index=False
)


estop_profile.to_csv(
    ESTOP_PROFILE_FILE,
    index=False
)


availability_profile.to_csv(
    AVAILABILITY_PROFILE_FILE,
    index=False
)


daily_event_profile.to_csv(
    DAILY_EVENT_PROFILE_FILE,
    index=False
)


signal_completeness.to_csv(
    SIGNAL_COMPLETENESS_FILE,
    index=False
)


print(
    f"Combined raw events    : {COMBINED_RAW_FILE}"
)

print(
    f"Signal profile         : {SIGNAL_PROFILE_FILE}"
)

print(
    f"Signal value profile   : {SIGNAL_VALUE_PROFILE_FILE}"
)

print(
    f"State transitions      : {STATE_TRANSITIONS_FILE}"
)

print(
    f"Position profile       : {POSITION_PROFILE_FILE}"
)

print(
    f"Control profile        : {CONTROL_PROFILE_FILE}"
)

print(
    f"Asset event profile    : {ASSET_EVENT_PROFILE_FILE}"
)

print(
    f"ESTOP profile          : {ESTOP_PROFILE_FILE}"
)

print(
    f"Availability profile   : {AVAILABILITY_PROFILE_FILE}"
)

print(
    f"Daily event profile    : {DAILY_EVENT_PROFILE_FILE}"
)

print(
    f"Signal completeness    : {SIGNAL_COMPLETENESS_FILE}"
)


# ----------------------------------------------------------------------
# 24. GENERATE RAW EVENT PROFILE REPORT
# ----------------------------------------------------------------------

print()
print("GENERATING RAW EVENT PROFILE REPORT")
print("-" * 70)


with open(
    RAW_REPORT_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 RAW EVENT PROFILE SUMMARY\n"
    )

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        f"Raw files analysed   : {files_read:,}\n"
    )

    report.write(
        f"Raw records analysed : {len(df):,}\n"
    )

    report.write(
        f"Unique signals       : "
        f"{df['signal'].nunique():,}\n"
    )

    report.write(
        f"State transitions    : "
        f"{int(df['state_change'].sum()):,}\n"
    )

    report.write(
        f"First timestamp      : "
        f"{first_timestamp}\n"
    )

    report.write(
        f"Last timestamp       : "
        f"{last_timestamp}\n"
    )

    report.write("\n")

    report.write(
        "INGESTION FORMAT SUMMARY\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        f"3-field records      : "
        f"{three_field_records:,}\n"
    )

    report.write(
        f"Extended records     : "
        f"{extended_records:,}\n"
    )

    report.write(
        f"Invalid records      : "
        f"{invalid_records:,}\n"
    )

    report.write("\n")

    report.write(
        "TOP SIGNALS BY RECORD COUNT\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    for _, row in signal_summary.head(10).iterrows():

        report.write(
            f"{str(row['signal']):24s} | "
            f"records={int(row['records']):<8d} | "
            f"values={int(row['unique_values']):<5d} | "
            f"dominant={row['dominant_value']}\n"
        )


print(
    f"Raw event report       : {RAW_REPORT_FILE}"
)


# ----------------------------------------------------------------------
# 25. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 RAW EVENT PROFILING COMPLETE")
print("=" * 70)

print()
print(
    f"Files analysed        : {files_read:,}"
)

print(
    f"Records loaded        : {len(df):,}"
)

print(
    f"Unique signals        : {df['signal'].nunique():,}"
)

print(
    f"State transitions     : "
    f"{int(df['state_change'].sum()):,}"
)

print(
    f"First timestamp       : {first_timestamp}"
)

print(
    f"Last timestamp        : {last_timestamp}"
)

print()
print(
    "Outputs saved to:"
)

print(
    OUTPUT_DIR
)

print()
print("=" * 70)
from pathlib import Path
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FAULT DENSITY BY EXECUTION STATE
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT DENSITY BY EXECUTION STATE")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------------------------------------

PROJECT_ROOT = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

ANALYSIS_DIR = PROJECT_ROOT / "03_Analysis_Data"


# ----------------------------------------------------------------------
# 2. LOAD EVENT CONTEXT
# ----------------------------------------------------------------------

INPUT_FILE = (
    ANALYSIS_DIR
    / "GFAgie01_event_context.csv"
)

print()
print("LOADING EVENT CONTEXT")
print("-" * 70)

events = pd.read_csv(
    INPUT_FILE,
    low_memory=False
)

print(
    f"Event records : {len(events):,}"
)


# ----------------------------------------------------------------------
# 3. LOAD RAW GFAgie01 FILES
# ----------------------------------------------------------------------

RAW_DIR = (
    PROJECT_ROOT
    / "raw"
    / "GFAgie01"
)

files = sorted(
    RAW_DIR.glob("*.txt")
)

print()
print("LOADING MACHINE TELEMETRY")
print("-" * 70)

print(
    f"GFAgie01 files : {len(files):,}"
)


# ----------------------------------------------------------------------
# 4. RECONSTRUCT EXECUTION STATE PERIODS
# ----------------------------------------------------------------------

print()
print("RECONSTRUCTING EXECUTION STATE PERIODS")
print("-" * 70)

state_records = []

processed = 0

for file in files:

    processed += 1

    try:

        with open(
            file,
            "r",
            errors="replace"
        ) as f:

            for line in f:

                parts = line.rstrip("\n").split("|")

                if len(parts) < 3:
                    continue

                timestamp = parts[0].strip()
                signal = parts[1].strip()
                value = parts[2].strip()

                if signal != "execution":
                    continue

                if value in (
                    "",
                    "UNAVAILABLE"
                ):
                    continue

                state_records.append(
                    {
                        "timestamp": timestamp,
                        "execution_state": value
                    }
                )

    except Exception:
        continue

    if (
        processed % 100 == 0
        or processed == len(files)
    ):

        print(
            f"Processed files : "
            f"{processed:,} / {len(files):,}"
        )


# ----------------------------------------------------------------------
# 5. CREATE STATE DATAFRAME
# ----------------------------------------------------------------------

state_df = pd.DataFrame(
    state_records
)

state_df["timestamp"] = pd.to_datetime(
    state_df["timestamp"],
    errors="coerce",
    utc=True
)

state_df = (
    state_df
    .dropna(subset=["timestamp"])
    .sort_values("timestamp")
    .reset_index(drop=True)
)


# ----------------------------------------------------------------------
# 6. REMOVE DUPLICATE STATE VALUES
# ----------------------------------------------------------------------

state_df["previous_state"] = (
    state_df["execution_state"].shift(1)
)

state_df = state_df[
    state_df["execution_state"]
    != state_df["previous_state"]
].copy()

state_df = (
    state_df
    .drop(columns=["previous_state"])
    .reset_index(drop=True)
)


# ----------------------------------------------------------------------
# 7. BUILD STATE PERIODS
# ----------------------------------------------------------------------

state_df["next_timestamp"] = (
    state_df["timestamp"].shift(-1)
)

state_df["duration_seconds"] = (
    state_df["next_timestamp"]
    - state_df["timestamp"]
).dt.total_seconds()


state_periods = state_df[
    state_df["duration_seconds"].notna()
    &
    (
        state_df["duration_seconds"] > 0
    )
].copy()


print()
print("STATE PERIODS")
print("-" * 70)

print(
    f"State periods : "
    f"{len(state_periods):,}"
)


# ----------------------------------------------------------------------
# 8. STATE DURATION PROFILE
# ----------------------------------------------------------------------

state_duration = (
    state_periods
    .groupby(
        "execution_state",
        dropna=False
    )
    .agg(
        state_periods=(
            "execution_state",
            "size"
        ),
        duration_seconds=(
            "duration_seconds",
            "sum"
        )
    )
    .reset_index()
)


state_duration["duration_hours"] = (
    state_duration["duration_seconds"]
    / 3600
)


# ----------------------------------------------------------------------
# 9. FAULT PROFILE
# ----------------------------------------------------------------------

faults = events[
    events["severity"]
    .astype(str)
    .str.upper()
    .eq("FAULT")
].copy()


faults["execution_state"] = (
    faults["execution_state"]
    .fillna("UNKNOWN")
)


faults["execution_state"] = (
    faults["execution_state"]
    .astype(str)
    .str.strip()
)


fault_counts = (
    faults
    .groupby(
        "execution_state",
        dropna=False
    )
    .size()
    .reset_index(
        name="fault_count"
    )
)


# ----------------------------------------------------------------------
# 10. COMBINE DURATION AND FAULTS
# ----------------------------------------------------------------------

density = pd.merge(
    state_duration,
    fault_counts,
    on="execution_state",
    how="left"
)

density["fault_count"] = (
    density["fault_count"]
    .fillna(0)
)


# ----------------------------------------------------------------------
# 11. CALCULATE FAULT DENSITY
# ----------------------------------------------------------------------

density["faults_per_hour"] = np.where(
    density["duration_hours"] > 0,
    density["fault_count"]
    /
    density["duration_hours"],
    np.nan
)


density["fault_share_percent"] = (
    density["fault_count"]
    /
    density["fault_count"].sum()
    * 100
).round(2)


density["duration_share_percent"] = (
    density["duration_seconds"]
    /
    density["duration_seconds"].sum()
    * 100
).round(2)


# ----------------------------------------------------------------------
# 12. SORT BY FAULT DENSITY
# ----------------------------------------------------------------------

density = density.sort_values(
    "faults_per_hour",
    ascending=False
).reset_index(
    drop=True
)


# ----------------------------------------------------------------------
# 13. DISPLAY PROFILE
# ----------------------------------------------------------------------

print()
print("FAULT DENSITY BY EXECUTION STATE")
print("-" * 70)

print(
    density[
        [
            "execution_state",
            "state_periods",
            "duration_hours",
            "fault_count",
            "fault_share_percent",
            "duration_share_percent",
            "faults_per_hour"
        ]
    ].to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. KNOWN STATE ANALYSIS
# ----------------------------------------------------------------------

known = density[
    density["execution_state"]
    .astype(str)
    .str.upper()
    .isin(
        [
            "ACTIVE",
            "READY",
            "INTERRUPTED"
        ]
    )
].copy()


print()
print("KNOWN EXECUTION STATE RELIABILITY PROFILE")
print("-" * 70)

if len(known) > 0:

    print(
        known[
            [
                "execution_state",
                "duration_hours",
                "fault_count",
                "faults_per_hour"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 15. RELATIVE FAULT INTENSITY
# ----------------------------------------------------------------------

if len(known) > 0:

    baseline = (
        known["fault_count"].sum()
        /
        known["duration_hours"].sum()
    )

    known["relative_fault_intensity"] = (
        known["faults_per_hour"]
        / baseline
    ).round(2)

else:

    baseline = np.nan


print()
print("RELATIVE FAULT INTENSITY")
print("-" * 70)

if len(known) > 0:

    print(
        known[
            [
                "execution_state",
                "faults_per_hour",
                "relative_fault_intensity"
            ]
        ].to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 16. KEY FINDINGS
# ----------------------------------------------------------------------

print()
print("KEY FINDINGS")
print("-" * 70)

if len(known) > 0:

    highest_density = known.iloc[
        known["faults_per_hour"].argmax()
    ]

    lowest_density = known.iloc[
        known["faults_per_hour"].argmin()
    ]

    print(
        f"1. Baseline fault intensity : "
        f"{baseline:.2f} faults/hour"
    )

    print(
        f"2. Highest fault-density state : "
        f"{highest_density['execution_state']}"
    )

    print(
        f"3. Fault density in that state : "
        f"{highest_density['faults_per_hour']:.2f} faults/hour"
    )

    print(
        f"4. Lowest fault-density state : "
        f"{lowest_density['execution_state']}"
    )

    print(
        f"5. Fault density in that state : "
        f"{lowest_density['faults_per_hour']:.2f} faults/hour"
    )

    print()

    for _, row in known.iterrows():

        print(
            f"{row['execution_state']} : "
            f"{row['relative_fault_intensity']:.2f}x "
            f"baseline"
        )


# ----------------------------------------------------------------------
# 17. OUTPUT
# ----------------------------------------------------------------------

OUTPUT_FILE = (
    ANALYSIS_DIR
    / "GFAgie01_fault_density_by_execution_state.csv"
)

KNOWN_OUTPUT_FILE = (
    ANALYSIS_DIR
    / "GFAgie01_known_state_fault_intensity.csv"
)


density.to_csv(
    OUTPUT_FILE,
    index=False
)


known.to_csv(
    KNOWN_OUTPUT_FILE,
    index=False
)


# ----------------------------------------------------------------------
# 18. COMPLETION
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("FAULT DENSITY ANALYSIS COMPLETE")
print("=" * 70)

print()
print("OUTPUT FILES")
print("-" * 70)

print(
    f"Fault density : {OUTPUT_FILE}"
)

print(
    f"Known-state intensity : "
    f"{KNOWN_OUTPUT_FILE}"
)

print()
print("=" * 70)
from pathlib import Path
import pandas as pd
import numpy as np


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FAULT CONTEXT & OPERATIONAL RISK ANALYSIS
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT CONTEXT & OPERATIONAL RISK ANALYSIS")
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

df = pd.read_csv(
    INPUT_FILE,
    low_memory=False
)

print(f"Event context records : {len(df):,}")


# ----------------------------------------------------------------------
# 3. NORMALISE TEXT
# ----------------------------------------------------------------------

for col in df.columns:

    if df[col].dtype == "object":

        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
        )


# ----------------------------------------------------------------------
# 4. NORMALISE SEVERITY
# ----------------------------------------------------------------------

df["severity"] = (
    df["severity"]
    .astype(str)
    .str.upper()
    .str.strip()
)


# ----------------------------------------------------------------------
# 5. FAULT DATASET
# ----------------------------------------------------------------------

faults = df[
    df["severity"] == "FAULT"
].copy()

print()
print("FAULT DATASET")
print("-" * 70)
print(f"Fault records : {len(faults):,}")


# ----------------------------------------------------------------------
# 6. FAULTS BY EXECUTION STATE
# ----------------------------------------------------------------------

print()
print("FAULTS BY EXECUTION STATE")
print("-" * 70)

fault_execution = (
    faults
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

fault_execution["fault_share_percent"] = (
    fault_execution["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_execution.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 7. FAULTS BY OPERATING MODE
# ----------------------------------------------------------------------

print()
print("FAULTS BY OPERATING MODE")
print("-" * 70)

fault_mode = (
    faults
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

fault_mode["fault_share_percent"] = (
    fault_mode["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_mode.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 8. FAULTS BY AVAILABILITY
# ----------------------------------------------------------------------

print()
print("FAULTS BY MACHINE AVAILABILITY")
print("-" * 70)

fault_availability = (
    faults
    .groupby(
        "availability",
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

fault_availability["fault_share_percent"] = (
    fault_availability["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_availability.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 9. FAULTS BY EMERGENCY STOP STATE
# ----------------------------------------------------------------------

print()
print("FAULTS BY EMERGENCY STOP STATE")
print("-" * 70)

fault_estop = (
    faults
    .groupby(
        "emergency_stop",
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

fault_estop["fault_share_percent"] = (
    fault_estop["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_estop.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 10. FAULTS BY MOVEMENT STATE
# ----------------------------------------------------------------------

print()
print("FAULTS BY MOVEMENT STATE")
print("-" * 70)

fault_movement = (
    faults
    .groupby(
        "movement_state",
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

fault_movement["fault_share_percent"] = (
    fault_movement["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_movement.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 11. TOP FAULT CODES
# ----------------------------------------------------------------------

print()
print("TOP FAULT CODES")
print("-" * 70)

fault_code = (
    faults
    .groupby(
        [
            "diagnostic_code",
            "diagnostic_message"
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

fault_code["fault_share_percent"] = (
    fault_code["fault_count"]
    / len(faults)
    * 100
).round(2)

print(
    fault_code.head(30).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 12. FAULT CODE BY EXECUTION STATE
# ----------------------------------------------------------------------

print()
print("TOP FAULTS BY EXECUTION STATE")
print("-" * 70)

fault_state_code = (
    faults
    .groupby(
        [
            "execution_state",
            "diagnostic_code",
            "diagnostic_message"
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
    fault_state_code.head(40).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 13. FAULT CODE BY OPERATING MODE
# ----------------------------------------------------------------------

print()
print("TOP FAULTS BY OPERATING MODE")
print("-" * 70)

fault_mode_code = (
    faults
    .groupby(
        [
            "operating_mode",
            "diagnostic_code",
            "diagnostic_message"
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
    fault_mode_code.head(40).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. FAULTS WITH KNOWN EXECUTION CONTEXT
# ----------------------------------------------------------------------

known_execution = faults[
    faults["execution_state"]
    .astype(str)
    .str.upper()
    .ne("UNKNOWN")
].copy()

print()
print("KNOWN EXECUTION CONTEXT")
print("-" * 70)

print(
    f"Faults with known execution state : "
    f"{len(known_execution):,}"
)

if len(known_execution) > 0:

    known_profile = (
        known_execution
        .groupby("execution_state")
        .size()
        .reset_index(
            name="fault_count"
        )
        .sort_values(
            "fault_count",
            ascending=False
        )
    )

    known_profile["share_of_known_context_percent"] = (
        known_profile["fault_count"]
        / len(known_execution)
        * 100
    ).round(2)

    print(
        known_profile.to_string(
            index=False
        )
    )


# ----------------------------------------------------------------------
# 15. OPERATIONAL RISK PROFILE
# ----------------------------------------------------------------------

print()
print("OPERATIONAL RISK PROFILE")
print("-" * 70)

risk_rows = []

for _, row in fault_execution.iterrows():

    state = row["execution_state"]

    if str(state).upper() == "UNKNOWN":
        risk_category = "UNKNOWN_CONTEXT"

    elif str(state).upper() == "ACTIVE":
        risk_category = "PRODUCTION_ACTIVE"

    elif str(state).upper() == "READY":
        risk_category = "MACHINE_READY"

    elif str(state).upper() == "INTERRUPTED":
        risk_category = "INTERRUPTED_OPERATION"

    else:
        risk_category = "OTHER"

    risk_rows.append(
        {
            "execution_state": state,
            "fault_count": row["fault_count"],
            "fault_share_percent":
                row["fault_share_percent"],
            "risk_category": risk_category
        }
    )

risk_profile = pd.DataFrame(
    risk_rows
)

print(
    risk_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 16. KEY FINDINGS
# ----------------------------------------------------------------------

print()
print("KEY FINDINGS")
print("-" * 70)

if len(faults) > 0:

    top_state = fault_execution.iloc[0]

    top_mode = fault_mode.iloc[0]

    top_code = fault_code.iloc[0]

    print(
        f"1. Total faults : {len(faults):,}"
    )

    print(
        f"2. Execution state with most faults : "
        f"{top_state['execution_state']}"
    )

    print(
        f"3. Faults in that state : "
        f"{int(top_state['fault_count']):,}"
    )

    print(
        f"4. Share of all faults : "
        f"{top_state['fault_share_percent']:.2f}%"
    )

    print(
        f"5. Operating mode with most faults : "
        f"{top_mode['operating_mode']}"
    )

    print(
        f"6. Faults in that mode : "
        f"{int(top_mode['fault_count']):,}"
    )

    print(
        f"7. Most common fault code : "
        f"{top_code['diagnostic_code']}"
    )

    print(
        f"8. Occurrences of most common fault : "
        f"{int(top_code['fault_count']):,}"
    )


# ----------------------------------------------------------------------
# 17. OUTPUT FILES
# ----------------------------------------------------------------------

fault_execution_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_execution_analysis.csv"
)

fault_mode_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_mode_analysis.csv"
)

fault_code_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_code_analysis.csv"
)

fault_state_code_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_state_code_analysis.csv"
)

fault_mode_code_file = (
    ANALYSIS_DIR
    / "GFAgie01_fault_mode_code_analysis.csv"
)

risk_file = (
    ANALYSIS_DIR
    / "GFAgie01_operational_risk_profile.csv"
)


fault_execution.to_csv(
    fault_execution_file,
    index=False
)

fault_mode.to_csv(
    fault_mode_file,
    index=False
)

fault_code.to_csv(
    fault_code_file,
    index=False
)

fault_state_code.to_csv(
    fault_state_code_file,
    index=False
)

fault_mode_code.to_csv(
    fault_mode_code_file,
    index=False
)

risk_profile.to_csv(
    risk_file,
    index=False
)


# ----------------------------------------------------------------------
# 18. COMPLETION
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("FAULT CONTEXT ANALYSIS COMPLETE")
print("=" * 70)

print()
print("OUTPUT FILES")
print("-" * 70)

print(f"Fault execution : {fault_execution_file}")
print(f"Fault mode      : {fault_mode_file}")
print(f"Fault codes     : {fault_code_file}")
print(f"Fault/state     : {fault_state_code_file}")
print(f"Fault/mode      : {fault_mode_code_file}")
print(f"Risk profile    : {risk_file}")

print()
print("=" * 70)
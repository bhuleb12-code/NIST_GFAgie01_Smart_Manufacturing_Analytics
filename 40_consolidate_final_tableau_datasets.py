import os
import shutil
import pandas as pd

# ==============================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FINAL TABLEAU DATASET CONSOLIDATION
# STEP 40
# ==============================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FINAL TABLEAU DATASET CONSOLIDATION")
print("=" * 70)

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

ANALYSIS_DIR = os.path.join(BASE_DIR, "03_Analysis_Data")
FINAL_DIR = os.path.join(BASE_DIR, "04_Final_Datasets")

os.makedirs(FINAL_DIR, exist_ok=True)

print("\nFINAL DATASET DIRECTORY")
print("-" * 70)
print(FINAL_DIR)


# ==============================================================
# HELPER FUNCTIONS
# ==============================================================

def load_csv(filename):
    path = os.path.join(ANALYSIS_DIR, filename)

    if not os.path.exists(path):
        print(f"WARNING: Missing file: {filename}")
        return None

    try:
        df = pd.read_csv(path)

        print(f"\nLoaded: {filename}")
        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

        return df

    except Exception as e:
        print(f"ERROR loading {filename}: {e}")
        return None


def save_dataset(df, filename):
    if df is None:
        return False

    path = os.path.join(FINAL_DIR, filename)

    df.to_csv(path, index=False)

    print(f"Saved: {filename}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")

    return True


# ==============================================================
# 1. MACHINE OVERVIEW
# ==============================================================

print("\n" + "=" * 70)
print("1. MACHINE OVERVIEW")
print("=" * 70)

overview_file = "GFAgie01_availability_summary.csv"

overview = load_csv(overview_file)

if overview is not None:
    save_dataset(
        overview,
        "01_Machine_Overview.csv"
    )


# ==============================================================
# 2. AVAILABILITY EPISODES
# ==============================================================

print("\n" + "=" * 70)
print("2. AVAILABILITY EPISODES")
print("=" * 70)

availability_file = "GFAgie01_availability_episodes.csv"

availability = load_csv(availability_file)

if availability is not None:
    save_dataset(
        availability,
        "02_Availability_Episodes.csv"
    )


# ==============================================================
# 3. AVAILABILITY SIGNAL EVIDENCE
# ==============================================================

print("\n" + "=" * 70)
print("3. AVAILABILITY SIGNAL EVIDENCE")
print("=" * 70)

availability_signal_file = (
    "GFAgie01_availability_loss_signal_evidence.csv"
)

availability_signal = load_csv(availability_signal_file)

if availability_signal is not None:
    save_dataset(
        availability_signal,
        "03_Availability_Signal_Evidence.csv"
    )


# ==============================================================
# 4. SIGNAL CONSISTENCY
# ==============================================================

print("\n" + "=" * 70)
print("4. SIGNAL CONSISTENCY")
print("=" * 70)

signal_consistency_file = (
    "GFAgie01_signal_consistency.csv"
)

signal_consistency = load_csv(signal_consistency_file)

if signal_consistency is not None:
    save_dataset(
        signal_consistency,
        "04_Signal_Consistency.csv"
    )


# ==============================================================
# 5. FAULT EVENTS
# ==============================================================

print("\n" + "=" * 70)
print("5. FAULT EVENTS")
print("=" * 70)

fault_episode = load_csv(
    "GFAgie01_fault_episode_analysis.csv"
)

fault_sequence = load_csv(
    "GFAgie01_fault_sequence_analysis.csv"
)

fault_events = None

if fault_episode is not None:
    fault_events = fault_episode.copy()

elif fault_sequence is not None:
    fault_events = fault_sequence.copy()

if fault_events is not None:
    save_dataset(
        fault_events,
        "05_Fault_Events.csv"
    )


# ==============================================================
# 6. FAULT CODES
# ==============================================================

print("\n" + "=" * 70)
print("6. FAULT CODES")
print("=" * 70)

fault_code = load_csv(
    "GFAgie01_fault_code_analysis.csv"
)

fault_recurrence = load_csv(
    "GFAgie01_fault_code_recurrence.csv"
)

fault_code_impact = load_csv(
    "GFAgie01_fault_code_impact_association.csv"
)

fault_code_interpretation = load_csv(
    "GFAgie01_fault_code_interpretation_profile.csv"
)

if fault_code is not None:
    save_dataset(
        fault_code,
        "06_Fault_Codes.csv"
    )

if fault_recurrence is not None:
    save_dataset(
        fault_recurrence,
        "06b_Fault_Code_Recurrence.csv"
    )

if fault_code_impact is not None:
    save_dataset(
        fault_code_impact,
        "06c_Fault_Code_Impact.csv"
    )

if fault_code_interpretation is not None:
    save_dataset(
        fault_code_interpretation,
        "06d_Fault_Code_Interpretation.csv"
    )


# ==============================================================
# 7. FAULT CONTEXT
# ==============================================================

print("\n" + "=" * 70)
print("7. FAULT CONTEXT")
print("=" * 70)

prefault = load_csv(
    "GFAgie01_prefault_context.csv"
)

prefault_profile = load_csv(
    "GFAgie01_prefault_profile.csv"
)

execution = load_csv(
    "GFAgie01_fault_execution_analysis.csv"
)

execution_profile = load_csv(
    "GFAgie01_fault_execution_profile.csv"
)

mode = load_csv(
    "GFAgie01_fault_mode_analysis.csv"
)

mode_profile = load_csv(
    "GFAgie01_fault_mode_profile.csv"
)

state_code = load_csv(
    "GFAgie01_fault_state_code_analysis.csv"
)

state_code_profile = load_csv(
    "GFAgie01_fault_state_code_profile.csv"
)

if prefault is not None:
    save_dataset(
        prefault,
        "07_Fault_PreFault_Context.csv"
    )

if prefault_profile is not None:
    save_dataset(
        prefault_profile,
        "07b_Fault_PreFault_Profile.csv"
    )

if execution is not None:
    save_dataset(
        execution,
        "07c_Fault_Execution.csv"
    )

if execution_profile is not None:
    save_dataset(
        execution_profile,
        "07d_Fault_Execution_Profile.csv"
    )

if mode is not None:
    save_dataset(
        mode,
        "07e_Fault_Mode.csv"
    )

if mode_profile is not None:
    save_dataset(
        mode_profile,
        "07f_Fault_Mode_Profile.csv"
    )

if state_code is not None:
    save_dataset(
        state_code,
        "07g_Fault_State_Code.csv"
    )

if state_code_profile is not None:
    save_dataset(
        state_code_profile,
        "07h_Fault_State_Code_Profile.csv"
    )


# ==============================================================
# 8. FAULT RISK
# ==============================================================

print("\n" + "=" * 70)
print("8. FAULT RISK")
print("=" * 70)

risk_association = load_csv(
    "GFAgie01_fault_risk_association.csv"
)

investigation_priority = load_csv(
    "GFAgie01_fault_investigation_priority.csv"
)

high_risk = load_csv(
    "GFAgie01_faults_leading_to_high_risk.csv"
)

high_risk_entry = load_csv(
    "GFAgie01_high_risk_entry_faults.csv"
)

high_risk_transition = load_csv(
    "GFAgie01_high_risk_fault_transitions.csv"
)

known_state_intensity = load_csv(
    "GFAgie01_known_state_fault_intensity.csv"
)

position_risk = load_csv(
    "GFAgie01_fault_position_risk_analysis.csv"
)

if risk_association is not None:
    save_dataset(
        risk_association,
        "08_Fault_Risk_Association.csv"
    )

if investigation_priority is not None:
    save_dataset(
        investigation_priority,
        "08b_Fault_Investigation_Priority.csv"
    )

if high_risk is not None:
    save_dataset(
        high_risk,
        "08c_High_Risk_Faults.csv"
    )

if high_risk_entry is not None:
    save_dataset(
        high_risk_entry,
        "08d_High_Risk_Entry_Faults.csv"
    )

if high_risk_transition is not None:
    save_dataset(
        high_risk_transition,
        "08e_High_Risk_Transitions.csv"
    )

if known_state_intensity is not None:
    save_dataset(
        known_state_intensity,
        "08f_Known_State_Fault_Intensity.csv"
    )

if position_risk is not None:
    save_dataset(
        position_risk,
        "08g_Fault_Position_Risk.csv"
    )


# ==============================================================
# 9. FAULT PROGRESSION
# ==============================================================

print("\n" + "=" * 70)
print("9. FAULT PROGRESSION")
print("=" * 70)

progression = load_csv(
    "GFAgie01_fault_progression_paths.csv"
)

transition = load_csv(
    "GFAgie01_fault_transition_analysis.csv"
)

loop = load_csv(
    "GFAgie01_fault_loop_analysis.csv"
)

escalation = load_csv(
    "GFAgie01_fault_escalation_profile.csv"
)

if progression is not None:
    save_dataset(
        progression,
        "09_Fault_Progression_Paths.csv"
    )

if transition is not None:
    save_dataset(
        transition,
        "09b_Fault_Transitions.csv"
    )

if loop is not None:
    save_dataset(
        loop,
        "09c_Fault_Loops.csv"
    )

if escalation is not None:
    save_dataset(
        escalation,
        "09d_Fault_Escalation.csv"
    )


# ==============================================================
# 10. FAULT EPISODE EVIDENCE
# ==============================================================

print("\n" + "=" * 70)
print("10. FAULT EPISODE EVIDENCE")
print("=" * 70)

episode_first_fault = load_csv(
    "GFAgie01_episode_first_fault_analysis.csv"
)

fault_density = load_csv(
    "GFAgie01_fault_density_by_execution_state.csv"
)

fault_mode_code = load_csv(
    "GFAgie01_fault_mode_code_analysis.csv"
)

if episode_first_fault is not None:
    save_dataset(
        episode_first_fault,
        "10_Fault_Episode_First_Fault.csv"
    )

if fault_density is not None:
    save_dataset(
        fault_density,
        "10b_Fault_Density_By_State.csv"
    )

if fault_mode_code is not None:
    save_dataset(
        fault_mode_code,
        "10c_Fault_Mode_Code.csv"
    )


# ==============================================================
# 11. DATASET MANIFEST
# ==============================================================

print("\n" + "=" * 70)
print("11. BUILDING FINAL DATASET MANIFEST")
print("=" * 70)

manifest = []

for filename in sorted(os.listdir(FINAL_DIR)):

    if not filename.lower().endswith(".csv"):
        continue

    path = os.path.join(FINAL_DIR, filename)

    try:
        df = pd.read_csv(path)

        manifest.append({
            "dataset": filename,
            "rows": len(df),
            "columns": len(df.columns),
            "column_list": " | ".join(df.columns.astype(str))
        })

    except Exception as e:

        manifest.append({
            "dataset": filename,
            "rows": None,
            "columns": None,
            "column_list": f"ERROR: {e}"
        })


manifest_df = pd.DataFrame(manifest)

save_dataset(
    manifest_df,
    "11_Final_Dataset_Manifest.csv"
)


# ==============================================================
# FINAL REPORT
# ==============================================================

print("\n" + "=" * 70)
print("FINAL TABLEAU DATASET CONSOLIDATION COMPLETE")
print("=" * 70)

print("\nFinal datasets created:")
print("-" * 70)

for filename in sorted(os.listdir(FINAL_DIR)):

    if filename.lower().endswith(".csv"):
        print(filename)

print("\n" + "=" * 70)
print("ANALYTICAL STORY CLOSED")
print("=" * 70)

print("""
The GFAgie01 analytical evidence has been packaged for Tableau.

The final evidence model covers:

1. Machine overview
2. Availability behaviour
3. Availability loss/recovery evidence
4. Operational signal consistency
5. Fault events
6. Fault codes
7. Fault context
8. Fault risk
9. Fault progression
10. Fault episodes

No new exploratory analysis has been introduced.

The next stage is visualization and interpretation in Tableau.
""")

print("=" * 70)
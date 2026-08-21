import os
import pandas as pd
import numpy as np


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT PROGRESSION & ESCALATION PATH ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
ANALYSIS_DIR = os.path.join(BASE_DIR, "03_Analysis_Data")

episode_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_risk_reclassified.csv"
)

sequence_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_sequence_analysis.csv"
)

transition_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_transition_impact_association.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print("\nLOADING ANALYTICAL DATA")
print("-" * 70)

episode_df = pd.read_csv(episode_file)
sequence_df = pd.read_csv(sequence_file)
transition_df = pd.read_csv(transition_file)

print(f"Episode records    : {len(episode_df):,}")
print(f"Sequence records   : {len(sequence_df):,}")
print(f"Transition records : {len(transition_df):,}")


# ----------------------------------------------------------------------
# 3. NORMALISE COLUMN NAMES
# ----------------------------------------------------------------------

episode_df.columns = episode_df.columns.str.strip()
sequence_df.columns = sequence_df.columns.str.strip()
transition_df.columns = transition_df.columns.str.strip()


# ----------------------------------------------------------------------
# 4. PREPARE EPISODE RISK LOOKUP
# ----------------------------------------------------------------------

print("\nPREPARING EPISODE RISK LOOKUP")
print("-" * 70)

episode_risk = episode_df[
    [
        "episode_id",
        "risk_category",
        "risk_score",
        "fault_count",
        "unique_fault_codes"
    ]
].copy()

episode_risk["episode_id"] = pd.to_numeric(
    episode_risk["episode_id"],
    errors="coerce"
)

sequence_df["episode_id"] = pd.to_numeric(
    sequence_df["episode_id"],
    errors="coerce"
)

sequence_df["sequence_position"] = pd.to_numeric(
    sequence_df["sequence_position"],
    errors="coerce"
)

sequence_df["diagnostic_code"] = (
    sequence_df["diagnostic_code"]
    .astype(str)
    .str.strip()
)

sequence_df["previous_fault_code"] = (
    sequence_df["previous_fault_code"]
    .astype(str)
    .str.strip()
)


# ----------------------------------------------------------------------
# 5. LINK SEQUENCE TO EPISODE RISK
# ----------------------------------------------------------------------

print("\nLINKING FAULT PROGRESSION TO EPISODE RISK")
print("-" * 70)

sequence_df = sequence_df.merge(
    episode_risk,
    on="episode_id",
    how="left",
    suffixes=("", "_episode")
)

unmatched = sequence_df["risk_category"].isna().sum()

print(f"Sequence records linked : {len(sequence_df):,}")
print(f"Unmatched sequence rows : {unmatched:,}")


# ----------------------------------------------------------------------
# 6. FAULT POSITION ANALYSIS
# ----------------------------------------------------------------------

print("\nANALYSING FAULT POSITION WITHIN EPISODES")
print("-" * 70)

position_risk = (
    sequence_df
    .groupby(
        ["sequence_position", "risk_category"],
        dropna=False
    )
    .agg(
        fault_occurrences=("diagnostic_code", "count"),
        episodes=("episode_id", "nunique"),
        average_risk_score=("risk_score", "mean")
    )
    .reset_index()
)

position_risk["average_risk_score"] = (
    position_risk["average_risk_score"].round(3)
)

print("\nFAULT POSITION BY EPISODE RISK")
print("-" * 70)

print(position_risk.to_string(index=False))


# ----------------------------------------------------------------------
# 7. BUILD ACTUAL FAULT-TO-FAULT PROGRESSION
# ----------------------------------------------------------------------

print("\nBUILDING ACTUAL FAULT-TO-FAULT PROGRESSION")
print("-" * 70)

sequence_sorted = sequence_df.sort_values(
    ["episode_id", "sequence_position"]
).copy()

# The next fault is the next sequence position within the same episode.
sequence_sorted["next_fault_code"] = (
    sequence_sorted
    .groupby("episode_id")["diagnostic_code"]
    .shift(-1)
)

sequence_sorted["next_position"] = (
    sequence_sorted
    .groupby("episode_id")["sequence_position"]
    .shift(-1)
)

# Only retain genuine consecutive positions.
progression_df = sequence_sorted[
    (
        sequence_sorted["next_fault_code"].notna()
    )
    &
    (
        sequence_sorted["next_position"]
        == sequence_sorted["sequence_position"] + 1
    )
].copy()

print(f"Valid fault-to-fault progressions : {len(progression_df):,}")


# ----------------------------------------------------------------------
# 8. PROGRESSION PATH ANALYSIS
# ----------------------------------------------------------------------

print("\nANALYSING FAULT PROGRESSION PATHS")
print("-" * 70)

progression_paths = (
    progression_df
    .groupby(
        ["diagnostic_code", "next_fault_code"],
        dropna=False
    )
    .agg(
        transition_count=("episode_id", "size"),
        episodes=("episode_id", "nunique"),
        average_risk_score=("risk_score", "mean"),
        high_risk_transitions=(
            "risk_category",
            lambda x: (x == "HIGH_RISK").sum()
        ),
        moderate_risk_transitions=(
            "risk_category",
            lambda x: (x == "MODERATE_RISK").sum()
        ),
        low_risk_transitions=(
            "risk_category",
            lambda x: (x == "LOW_RISK").sum()
        )
    )
    .reset_index()
)

if len(progression_paths) > 0:

    progression_paths["high_risk_share_percent"] = (
        progression_paths["high_risk_transitions"]
        / progression_paths["transition_count"]
        * 100
    )

    progression_paths["progression_risk_score"] = (
        progression_paths["average_risk_score"]
        *
        (
            progression_paths["high_risk_share_percent"]
            / 100
        )
        *
        np.log1p(progression_paths["transition_count"])
    )

    progression_paths = progression_paths.sort_values(
        "progression_risk_score",
        ascending=False
    )

print("\nTOP FAULT PROGRESSION PATHS")
print("-" * 70)

if len(progression_paths) > 0:
    print(
        progression_paths
        .head(30)
        .round(3)
        .to_string(index=False)
    )
else:
    print("No progression paths identified.")


# ----------------------------------------------------------------------
# 9. REPEATED FAULT LOOPS
# ----------------------------------------------------------------------

print("\nIDENTIFYING REPEATED FAULT LOOPS")
print("-" * 70)

fault_loops = progression_paths[
    progression_paths["diagnostic_code"]
    ==
    progression_paths["next_fault_code"]
].copy()

if len(fault_loops) > 0:

    fault_loops = fault_loops.sort_values(
        "progression_risk_score",
        ascending=False
    )

print("\nTOP REPEATED FAULT LOOPS")
print("-" * 70)

if len(fault_loops) > 0:
    print(
        fault_loops
        .head(30)
        .round(3)
        .to_string(index=False)
    )
else:
    print("No repeated fault loops identified.")


# ----------------------------------------------------------------------
# 10. HIGH-RISK PROGRESSION PATHS
# ----------------------------------------------------------------------

print("\nIDENTIFYING HIGH-RISK PROGRESSION PATHS")
print("-" * 70)

high_risk_paths = progression_paths[
    progression_paths["high_risk_transitions"] > 0
].copy()

high_risk_paths = high_risk_paths.sort_values(
    [
        "high_risk_share_percent",
        "transition_count",
        "average_risk_score"
    ],
    ascending=False
)

print("\nTOP HIGH-RISK PROGRESSION PATHS")
print("-" * 70)

if len(high_risk_paths) > 0:
    print(
        high_risk_paths
        .head(30)
        .round(3)
        .to_string(index=False)
    )
else:
    print("No high-risk progression paths identified.")


# ----------------------------------------------------------------------
# 11. HIGH-RISK ENTRY FAULTS
# ----------------------------------------------------------------------

print("\nIDENTIFYING HIGH-RISK ENTRY FAULTS")
print("-" * 70)

high_risk_sequences = sequence_df[
    sequence_df["risk_category"] == "HIGH_RISK"
].copy()

entry_faults = (
    high_risk_sequences[
        high_risk_sequences["sequence_position"] == 1
    ]
    .groupby("diagnostic_code")
    .agg(
        high_risk_episode_count=("episode_id", "nunique"),
        average_entry_position=("sequence_position", "mean")
    )
    .reset_index()
    .sort_values(
        "high_risk_episode_count",
        ascending=False
    )
)

print("\nHIGH-RISK EPISODE ENTRY FAULTS")
print("-" * 70)

if len(entry_faults) > 0:
    print(
        entry_faults
        .round(3)
        .to_string(index=False)
    )
else:
    print("No high-risk entry faults identified.")


# ----------------------------------------------------------------------
# 12. FAULTS LEADING INTO HIGH-RISK EPISODE POSITIONS
# ----------------------------------------------------------------------

print("\nANALYSING FAULTS LEADING INTO HIGH-RISK EPISODES")
print("-" * 70)

high_risk_progressions = progression_df[
    progression_df["risk_category"] == "HIGH_RISK"
].copy()

leading_faults = (
    high_risk_progressions
    .groupby("diagnostic_code")
    .agg(
        transitions_into_high_risk=("episode_id", "size"),
        episodes=("episode_id", "nunique"),
        average_risk_score=("risk_score", "mean")
    )
    .reset_index()
)

if len(leading_faults) > 0:

    next_fault_mode = (
        high_risk_progressions
        .groupby("diagnostic_code")["next_fault_code"]
        .agg(
            lambda x: x.value_counts().index[0]
            if len(x) > 0 else np.nan
        )
        .reset_index(name="most_common_next_fault")
    )

    leading_faults = leading_faults.merge(
        next_fault_mode,
        on="diagnostic_code",
        how="left"
    )

    leading_faults = leading_faults.sort_values(
        "transitions_into_high_risk",
        ascending=False
    )

print("\nFAULTS LEADING INTO HIGH-RISK EPISODES")
print("-" * 70)

if len(leading_faults) > 0:
    print(
        leading_faults
        .head(30)
        .round(3)
        .to_string(index=False)
    )
else:
    print("No high-risk leading faults identified.")


# ----------------------------------------------------------------------
# 13. FAULT ESCALATION WITHIN EPISODES
# ----------------------------------------------------------------------

print("\nCALCULATING FAULT DENSITY ESCALATION")
print("-" * 70)

# Instead of changing episode risk category, compare the first and
# second halves of each episode.

episode_progression = []

for episode_id, group in sequence_sorted.groupby("episode_id"):

    group = group.sort_values("sequence_position").copy()

    if len(group) < 4:
        continue

    midpoint = len(group) // 2

    first_half = group.iloc[:midpoint]
    second_half = group.iloc[midpoint:]

    first_faults = len(first_half)
    second_faults = len(second_half)

    first_unique = first_half["diagnostic_code"].nunique()
    second_unique = second_half["diagnostic_code"].nunique()

    risk_score = group["risk_score"].iloc[0]
    risk_category = group["risk_category"].iloc[0]

    escalation_ratio = (
        second_faults / first_faults
        if first_faults > 0
        else np.nan
    )

    episode_progression.append(
        {
            "episode_id": episode_id,
            "risk_category": risk_category,
            "risk_score": risk_score,
            "first_half_faults": first_faults,
            "second_half_faults": second_faults,
            "first_half_unique_faults": first_unique,
            "second_half_unique_faults": second_unique,
            "fault_count_change": second_faults - first_faults,
            "unique_fault_change": second_unique - first_unique,
            "escalation_ratio": escalation_ratio
        }
    )

episode_progression_df = pd.DataFrame(
    episode_progression
)

if len(episode_progression_df) > 0:

    episode_progression_df["fault_escalation"] = (
        episode_progression_df["second_half_faults"]
        >
        episode_progression_df["first_half_faults"]
    )

    escalation_events = episode_progression_df[
        episode_progression_df["fault_escalation"]
    ].copy()

else:

    escalation_events = pd.DataFrame()


print(
    f"Risk escalation observations : "
    f"{len(escalation_events):,}"
)


# ----------------------------------------------------------------------
# 14. TOP ESCALATING EPISODES
# ----------------------------------------------------------------------

print("\nTOP EPISODES WITH FAULT-DENSITY ESCALATION")
print("-" * 70)

if len(escalation_events) > 0:

    escalation_events = escalation_events.sort_values(
        [
            "escalation_ratio",
            "risk_score"
        ],
        ascending=False
    )

    print(
        escalation_events
        .head(30)
        .round(3)
        .to_string(index=False)
    )

else:

    print("No fault-density escalation episodes identified.")


# ----------------------------------------------------------------------
# 15. ESCALATION PATH SCORE
# ----------------------------------------------------------------------

print("\nCALCULATING ESCALATION PATH SCORE")
print("-" * 70)

escalation_paths = progression_paths.copy()

if len(escalation_paths) > 0:

    escalation_paths["loop_factor"] = np.where(
        escalation_paths["diagnostic_code"]
        ==
        escalation_paths["next_fault_code"],
        1.25,
        1.0
    )

    escalation_paths["escalation_path_score"] = (
        escalation_paths["progression_risk_score"]
        *
        escalation_paths["loop_factor"]
    )

    escalation_paths = escalation_paths.sort_values(
        "escalation_path_score",
        ascending=False
    )

print("\nTOP ESCALATION PATHS")
print("-" * 70)

if len(escalation_paths) > 0:
    print(
        escalation_paths
        .head(30)
        .round(3)
        .to_string(index=False)
    )
else:
    print("No escalation paths identified.")


# ----------------------------------------------------------------------
# 16. SUMMARY
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("FAULT PROGRESSION ANALYSIS SUMMARY")
print("=" * 70)

print(
    f"Episodes analysed       : {len(episode_df):,}"
)

print(
    f"Sequence records        : {len(sequence_df):,}"
)

print(
    f"Progression paths       : {len(progression_paths):,}"
)

print(
    f"Risk escalation events  : {len(escalation_events):,}"
)

print(
    f"High-risk episodes      : "
    f"{(episode_df['risk_category'] == 'HIGH_RISK').sum():,}"
)

print(
    f"Repeated fault loops    : {len(fault_loops):,}"
)

print(
    f"High-risk paths         : {len(high_risk_paths):,}"
)


# ----------------------------------------------------------------------
# 17. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

print("\nSAVING OUTPUT DATASETS")
print("-" * 70)

position_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_position_risk_analysis.csv"
)

progression_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_progression_paths.csv"
)

episode_escalation_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_escalation_paths.csv"
)

entry_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_high_risk_entry_faults.csv"
)

loops_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_loop_analysis.csv"
)

leading_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_faults_leading_to_high_risk.csv"
)

escalation_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_escalation_path_analysis.csv"
)


position_risk.to_csv(
    position_file,
    index=False
)

progression_paths.to_csv(
    progression_file,
    index=False
)

episode_progression_df.to_csv(
    episode_escalation_file,
    index=False
)

entry_faults.to_csv(
    entry_file,
    index=False
)

fault_loops.to_csv(
    loops_file,
    index=False
)

leading_faults.to_csv(
    leading_file,
    index=False
)

escalation_paths.to_csv(
    escalation_file,
    index=False
)


print(
    f"Position risk        : {position_file}"
)

print(
    f"Progression paths    : {progression_file}"
)

print(
    f"Episode escalation   : {episode_escalation_file}"
)

print(
    f"High-risk entry      : {entry_file}"
)

print(
    f"Fault loops          : {loops_file}"
)

print(
    f"Leading faults       : {leading_file}"
)

print(
    f"Escalation paths     : {escalation_file}"
)


print("\n" + "=" * 70)
print("FAULT PROGRESSION & ESCALATION ANALYSIS COMPLETE")
print("=" * 70)
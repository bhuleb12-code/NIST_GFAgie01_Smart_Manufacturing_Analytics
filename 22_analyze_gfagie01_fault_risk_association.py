import os
import pandas as pd
import numpy as np


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT RISK ASSOCIATION ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
ANALYSIS_DIR = os.path.join(BASE_DIR, "03_Analysis_Data")


episode_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_operational_impact.csv"
)

sequence_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_sequence_analysis.csv"
)

transition_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_transition_analysis.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print()
print("LOADING ANALYTICAL DATA")
print("-" * 70)

episodes = pd.read_csv(episode_file)
sequences = pd.read_csv(sequence_file)
transitions = pd.read_csv(transition_file)

print(f"Episode records    : {len(episodes):,}")
print(f"Sequence records   : {len(sequences):,}")
print(f"Transition records : {len(transitions):,}")


# ----------------------------------------------------------------------
# 3. PREPARE EPISODE RISK CLASSIFICATION
# ----------------------------------------------------------------------

print()
print("BUILDING ROBUST EPISODE RISK CLASSIFICATION")
print("-" * 70)

episodes["fault_count"] = pd.to_numeric(
    episodes["fault_count"],
    errors="coerce"
)

episodes["unique_fault_codes"] = pd.to_numeric(
    episodes["unique_fault_codes"],
    errors="coerce"
)

episodes["episode_duration_minutes"] = pd.to_numeric(
    episodes["episode_duration_minutes"],
    errors="coerce"
)

episodes["faults_per_hour"] = pd.to_numeric(
    episodes["faults_per_hour"],
    errors="coerce"
)


# ----------------------------------------------------------------------
# 4. NORMALIZED RISK COMPONENTS
# ----------------------------------------------------------------------

# Fault burden
episodes["fault_burden_score"] = (
    episodes["fault_count"].rank(pct=True) * 100
)

# Fault diversity
episodes["fault_diversity_score"] = (
    episodes["unique_fault_codes"].rank(pct=True) * 100
)

# Duration
episodes["duration_score"] = (
    episodes["episode_duration_minutes"].rank(pct=True) * 100
)

# Intensity is retained but capped through percentile ranking.
episodes["intensity_score"] = (
    episodes["faults_per_hour"].rank(pct=True) * 100
)


# ----------------------------------------------------------------------
# 5. ROBUST COMPOSITE RISK SCORE
# ----------------------------------------------------------------------

episodes["risk_score"] = (
    episodes["fault_burden_score"] * 0.40
    + episodes["fault_diversity_score"] * 0.25
    + episodes["duration_score"] * 0.20
    + episodes["intensity_score"] * 0.15
)


# ----------------------------------------------------------------------
# 6. RISK CATEGORIES
# ----------------------------------------------------------------------

episodes["risk_category"] = pd.cut(
    episodes["risk_score"],
    bins=[-np.inf, 40, 70, np.inf],
    labels=[
        "LOW_RISK",
        "MODERATE_RISK",
        "HIGH_RISK"
    ]
)


print()
print("ROBUST EPISODE RISK PROFILE")
print("-" * 70)

risk_profile = (
    episodes
    .groupby("risk_category", observed=False)
    .agg(
        episode_count=("episode_id", "count"),
        total_faults=("fault_count", "sum"),
        average_faults=("fault_count", "mean"),
        average_unique_fault_codes=("unique_fault_codes", "mean"),
        average_duration_minutes=(
            "episode_duration_minutes",
            "mean"
        ),
        average_risk_score=("risk_score", "mean")
    )
    .reset_index()
)

risk_profile["episode_share_percent"] = (
    risk_profile["episode_count"]
    / len(episodes)
    * 100
)

risk_profile["fault_share_percent"] = (
    risk_profile["total_faults"]
    / episodes["fault_count"].sum()
    * 100
)

print(risk_profile.to_string(index=False))


# ----------------------------------------------------------------------
# 7. IDENTIFY HIGH-RISK EPISODES
# ----------------------------------------------------------------------

print()
print("TOP HIGH-RISK EPISODES")
print("-" * 70)

top_episodes = (
    episodes
    .sort_values("risk_score", ascending=False)
    .head(20)
)

display_columns = [
    "episode_id",
    "episode_start",
    "episode_end",
    "fault_count",
    "unique_fault_codes",
    "episode_duration_minutes",
    "faults_per_hour",
    "first_fault_code",
    "dominant_fault_code",
    "risk_score",
    "risk_category"
]

print(
    top_episodes[display_columns]
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 8. MAP FAULT CODES TO EPISODES
# ----------------------------------------------------------------------

print()
print("ANALYSING FAULT-CODE ASSOCIATION WITH EPISODE RISK")
print("-" * 70)

episode_risk_map = episodes[
    [
        "episode_id",
        "risk_score",
        "risk_category"
    ]
].copy()

sequence_risk = sequences.merge(
    episode_risk_map,
    on="episode_id",
    how="left"
)


# ----------------------------------------------------------------------
# 9. FAULT CODE ASSOCIATION
# ----------------------------------------------------------------------

fault_code_association = (
    sequence_risk
    .groupby("diagnostic_code")
    .agg(
        fault_occurrences=("diagnostic_code", "size"),
        episodes=("episode_id", "nunique"),
        average_risk_score=("risk_score", "mean"),
        high_risk_occurrences=(
            "risk_category",
            lambda x: (x == "HIGH_RISK").sum()
        ),
        moderate_risk_occurrences=(
            "risk_category",
            lambda x: (x == "MODERATE_RISK").sum()
        ),
        low_risk_occurrences=(
            "risk_category",
            lambda x: (x == "LOW_RISK").sum()
        )
    )
    .reset_index()
)


fault_code_association["high_risk_share_percent"] = (
    fault_code_association["high_risk_occurrences"]
    / fault_code_association["fault_occurrences"]
    * 100
)


fault_code_association["risk_association_score"] = (
    fault_code_association["average_risk_score"]
    * np.log1p(fault_code_association["episodes"])
)


fault_code_association = (
    fault_code_association
    .sort_values(
        "risk_association_score",
        ascending=False
    )
)


print()
print("TOP FAULT CODES BY RISK ASSOCIATION")
print("-" * 70)

print(
    fault_code_association.head(30)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 10. FIRST-FAULT RISK ASSOCIATION
# ----------------------------------------------------------------------

print()
print("FIRST FAULT CODES ASSOCIATED WITH HIGH-RISK EPISODES")
print("-" * 70)

first_fault_risk = (
    episodes
    .groupby("first_fault_code")
    .agg(
        episode_count=("episode_id", "count"),
        total_faults=("fault_count", "sum"),
        average_faults=("fault_count", "mean"),
        average_duration_minutes=(
            "episode_duration_minutes",
            "mean"
        ),
        average_risk_score=("risk_score", "mean"),
        high_risk_episodes=(
            "risk_category",
            lambda x: (x == "HIGH_RISK").sum()
        )
    )
    .reset_index()
)

first_fault_risk["high_risk_share_percent"] = (
    first_fault_risk["high_risk_episodes"]
    / first_fault_risk["episode_count"]
    * 100
)

first_fault_risk = (
    first_fault_risk
    .sort_values(
        ["high_risk_episodes", "average_risk_score"],
        ascending=False
    )
)

print(
    first_fault_risk.head(30)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 11. TRANSITION RISK ASSOCIATION
# ----------------------------------------------------------------------

print()
print("ANALYSING TRANSITIONS ASSOCIATED WITH HIGH-RISK EPISODES")
print("-" * 70)


transition_sequence = sequence_risk.copy()

transition_sequence["next_fault_code"] = (
    transition_sequence
    .groupby("episode_id")["diagnostic_code"]
    .shift(-1)
)

transition_sequence = transition_sequence[
    transition_sequence["next_fault_code"].notna()
].copy()


transition_risk = (
    transition_sequence
    .groupby(
        [
            "diagnostic_code",
            "next_fault_code"
        ]
    )
    .agg(
        transition_count=("episode_id", "size"),
        episodes=("episode_id", "nunique"),
        average_risk_score=("risk_score", "mean"),
        high_risk_transitions=(
            "risk_category",
            lambda x: (x == "HIGH_RISK").sum()
        )
    )
    .reset_index()
)


transition_risk["high_risk_share_percent"] = (
    transition_risk["high_risk_transitions"]
    / transition_risk["transition_count"]
    * 100
)


transition_risk["transition_risk_score"] = (
    transition_risk["average_risk_score"]
    * (
        transition_risk["high_risk_share_percent"]
        / 100
    )
    * np.log1p(transition_risk["transition_count"])
)


transition_risk = (
    transition_risk
    .sort_values(
        "transition_risk_score",
        ascending=False
    )
)


print()
print("TOP TRANSITIONS ASSOCIATED WITH HIGH-RISK EPISODES")
print("-" * 70)

print(
    transition_risk.head(30)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 12. EARLY-WARNING CANDIDATES
# ----------------------------------------------------------------------

print()
print("EARLY-WARNING CANDIDATE FAULT CODES")
print("-" * 70)


early_warning = first_fault_risk[
    (
        first_fault_risk["episode_count"] >= 3
    )
].copy()


early_warning["early_warning_score"] = (
    early_warning["high_risk_share_percent"]
    * np.log1p(early_warning["episode_count"])
)


early_warning = (
    early_warning
    .sort_values(
        "early_warning_score",
        ascending=False
    )
)


print(
    early_warning.head(25)
    .to_string(index=False)
)


# ----------------------------------------------------------------------
# 13. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)


risk_profile_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_risk_reclassified.csv"
)

fault_association_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_code_impact_association.csv"
)

transition_association_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_transition_impact_association.csv"
)

early_warning_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_risk_association.csv"
)


episodes.to_csv(
    risk_profile_file,
    index=False
)

fault_code_association.to_csv(
    fault_association_file,
    index=False
)

transition_risk.to_csv(
    transition_association_file,
    index=False
)

early_warning.to_csv(
    early_warning_file,
    index=False
)


print(f"Episode risk       : {risk_profile_file}")
print(f"Fault association  : {fault_association_file}")
print(f"Transition impact  : {transition_association_file}")
print(f"Risk association   : {early_warning_file}")


print()
print("=" * 70)
print("FAULT RISK ASSOCIATION ANALYSIS COMPLETE")
print("=" * 70)
import os
import pandas as pd
import numpy as np

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT EPISODE OPERATIONAL IMPACT ANALYSIS")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. FILE PATHS
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

EPISODE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_episode_analysis.csv"
)

ESCALATION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_escalation_risk.csv"
)

SEQUENCE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_sequence_analysis.csv"
)

OUTPUT_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_operational_impact.csv"
)

PROFILE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_episode_impact_profile.csv"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print()
print("LOADING FAULT EPISODE DATA")
print("-" * 70)

episodes = pd.read_csv(EPISODE_FILE)

print(f"Episode records : {len(episodes):,}")

print()
print("LOADING ESCALATION DATA")
print("-" * 70)

escalation = pd.read_csv(ESCALATION_FILE)

print(f"Escalation records : {len(escalation):,}")

print()
print("LOADING FAULT SEQUENCE DATA")
print("-" * 70)

sequence = pd.read_csv(SEQUENCE_FILE)

print(f"Sequence records : {len(sequence):,}")


# ----------------------------------------------------------------------
# 3. PREPARE EPISODE DATA
# ----------------------------------------------------------------------

print()
print("PREPARING EPISODE METRICS")
print("-" * 70)

episodes["episode_start"] = pd.to_datetime(
    episodes["episode_start"],
    errors="coerce"
)

episodes["episode_end"] = pd.to_datetime(
    episodes["episode_end"],
    errors="coerce"
)

episodes["fault_count"] = pd.to_numeric(
    episodes["fault_count"],
    errors="coerce"
).fillna(0)

episodes["unique_fault_codes"] = pd.to_numeric(
    episodes["unique_fault_codes"],
    errors="coerce"
).fillna(0)

episodes["episode_duration_minutes"] = pd.to_numeric(
    episodes["episode_duration_minutes"],
    errors="coerce"
).fillna(0)


# ----------------------------------------------------------------------
# 4. IDENTIFY FIRST AND DOMINANT FAULT CODES
# ----------------------------------------------------------------------

print()
print("IDENTIFYING EPISODE FAULT CHARACTERISTICS")
print("-" * 70)

sequence["event_timestamp"] = pd.to_datetime(
    sequence["event_timestamp"],
    errors="coerce"
)

sequence["episode_id"] = pd.to_numeric(
    sequence["episode_id"],
    errors="coerce"
)

sequence["sequence_position"] = pd.to_numeric(
    sequence["sequence_position"],
    errors="coerce"
)

sequence = sequence.sort_values(
    ["episode_id", "sequence_position"]
)


# First fault code in each episode

first_fault = (
    sequence
    .dropna(subset=["episode_id"])
    .sort_values(["episode_id", "sequence_position"])
    .groupby("episode_id", as_index=False)
    .first()
)

first_fault = first_fault[
    ["episode_id", "diagnostic_code"]
].rename(
    columns={
        "diagnostic_code": "first_fault_code"
    }
)


# Dominant fault code in each episode

fault_counts = (
    sequence
    .dropna(subset=["episode_id", "diagnostic_code"])
    .groupby(
        ["episode_id", "diagnostic_code"]
    )
    .size()
    .reset_index(
        name="code_occurrences"
    )
)

dominant_fault = (
    fault_counts
    .sort_values(
        ["episode_id", "code_occurrences"],
        ascending=[True, False]
    )
    .drop_duplicates("episode_id")
)

dominant_fault = dominant_fault[
    [
        "episode_id",
        "diagnostic_code",
        "code_occurrences"
    ]
].rename(
    columns={
        "diagnostic_code": "dominant_fault_code",
        "code_occurrences": "dominant_fault_occurrences"
    }
)


# ----------------------------------------------------------------------
# 5. MERGE EPISODE CHARACTERISTICS
# ----------------------------------------------------------------------

episodes = episodes.merge(
    first_fault,
    on="episode_id",
    how="left"
)

episodes = episodes.merge(
    dominant_fault,
    on="episode_id",
    how="left"
)

episodes["dominant_fault_share_percent"] = np.where(
    episodes["fault_count"] > 0,
    (
        episodes["dominant_fault_occurrences"]
        / episodes["fault_count"]
        * 100
    ),
    0
)


# ----------------------------------------------------------------------
# 6. CALCULATE FAULT DENSITY
# ----------------------------------------------------------------------

episodes["faults_per_minute"] = np.where(
    episodes["episode_duration_minutes"] > 0,
    (
        episodes["fault_count"]
        / episodes["episode_duration_minutes"]
    ),
    episodes["fault_count"]
)

episodes["faults_per_hour"] = (
    episodes["faults_per_minute"] * 60
)


# ----------------------------------------------------------------------
# 7. CLASSIFY EPISODE IMPACT
# ----------------------------------------------------------------------

print()
print("CLASSIFYING OPERATIONAL IMPACT")
print("-" * 70)


def classify_impact(row):

    faults = row["fault_count"]
    codes = row["unique_fault_codes"]
    duration = row["episode_duration_minutes"]
    density = row["faults_per_hour"]

    # Critical episode
    if (
        faults >= 100
        or codes >= 9
        or density >= 100
    ):
        return "CRITICAL_IMPACT"

    # High impact
    elif (
        faults >= 30
        or codes >= 5
        or duration >= 60
        or density >= 30
    ):
        return "HIGH_IMPACT"

    # Moderate impact
    elif (
        faults >= 10
        or codes >= 3
        or duration >= 20
        or density >= 10
    ):
        return "MODERATE_IMPACT"

    # Low impact
    else:
        return "LOW_IMPACT"


episodes["impact_category"] = episodes.apply(
    classify_impact,
    axis=1
)


# ----------------------------------------------------------------------
# 8. IMPACT SCORE
# ----------------------------------------------------------------------

episodes["impact_score"] = (
    episodes["fault_count"] * 1.0
    + episodes["unique_fault_codes"] * 5.0
    + episodes["episode_duration_minutes"] * 0.25
    + episodes["faults_per_hour"] * 0.5
)

episodes["impact_score"] = episodes[
    "impact_score"
].round(2)


# ----------------------------------------------------------------------
# 9. RANK EPISODES
# ----------------------------------------------------------------------

episodes = episodes.sort_values(
    "impact_score",
    ascending=False
).reset_index(drop=True)

episodes["impact_rank"] = (
    episodes.index + 1
)


# ----------------------------------------------------------------------
# 10. IMPACT PROFILE
# ----------------------------------------------------------------------

print()
print("EPISODE IMPACT PROFILE")
print("-" * 70)

impact_profile = (
    episodes
    .groupby("impact_category")
    .agg(
        episode_count=("episode_id", "count"),
        total_faults=("fault_count", "sum"),
        average_faults=("fault_count", "mean"),
        average_unique_fault_codes=(
            "unique_fault_codes",
            "mean"
        ),
        average_duration_minutes=(
            "episode_duration_minutes",
            "mean"
        ),
        average_faults_per_hour=(
            "faults_per_hour",
            "mean"
        ),
        maximum_fault_count=(
            "fault_count",
            "max"
        ),
        maximum_duration_minutes=(
            "episode_duration_minutes",
            "max"
        )
    )
    .reset_index()
)


impact_profile["episode_share_percent"] = (
    impact_profile["episode_count"]
    / len(episodes)
    * 100
)

impact_profile["fault_share_percent"] = (
    impact_profile["total_faults"]
    / episodes["fault_count"].sum()
    * 100
)

impact_profile = impact_profile.sort_values(
    "episode_count",
    ascending=False
)


print(
    impact_profile.to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 11. TOP OPERATIONAL IMPACT EPISODES
# ----------------------------------------------------------------------

print()
print("TOP OPERATIONAL IMPACT EPISODES")
print("-" * 70)

top_columns = [
    "episode_id",
    "episode_start",
    "episode_end",
    "fault_count",
    "unique_fault_codes",
    "episode_duration_minutes",
    "faults_per_hour",
    "first_fault_code",
    "dominant_fault_code",
    "dominant_fault_occurrences",
    "dominant_fault_share_percent",
    "impact_category",
    "impact_score",
    "impact_rank"
]

print(
    episodes[
        top_columns
    ].head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 12. CRITICAL EPISODES
# ----------------------------------------------------------------------

print()
print("CRITICAL IMPACT EPISODES")
print("-" * 70)

critical = episodes[
    episodes["impact_category"]
    == "CRITICAL_IMPACT"
]

print(
    critical[
        top_columns
    ].to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 13. FIRST FAULT ANALYSIS
# ----------------------------------------------------------------------

print()
print("FIRST FAULT CODES IN HIGH-IMPACT EPISODES")
print("-" * 70)

high_critical = episodes[
    episodes["impact_category"].isin(
        [
            "HIGH_IMPACT",
            "CRITICAL_IMPACT"
        ]
    )
]

first_fault_profile = (
    high_critical
    .groupby("first_fault_code")
    .agg(
        episode_count=("episode_id", "count"),
        total_faults=("fault_count", "sum"),
        average_faults=("fault_count", "mean"),
        average_duration_minutes=(
            "episode_duration_minutes",
            "mean"
        )
    )
    .reset_index()
    .sort_values(
        "total_faults",
        ascending=False
    )
)

print(
    first_fault_profile.head(20).to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 14. KEY FINDINGS
# ----------------------------------------------------------------------

total_episodes = len(episodes)

total_faults = episodes[
    "fault_count"
].sum()

critical_count = (
    episodes["impact_category"]
    == "CRITICAL_IMPACT"
).sum()

high_count = (
    episodes["impact_category"]
    == "HIGH_IMPACT"
).sum()

moderate_count = (
    episodes["impact_category"]
    == "MODERATE_IMPACT"
).sum()

low_count = (
    episodes["impact_category"]
    == "LOW_IMPACT"
).sum()

highest_episode = episodes.iloc[0]

most_common_impact = (
    episodes["impact_category"]
    .value_counts()
    .idxmax()
)


print()
print("KEY FINDINGS")
print("-" * 70)

print(
    f"1. Total fault episodes : "
    f"{total_episodes:,}"
)

print(
    f"2. Total fault events : "
    f"{total_faults:,}"
)

print(
    f"3. Critical impact episodes : "
    f"{critical_count:,}"
)

print(
    f"4. High impact episodes : "
    f"{high_count:,}"
)

print(
    f"5. Moderate impact episodes : "
    f"{moderate_count:,}"
)

print(
    f"6. Low impact episodes : "
    f"{low_count:,}"
)

print(
    f"7. Most common impact category : "
    f"{most_common_impact}"
)

print(
    f"8. Highest impact episode : "
    f"{int(highest_episode['episode_id'])}"
)

print(
    f"9. Faults in highest impact episode : "
    f"{int(highest_episode['fault_count'])}"
)

print(
    f"10. Unique fault codes in highest impact episode : "
    f"{int(highest_episode['unique_fault_codes'])}"
)

print(
    f"11. Duration of highest impact episode : "
    f"{highest_episode['episode_duration_minutes']:.2f} minutes"
)


# ----------------------------------------------------------------------
# 15. SAVE DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)

episodes.to_csv(
    OUTPUT_FILE,
    index=False
)

impact_profile.to_csv(
    PROFILE_FILE,
    index=False
)

print(
    f"Episode impact : {OUTPUT_FILE}"
)

print(
    f"Impact profile : {PROFILE_FILE}"
)

print()
print("=" * 70)
print("FAULT EPISODE IMPACT ANALYSIS COMPLETE")
print("=" * 70)
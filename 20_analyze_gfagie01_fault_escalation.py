import pandas as pd
from pathlib import Path

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT ESCALATION & SEQUENCE RISK ANALYSIS")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

DATA_DIR = BASE_DIR / "03_Analysis_Data"

sequence_file = DATA_DIR / "GFAgie01_fault_sequence_analysis.csv"
transition_file = DATA_DIR / "GFAgie01_fault_transition_analysis.csv"
episode_file = DATA_DIR / "GFAgie01_fault_episode_analysis.csv"

# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print()
print("LOADING FAULT SEQUENCE DATA")
print("-" * 70)

sequence = pd.read_csv(sequence_file)
transitions = pd.read_csv(transition_file)
episodes = pd.read_csv(episode_file)

print(f"Sequence records : {len(sequence):,}")
print(f"Transition records : {len(transitions):,}")
print(f"Episode records : {len(episodes):,}")

# ----------------------------------------------------------------------
# 3. INSPECT COLUMNS
# ----------------------------------------------------------------------

print()
print("AVAILABLE COLUMNS")
print("-" * 70)

print("Sequence:")
print(", ".join(sequence.columns))

print()
print("Transitions:")
print(", ".join(transitions.columns))

print()
print("Episodes:")
print(", ".join(episodes.columns))

# ----------------------------------------------------------------------
# 4. EPISODE ESCALATION PROFILE
# ----------------------------------------------------------------------

print()
print("EPISODE ESCALATION PROFILE")
print("-" * 70)

if "unique_fault_codes" in episodes.columns:

    escalation = (
        episodes
        .groupby("unique_fault_codes")
        .agg(
            episode_count=("episode_id", "count"),
            total_faults=("fault_count", "sum"),
            average_faults_per_episode=("fault_count", "mean"),
            average_duration_minutes=(
                "episode_duration_minutes",
                "mean"
            )
        )
        .reset_index()
        .sort_values("episode_count", ascending=False)
    )

    print(escalation.to_string(index=False))

# ----------------------------------------------------------------------
# 5. MULTI-CODE VS SINGLE-CODE EPISODES
# ----------------------------------------------------------------------

print()
print("SINGLE-CODE VS MULTI-CODE EPISODES")
print("-" * 70)

if "unique_fault_codes" in episodes.columns:

    single_code = (
        episodes["unique_fault_codes"] == 1
    ).sum()

    multi_code = (
        episodes["unique_fault_codes"] > 1
    ).sum()

    total = len(episodes)

    print(f"Single-code episodes : {single_code:,}")
    print(f"Multi-code episodes  : {multi_code:,}")

    if total > 0:
        print(
            f"Multi-code share     : "
            f"{multi_code / total * 100:.2f}%"
        )

# ----------------------------------------------------------------------
# 6. LARGEST MULTI-CODE EPISODES
# ----------------------------------------------------------------------

print()
print("LARGEST MULTI-CODE EPISODES")
print("-" * 70)

if "unique_fault_codes" in episodes.columns:

    largest_multi = (
        episodes[
            episodes["unique_fault_codes"] > 1
        ]
        .sort_values(
            ["fault_count", "unique_fault_codes"],
            ascending=False
        )
        .head(20)
    )

    display_columns = [
        "episode_id",
        "episode_start",
        "episode_end",
        "fault_count",
        "unique_fault_codes",
        "episode_duration_minutes",
        "episode_type"
    ]

    available_columns = [
        c for c in display_columns
        if c in largest_multi.columns
    ]

    print(
        largest_multi[
            available_columns
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 7. TRANSITION RISK
# ----------------------------------------------------------------------

print()
print("HIGH-PROBABILITY FAULT TRANSITIONS")
print("-" * 70)

required_transition_columns = [
    "previous_fault_code",
    "diagnostic_code",
    "transition_count",
    "transition_probability_percent"
]

if all(
    c in transitions.columns
    for c in required_transition_columns
):

    high_probability = (
        transitions[
            transitions["previous_fault_code"]
            != transitions["diagnostic_code"]
        ]
        .sort_values(
            [
                "transition_probability_percent",
                "transition_count"
            ],
            ascending=False
        )
        .head(25)
    )

    print(
        high_probability[
            required_transition_columns
        ].to_string(index=False)
    )

# ----------------------------------------------------------------------
# 8. MOST COMMON ESCALATION TARGETS
# ----------------------------------------------------------------------

print()
print("MOST COMMON ESCALATION TARGETS")
print("-" * 70)

if "diagnostic_code" in transitions.columns:

    escalation_targets = (
        transitions[
            transitions["previous_fault_code"]
            != transitions["diagnostic_code"]
        ]
        .groupby("diagnostic_code")
        .agg(
            incoming_transitions=("transition_count", "sum"),
            source_fault_codes=(
                "previous_fault_code",
                "nunique"
            )
        )
        .reset_index()
        .sort_values(
            "incoming_transitions",
            ascending=False
        )
        .head(25)
    )

    print(
        escalation_targets.to_string(index=False)
    )

# ----------------------------------------------------------------------
# 9. MOST COMMON ESCALATION SOURCES
# ----------------------------------------------------------------------

print()
print("MOST COMMON ESCALATION SOURCES")
print("-" * 70)

if "previous_fault_code" in transitions.columns:

    escalation_sources = (
        transitions[
            transitions["previous_fault_code"]
            != transitions["diagnostic_code"]
        ]
        .groupby("previous_fault_code")
        .agg(
            outgoing_transitions=("transition_count", "sum"),
            destination_fault_codes=(
                "diagnostic_code",
                "nunique"
            )
        )
        .reset_index()
        .sort_values(
            "outgoing_transitions",
            ascending=False
        )
        .head(25)
    )

    print(
        escalation_sources.to_string(index=False)
    )

# ----------------------------------------------------------------------
# 10. 81000046 ESCALATION PROFILE
# ----------------------------------------------------------------------

print()
print("81000046 ESCALATION PROFILE")
print("-" * 70)

if "previous_fault_code" in transitions.columns:

    code_81000046 = transitions[
        transitions["previous_fault_code"] == "81000046"
    ].copy()

    if not code_81000046.empty:

        code_81000046 = (
            code_81000046
            .sort_values(
                "transition_count",
                ascending=False
            )
        )

        columns = [
            "previous_fault_code",
            "diagnostic_code",
            "transition_count",
            "transition_probability_percent"
        ]

        available = [
            c for c in columns
            if c in code_81000046.columns
        ]

        print(
            code_81000046[
                available
            ].head(20).to_string(index=False)
        )

# ----------------------------------------------------------------------
# 11. EPISODE DURATION RISK
# ----------------------------------------------------------------------

print()
print("EPISODE DURATION PROFILE")
print("-" * 70)

if "episode_duration_minutes" in episodes.columns:

    duration_profile = pd.DataFrame({
        "metric": [
            "Minimum duration",
            "Median duration",
            "Mean duration",
            "Maximum duration"
        ],
        "minutes": [
            episodes["episode_duration_minutes"].min(),
            episodes["episode_duration_minutes"].median(),
            episodes["episode_duration_minutes"].mean(),
            episodes["episode_duration_minutes"].max()
        ]
    })

    print(
        duration_profile.to_string(index=False)
    )

# ----------------------------------------------------------------------
# 12. ESCALATION RISK CATEGORIES
# ----------------------------------------------------------------------

print()
print("ESCALATION RISK PROFILE")
print("-" * 70)

if "unique_fault_codes" in episodes.columns:

    risk_profile = episodes.copy()

    def classify_risk(row):

        codes = row["unique_fault_codes"]
        faults = row["fault_count"]
        duration = row["episode_duration_minutes"]

        if codes >= 5 or faults >= 50:
            return "HIGH_ESCALATION"

        if codes >= 3 or faults >= 20:
            return "MODERATE_ESCALATION"

        return "LOW_ESCALATION"

    risk_profile["escalation_risk"] = (
        risk_profile.apply(
            classify_risk,
            axis=1
        )
    )

    risk_summary = (
        risk_profile
        .groupby("escalation_risk")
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
            "episode_count",
            ascending=False
        )
    )

    print(
        risk_summary.to_string(index=False)
    )

# ----------------------------------------------------------------------
# 13. KEY FINDINGS
# ----------------------------------------------------------------------

print()
print("KEY FINDINGS")
print("-" * 70)

total_episodes = len(episodes)

if "unique_fault_codes" in episodes.columns:

    multi_code_count = (
        episodes["unique_fault_codes"] > 1
    ).sum()

    print(
        f"1. Total fault episodes : "
        f"{total_episodes:,}"
    )

    print(
        f"2. Multi-code episodes : "
        f"{multi_code_count:,}"
    )

    if total_episodes > 0:
        print(
            f"3. Multi-code episode share : "
            f"{multi_code_count / total_episodes * 100:.2f}%"
        )

if (
    "transition_count" in transitions.columns
    and not transitions.empty
):

    non_repeat = transitions[
        transitions["previous_fault_code"]
        != transitions["diagnostic_code"]
    ]

    if not non_repeat.empty:

        top_transition = (
            non_repeat
            .sort_values(
                "transition_count",
                ascending=False
            )
            .iloc[0]
        )

        print(
            f"4. Most common cross-code transition : "
            f"{top_transition['previous_fault_code']} "
            f"-> "
            f"{top_transition['diagnostic_code']}"
        )

        print(
            f"5. Transition occurrences : "
            f"{int(top_transition['transition_count']):,}"
        )

        print(
            f"6. Transition probability : "
            f"{top_transition['transition_probability_percent']:.2f}%"
        )

if (
    "unique_fault_codes" in episodes.columns
    and "fault_count" in episodes.columns
):

    largest = episodes.sort_values(
        "fault_count",
        ascending=False
    ).iloc[0]

    print(
        f"7. Largest fault episode : "
        f"{int(largest['fault_count']):,} faults"
    )

    print(
        f"8. Unique fault codes in largest episode : "
        f"{int(largest['unique_fault_codes'])}"
    )

# ----------------------------------------------------------------------
# 14. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)

escalation_output = (
    DATA_DIR /
    "GFAgie01_fault_escalation_profile.csv"
)

transition_output = (
    DATA_DIR /
    "GFAgie01_high_risk_fault_transitions.csv"
)

risk_output = (
    DATA_DIR /
    "GFAgie01_episode_escalation_risk.csv"
)

if "escalation" in locals():
    escalation.to_csv(
        escalation_output,
        index=False
    )

if "high_probability" in locals():
    high_probability.to_csv(
        transition_output,
        index=False
    )

if "risk_profile" in locals():
    risk_profile.to_csv(
        risk_output,
        index=False
    )

print(f"Escalation profile : {escalation_output}")
print(f"High-risk transitions : {transition_output}")
print(f"Episode risk : {risk_output}")

print()
print("=" * 70)
print("FAULT ESCALATION ANALYSIS COMPLETE")
print("=" * 70)
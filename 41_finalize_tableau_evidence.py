import os
import pandas as pd

# ================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 FINAL EVIDENCE EXPORT & VERIFICATION
# STEP 41
# ================================================================

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

ANALYSIS_DIR = os.path.join(BASE_DIR, "03_Analysis_Data")
FINAL_DIR = os.path.join(BASE_DIR, "04_Final_Datasets")

os.makedirs(FINAL_DIR, exist_ok=True)

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FINAL EVIDENCE EXPORT & VERIFICATION")
print("=" * 70)


# ================================================================
# HELPER
# ================================================================

def load_csv(filename):
    path = os.path.join(ANALYSIS_DIR, filename)

    if not os.path.exists(path):
        print(f"WARNING: Missing file: {filename}")
        return None

    df = pd.read_csv(path)

    print(f"Loaded: {filename} | {len(df):,} rows | {len(df.columns)} columns")

    return df


# ================================================================
# 1. FINAL AVAILABILITY EPISODES
# ================================================================

print("\n" + "=" * 70)
print("1. FINAL AVAILABILITY EPISODES")
print("=" * 70)

episodes = load_csv("GFAgie01_availability_episodes.csv")

if episodes is None:
    raise FileNotFoundError(
        "GFAgie01_availability_episodes.csv could not be found."
    )


# ------------------------------------------------
# Verify expected source columns
# ------------------------------------------------

required_columns = [
    "availability_episode_id",
    "loss_event_id",
    "recovery_event_id",
    "loss_timestamp",
    "recovery_timestamp",
    "loss_state",
    "recovery_state",
    "unavailable_duration_seconds",
    "unavailable_duration_minutes",
    "unavailable_duration_hours",
    "episode_status",
    "duration_category"
]

missing = [c for c in required_columns if c not in episodes.columns]

if missing:
    raise ValueError(
        f"Required availability columns are missing: {missing}"
    )


# ------------------------------------------------
# Convert timestamps
# ------------------------------------------------

episodes["loss_timestamp"] = pd.to_datetime(
    episodes["loss_timestamp"],
    errors="coerce"
)

episodes["recovery_timestamp"] = pd.to_datetime(
    episodes["recovery_timestamp"],
    errors="coerce"
)


# ------------------------------------------------
# Remove invalid records
# ------------------------------------------------

episodes = episodes.dropna(
    subset=["loss_timestamp", "recovery_timestamp"]
).copy()


# ------------------------------------------------
# Select the long availability episodes
#
# The final analytical evidence established:
# 16 long episodes
# Minimum duration = 24.37 hours
#
# Therefore use >= 24 hours.
# ------------------------------------------------

long_episodes = episodes[
    episodes["unavailable_duration_hours"] >= 24
].copy()


# ------------------------------------------------
# Sort chronologically
# ------------------------------------------------

long_episodes = long_episodes.sort_values(
    "loss_timestamp"
).reset_index(drop=True)


# ------------------------------------------------
# Add final analytical identifiers
# ------------------------------------------------

long_episodes.insert(
    0,
    "final_episode_id",
    range(1, len(long_episodes) + 1)
)


long_episodes["duration_days"] = (
    long_episodes["unavailable_duration_hours"] / 24
)


# ------------------------------------------------
# Keep clean Tableau-facing columns
# ------------------------------------------------

final_availability = long_episodes[
    [
        "final_episode_id",
        "availability_episode_id",
        "loss_event_id",
        "recovery_event_id",
        "loss_timestamp",
        "recovery_timestamp",
        "loss_state",
        "recovery_state",
        "unavailable_duration_seconds",
        "unavailable_duration_minutes",
        "unavailable_duration_hours",
        "duration_days",
        "episode_status",
        "duration_category"
    ]
].copy()


# ------------------------------------------------
# Save
# ------------------------------------------------

availability_output = os.path.join(
    FINAL_DIR,
    "01_Final_Availability_Episodes.csv"
)

final_availability.to_csv(
    availability_output,
    index=False
)

print()
print(f"Original availability rows: {len(episodes):,}")
print(f"Long availability episodes: {len(final_availability):,}")
print(f"Saved: {availability_output}")


# ================================================================
# 2. FINAL AVAILABILITY SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("2. FINAL AVAILABILITY SUMMARY")
print("=" * 70)

summary = pd.DataFrame({
    "availability_episode_count": [
        len(final_availability)
    ],
    "total_unavailable_seconds": [
        final_availability[
            "unavailable_duration_seconds"
        ].sum()
    ],
    "mean_duration_hours": [
        final_availability[
            "unavailable_duration_hours"
        ].mean()
    ],
    "maximum_duration_hours": [
        final_availability[
            "unavailable_duration_hours"
        ].max()
    ],
    "minimum_duration_hours": [
        final_availability[
            "unavailable_duration_hours"
        ].min()
    ],
    "mean_duration_days": [
        final_availability[
            "duration_days"
        ].mean()
    ],
    "maximum_duration_days": [
        final_availability[
            "duration_days"
        ].max()
    ],
    "total_unavailable_days": [
        final_availability[
            "duration_days"
        ].sum()
    ]
})


summary_output = os.path.join(
    FINAL_DIR,
    "01b_Final_Availability_Summary.csv"
)

summary.to_csv(
    summary_output,
    index=False
)

print(summary.to_string(index=False))
print()
print(f"Saved: {summary_output}")


# ================================================================
# 3. FINAL AVAILABILITY EVIDENCE CHECK
# ================================================================

print("\n" + "=" * 70)
print("3. AVAILABILITY EVIDENCE CHECK")
print("=" * 70)

expected_episode_count = 16

actual_episode_count = len(final_availability)

print(f"Expected long episodes : {expected_episode_count}")
print(f"Actual long episodes   : {actual_episode_count}")


if actual_episode_count == expected_episode_count:
    print("PASS: Long availability episode count matches final evidence.")
else:
    print("WARNING: Episode count does not match expected evidence.")


# ================================================================
# 4. LONGEST AVAILABILITY EPISODE
# ================================================================

print("\n" + "=" * 70)
print("4. LONGEST AVAILABILITY EPISODE")
print("=" * 70)

longest = final_availability.loc[
    final_availability["unavailable_duration_hours"].idxmax()
]


print(
    longest[
        [
            "loss_timestamp",
            "recovery_timestamp",
            "unavailable_duration_seconds",
            "unavailable_duration_hours",
            "duration_days"
        ]
    ].to_string()
)


# ================================================================
# 5. FINAL AVAILABILITY EVIDENCE TABLE
# ================================================================

print("\n" + "=" * 70)
print("5. FINAL AVAILABILITY EVIDENCE TABLE")
print("=" * 70)

display_columns = [
    "final_episode_id",
    "loss_timestamp",
    "recovery_timestamp",
    "unavailable_duration_hours",
    "duration_days"
]

print(
    final_availability[
        display_columns
    ].to_string(index=False)
)


# ================================================================
# 6. VERIFY KEY METRICS
# ================================================================

print("\n" + "=" * 70)
print("6. KEY METRIC VERIFICATION")
print("=" * 70)

metrics = {
    "Episode count": actual_episode_count,
    "Total unavailable days":
        final_availability["duration_days"].sum(),
    "Mean duration hours":
        final_availability["unavailable_duration_hours"].mean(),
    "Minimum duration hours":
        final_availability["unavailable_duration_hours"].min(),
    "Maximum duration hours":
        final_availability["unavailable_duration_hours"].max()
}

for name, value in metrics.items():
    print(f"{name:<30}: {value}")


# ================================================================
# 7. FINAL MANIFEST ENTRY
# ================================================================

print("\n" + "=" * 70)
print("7. FINAL AVAILABILITY DATASET READY")
print("=" * 70)

print("Created:")
print("  01_Final_Availability_Episodes.csv")
print("  01b_Final_Availability_Summary.csv")

print()
print("These datasets contain the final availability evidence")
print("selected for Tableau.")
print()
print("The underlying 1,825-row availability dataset remains")
print("the source evidence. The 16 long episodes are the")
print("analytical subset used in the final story.")

print("\n" + "=" * 70)
print("STEP 41 COMPLETE")
print("=" * 70)
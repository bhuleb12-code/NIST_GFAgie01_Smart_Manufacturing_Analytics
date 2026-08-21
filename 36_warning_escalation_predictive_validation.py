# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR ALERT READINESS & PRIORITISATION ANALYSIS
# STEP 36
# ======================================================================

import os
import sys
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# ----------------------------------------------------------------------
# CONFIGURATION
# ----------------------------------------------------------------------

BASE_DIR = r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

# Step 35 inputs
PRECUSOR_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

SEQUENCE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_analysis.csv"
)

STEP35_EPISODE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_episode_profile.csv"
)

STEP35_PATTERN_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_patterns.csv"
)

STEP35_SIGNAL_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_signals.csv"
)

STEP35_TRANSITION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_escalation_transitions.csv"
)

STEP35_TIER_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_warning_tiers.csv"
)

STEP35_FIRST_WARNING_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_first_warning_by_loss_event.csv"
)

# Step 36 outputs
ALERT_LOSS_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_loss.csv"
)

ALERT_SIGNAL_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_signal.csv"
)

ALERT_PATTERN_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_pattern.csv"
)

ALERT_WINDOW_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_window.csv"
)

ALERT_PRIORITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_priority_summary.csv"
)

INTEGRITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_integrity.csv"
)

SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_summary.txt"
)


# ----------------------------------------------------------------------
# DISPLAY HELPERS
# ----------------------------------------------------------------------

def print_header(title):
    print("=" * 70)
    print(title)
    print("=" * 70)


def print_section(title):
    print()
    print(title)
    print("-" * 70)


def require_file(path, label):
    if not os.path.exists(path):
        print(f"ERROR: Required file not found:")
        print(path)
        print()
        print(f"Missing input: {label}")
        sys.exit(1)

    print(f"Found: {os.path.basename(path)}")


def find_column(df, candidates, description, required=True):

    for candidate in candidates:
        if candidate in df.columns:
            return candidate

    if required:
        print()
        print("ERROR")
        print("-" * 70)
        print(f"Could not identify {description}.")
        print("Available columns:")
        print(", ".join(df.columns.astype(str)))
        sys.exit(1)

    return None


# ----------------------------------------------------------------------
# START
# ----------------------------------------------------------------------

print_header(
    "NIST SMART MANUFACTURING TEST BED\n"
    "GFAgie01 PRECURSOR ALERT READINESS & PRIORITISATION ANALYSIS\n"
    "STEP 36"
)


# ----------------------------------------------------------------------
# 1. VERIFY INPUTS
# ----------------------------------------------------------------------

print_section("VERIFYING STEP 35 INPUTS")

require_file(
    PRECUSOR_FILE,
    "Step 30/precursor source data"
)

require_file(
    SEQUENCE_FILE,
    "Step 32 precursor sequence data"
)

require_file(
    STEP35_EPISODE_FILE,
    "Step 35 episode warning profile"
)

require_file(
    STEP35_PATTERN_FILE,
    "Step 35 escalation pattern data"
)

require_file(
    STEP35_SIGNAL_FILE,
    "Step 35 escalation signal data"
)

require_file(
    STEP35_TRANSITION_FILE,
    "Step 35 escalation transition data"
)

require_file(
    STEP35_TIER_FILE,
    "Step 35 warning tier data"
)

require_file(
    STEP35_FIRST_WARNING_FILE,
    "Step 35 first-warning event data"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print_section("LOADING PRECURSOR DATA")

precursor = pd.read_csv(
    PRECUSOR_FILE,
    low_memory=False
)

print(f"Precursor records loaded : {len(precursor):,}")
print("Columns:")
print(", ".join(precursor.columns.astype(str)))


print_section("LOADING PRECURSOR SEQUENCE DATA")

sequence = pd.read_csv(
    SEQUENCE_FILE,
    low_memory=False
)

print(f"Sequence records loaded  : {len(sequence):,}")
print("Columns:")
print(", ".join(sequence.columns.astype(str)))


print_section("LOADING STEP 35 EPISODE DATA")

episode = pd.read_csv(
    STEP35_EPISODE_FILE,
    low_memory=False
)

print(f"Episode records loaded   : {len(episode):,}")
print("Columns:")
print(", ".join(episode.columns.astype(str)))


print_section("LOADING STEP 35 PATTERN DATA")

pattern = pd.read_csv(
    STEP35_PATTERN_FILE,
    low_memory=False
)

print(f"Pattern records loaded   : {len(pattern):,}")


print_section("LOADING STEP 35 SIGNAL DATA")

signal_profile = pd.read_csv(
    STEP35_SIGNAL_FILE,
    low_memory=False
)

print(f"Signal records loaded    : {len(signal_profile):,}")


print_section("LOADING STEP 35 TRANSITION DATA")

transitions = pd.read_csv(
    STEP35_TRANSITION_FILE,
    low_memory=False
)

print(f"Transition records loaded : {len(transitions):,}")


print_section("LOADING STEP 35 WARNING TIER DATA")

tiers = pd.read_csv(
    STEP35_TIER_FILE,
    low_memory=False
)

print(f"Warning tier records loaded : {len(tiers):,}")


print_section("LOADING STEP 35 FIRST-WARNING DATA")

first_warning = pd.read_csv(
    STEP35_FIRST_WARNING_FILE,
    low_memory=False
)

print(f"First-warning records loaded : {len(first_warning):,}")


# ----------------------------------------------------------------------
# 3. IDENTIFY ANALYTICAL COLUMNS
# ----------------------------------------------------------------------

print_section("IDENTIFYING ANALYTICAL COLUMNS")

loss_col = find_column(
    precursor,
    [
        "loss_event_id",
        "LOSS_event_id",
        "loss_id"
    ],
    "LOSS identifier"
)

signal_col = find_column(
    precursor,
    [
        "signal",
        "Signal"
    ],
    "signal column"
)

temporal_col = find_column(
    precursor,
    [
        "seconds_before_loss",
        "seconds_before_event",
        "lead_time_seconds"
    ],
    "temporal analytical field"
)

window_col = find_column(
    precursor,
    [
        "precursor_window_seconds",
        "warning_window_seconds",
        "window_seconds"
    ],
    "precursor window"
)

sequence_position_col = find_column(
    sequence,
    [
        "sequence_position",
        "position"
    ],
    "sequence position"
)

sequence_length_col = find_column(
    sequence,
    [
        "sequence_length",
        "length"
    ],
    "sequence length"
)

episode_col = find_column(
    precursor,
    [
        "availability_episode_id",
        "episode_id"
    ],
    "availability episode identifier",
    required=False
)

print(f"LOSS identifier       : {loss_col}")
print(f"Signal column         : {signal_col}")
print(f"Temporal column       : {temporal_col}")
print(f"Window column         : {window_col}")
print(f"Sequence position     : {sequence_position_col}")
print(f"Sequence length       : {sequence_length_col}")

if episode_col:
    print(f"Episode identifier    : {episode_col}")
else:
    print("Episode identifier    : Not available")


# ----------------------------------------------------------------------
# 4. NORMALISE DATA TYPES
# ----------------------------------------------------------------------

print_section("NORMALISING ANALYTICAL DATA TYPES")

precursor[loss_col] = (
    precursor[loss_col]
    .astype(str)
    .str.strip()
)

precursor[signal_col] = (
    precursor[signal_col]
    .astype(str)
    .str.strip()
)

precursor[temporal_col] = pd.to_numeric(
    precursor[temporal_col],
    errors="coerce"
)

precursor[window_col] = pd.to_numeric(
    precursor[window_col],
    errors="coerce"
)

sequence[loss_col] = (
    sequence[loss_col]
    .astype(str)
    .str.strip()
)

sequence[signal_col] = (
    sequence[signal_col]
    .astype(str)
    .str.strip()
)

sequence[temporal_col] = pd.to_numeric(
    sequence[temporal_col],
    errors="coerce"
)

sequence[sequence_position_col] = pd.to_numeric(
    sequence[sequence_position_col],
    errors="coerce"
)

sequence[sequence_length_col] = pd.to_numeric(
    sequence[sequence_length_col],
    errors="coerce"
)


# ----------------------------------------------------------------------
# 5. DATA QUALITY
# ----------------------------------------------------------------------

print_section("RUNNING DATA QUALITY CHECKS")

sequence_missing_loss = sequence[loss_col].isna().sum()
sequence_missing_signal = sequence[signal_col].isna().sum()
sequence_missing_temporal = sequence[temporal_col].isna().sum()

precursor_missing_loss = precursor[loss_col].isna().sum()
precursor_missing_signal = precursor[signal_col].isna().sum()
precursor_missing_temporal = precursor[temporal_col].isna().sum()
precursor_missing_window = precursor[window_col].isna().sum()

print(
    f"Sequence missing LOSS identifiers : "
    f"{sequence_missing_loss:,}"
)

print(
    f"Sequence missing signals          : "
    f"{sequence_missing_signal:,}"
)

print(
    f"Sequence missing temporal values  : "
    f"{sequence_missing_temporal:,}"
)

print(
    f"Precursor missing LOSS identifiers: "
    f"{precursor_missing_loss:,}"
)

print(
    f"Precursor missing signals         : "
    f"{precursor_missing_signal:,}"
)

print(
    f"Precursor missing temporal values : "
    f"{precursor_missing_temporal:,}"
)

print(
    f"Precursor missing window values   : "
    f"{precursor_missing_window:,}"
)


# ----------------------------------------------------------------------
# 6. BUILD LOSS POPULATION
# ----------------------------------------------------------------------

print_section("BUILDING LOSS EVENT POPULATION")

loss_population = (
    precursor[loss_col]
    .dropna()
    .unique()
)

loss_population = set(loss_population)

print(
    f"Unique LOSS events represented : "
    f"{len(loss_population):,}"
)


# ----------------------------------------------------------------------
# 7. FIRST WARNING PER LOSS
# ----------------------------------------------------------------------

print_section("IDENTIFYING FIRST WARNING PER LOSS EVENT")

valid_precursor = precursor[
    precursor[loss_col].notna()
    &
    precursor[signal_col].notna()
    &
    precursor[temporal_col].notna()
].copy()

# seconds_before_loss represents lead time.
# Larger positive values mean an earlier warning.
valid_precursor = valid_precursor[
    valid_precursor[temporal_col] >= 0
].copy()

first_warning_calc = (
    valid_precursor
    .sort_values(
        [
            loss_col,
            temporal_col
        ],
        ascending=[
            True,
            False
        ]
    )
    .groupby(
        loss_col,
        as_index=False
    )
    .first()
)

first_warning_calc = first_warning_calc[
    [
        loss_col,
        signal_col,
        temporal_col,
        window_col
    ]
].copy()

first_warning_calc.rename(
    columns={
        signal_col: "first_warning_signal",
        temporal_col: "first_warning_lead_seconds",
        window_col: "first_warning_window_seconds"
    },
    inplace=True
)

print(
    f"LOSS events with identifiable first warning : "
    f"{len(first_warning_calc):,}"
)


# ----------------------------------------------------------------------
# 8. LAST WARNING / CLOSEST SIGNAL PER LOSS
# ----------------------------------------------------------------------

print_section("IDENTIFYING FINAL PRE-LOSS SIGNAL PER LOSS")

last_warning_calc = (
    valid_precursor
    .sort_values(
        [
            loss_col,
            temporal_col
        ],
        ascending=[
            True,
            True
        ]
    )
    .groupby(
        loss_col,
        as_index=False
    )
    .first()
)

last_warning_calc = last_warning_calc[
    [
        loss_col,
        signal_col,
        temporal_col
    ]
].copy()

last_warning_calc.rename(
    columns={
        signal_col: "last_precursor_signal",
        temporal_col: "last_precursor_lead_seconds"
    },
    inplace=True
)


# ----------------------------------------------------------------------
# 9. BUILD EVENT-LEVEL WARNING PROFILE
# ----------------------------------------------------------------------

print_section("BUILDING EVENT-LEVEL WARNING READINESS PROFILE")

event_profile = (
    valid_precursor
    .groupby(loss_col)
    .agg(
        precursor_event_count=(
            signal_col,
            "size"
        ),
        unique_precursor_signals=(
            signal_col,
            "nunique"
        ),
        earliest_warning_lead_seconds=(
            temporal_col,
            "max"
        ),
        latest_warning_lead_seconds=(
            temporal_col,
            "min"
        ),
        mean_warning_lead_seconds=(
            temporal_col,
            "mean"
        ),
        median_warning_lead_seconds=(
            temporal_col,
            "median"
        ),
        maximum_warning_window_seconds=(
            window_col,
            "max"
        ),
        warning_window_count=(
            window_col,
            "nunique"
        )
    )
    .reset_index()
)

event_profile = event_profile.merge(
    first_warning_calc,
    on=loss_col,
    how="left"
)

event_profile = event_profile.merge(
    last_warning_calc,
    on=loss_col,
    how="left"
)


# ----------------------------------------------------------------------
# 10. BUILD THREE-SIGNAL PATTERNS
# ----------------------------------------------------------------------

print_section("CONSTRUCTING THREE-SIGNAL WARNING PATTERNS")

seq_valid = sequence[
    sequence[loss_col].notna()
    &
    sequence[signal_col].notna()
    &
    sequence[temporal_col].notna()
].copy()

seq_valid = seq_valid[
    seq_valid[temporal_col] >= 0
].copy()

seq_valid = seq_valid.sort_values(
    [
        loss_col,
        sequence_position_col
    ]
)

seq_valid["signal_2"] = (
    seq_valid
    .groupby(loss_col)[signal_col]
    .shift(-1)
)

seq_valid["signal_3"] = (
    seq_valid
    .groupby(loss_col)[signal_col]
    .shift(-2)
)

seq_valid["lead_signal_1"] = (
    seq_valid[temporal_col]
)

seq_valid["lead_signal_2"] = (
    seq_valid
    .groupby(loss_col)[temporal_col]
    .shift(-1)
)

seq_valid["lead_signal_3"] = (
    seq_valid
    .groupby(loss_col)[temporal_col]
    .shift(-2)
)

seq_valid["three_signal_path"] = np.where(
    seq_valid["signal_2"].notna()
    &
    seq_valid["signal_3"].notna(),
    (
        seq_valid[signal_col].astype(str)
        + " -> "
        + seq_valid["signal_2"].astype(str)
        + " -> "
        + seq_valid["signal_3"].astype(str)
    ),
    np.nan
)

observed_patterns = seq_valid[
    seq_valid["three_signal_path"].notna()
].copy()

print(
    f"Observed three-signal sequence records : "
    f"{len(observed_patterns):,}"
)

print(
    f"LOSS events containing patterns       : "
    f"{observed_patterns[loss_col].nunique():,}"
)


# ----------------------------------------------------------------------
# 11. PATTERN OCCURRENCES
# ----------------------------------------------------------------------

print_section("BUILDING PATTERN WARNING OCCURRENCES")

pattern_occurrences = observed_patterns[
    [
        loss_col,
        "three_signal_path",
        "lead_signal_1",
        "lead_signal_2",
        "lead_signal_3"
    ]
].copy()

pattern_occurrences["pattern_lead_time_seconds"] = (
    pattern_occurrences[
        [
            "lead_signal_1",
            "lead_signal_2",
            "lead_signal_3"
        ]
    ].max(axis=1)
)

pattern_occurrences["pattern_signal_span_seconds"] = (
    pattern_occurrences["lead_signal_1"]
    -
    pattern_occurrences["lead_signal_3"]
).abs()


# ----------------------------------------------------------------------
# 12. DEDUPLICATE PATTERN / LOSS
# ----------------------------------------------------------------------

print_section("DEDUPLICATING PATTERN / LOSS OCCURRENCES")

pattern_loss = (
    pattern_occurrences
    .sort_values(
        "pattern_lead_time_seconds",
        ascending=False
    )
    .drop_duplicates(
        subset=[
            loss_col,
            "three_signal_path"
        ],
        keep="first"
    )
)

print(
    f"Unique pattern / LOSS combinations : "
    f"{len(pattern_loss):,}"
)


# ----------------------------------------------------------------------
# 13. PATTERN DEPTH PER LOSS
# ----------------------------------------------------------------------

print_section("CALCULATING WARNING EVIDENCE DEPTH")

pattern_depth = (
    pattern_loss
    .groupby(loss_col)
    .agg(
        distinct_warning_patterns=(
            "three_signal_path",
            "nunique"
        ),
        earliest_pattern_lead_seconds=(
            "pattern_lead_time_seconds",
            "max"
        ),
        latest_pattern_lead_seconds=(
            "pattern_lead_time_seconds",
            "min"
        ),
        median_pattern_lead_seconds=(
            "pattern_lead_time_seconds",
            "median"
        )
    )
    .reset_index()
)

event_profile = event_profile.merge(
    pattern_depth,
    on=loss_col,
    how="left"
)

event_profile[
    [
        "distinct_warning_patterns",
        "earliest_pattern_lead_seconds",
        "latest_pattern_lead_seconds",
        "median_pattern_lead_seconds"
    ]
] = event_profile[
    [
        "distinct_warning_patterns",
        "earliest_pattern_lead_seconds",
        "latest_pattern_lead_seconds",
        "median_pattern_lead_seconds"
    ]
].fillna(0)


# ----------------------------------------------------------------------
# 14. WARNING ESCALATION DEPTH
# ----------------------------------------------------------------------

print_section("CALCULATING WARNING ESCALATION DEPTH")

event_profile["warning_signal_depth"] = (
    event_profile["unique_precursor_signals"]
)

event_profile["warning_pattern_depth"] = (
    event_profile["distinct_warning_patterns"]
)

event_profile["warning_evidence_depth"] = (
    event_profile["warning_signal_depth"]
    +
    event_profile["warning_pattern_depth"]
)

# Escalation categories are based on the amount of distinct evidence,
# not on an arbitrary machine-failure claim.

def classify_evidence_depth(value):

    if value >= 20:
        return "VERY HIGH"

    if value >= 12:
        return "HIGH"

    if value >= 6:
        return "MODERATE"

    if value >= 3:
        return "LOW"

    return "VERY LOW"


event_profile["warning_evidence_strength"] = (
    event_profile["warning_evidence_depth"]
    .apply(classify_evidence_depth)
)


# ----------------------------------------------------------------------
# 15. LEAD-TIME BANDS
# ----------------------------------------------------------------------

print_section("CLASSIFYING WARNING LEAD-TIME BANDS")

def lead_time_band(value):

    if pd.isna(value):
        return "UNKNOWN"

    if value >= 240:
        return ">=240 seconds"

    if value >= 180:
        return "180-239 seconds"

    if value >= 120:
        return "120-179 seconds"

    if value >= 60:
        return "60-119 seconds"

    if value >= 30:
        return "30-59 seconds"

    if value >= 10:
        return "10-29 seconds"

    if value >= 5:
        return "5-9 seconds"

    if value >= 1:
        return "1-4 seconds"

    return "<1 second"


event_profile["first_warning_lead_band"] = (
    event_profile["first_warning_lead_seconds"]
    .apply(lead_time_band)
)


# ----------------------------------------------------------------------
# 16. WARNING TIMING STABILITY
# ----------------------------------------------------------------------

print_section("CALCULATING WARNING TIMING STABILITY")

lead_stats = (
    valid_precursor
    .groupby(loss_col)[temporal_col]
    .agg(
        lead_time_std_seconds="std",
        lead_time_min_seconds="min",
        lead_time_max_seconds="max"
    )
    .reset_index()
)

event_profile = event_profile.merge(
    lead_stats,
    on=loss_col,
    how="left"
)

event_profile["lead_time_range_seconds"] = (
    event_profile["lead_time_max_seconds"]
    -
    event_profile["lead_time_min_seconds"]
)

event_profile["lead_time_consistency_percent"] = np.where(
    event_profile["median_warning_lead_seconds"] > 0,
    (
        1
        -
        (
            event_profile["lead_time_std_seconds"]
            /
            event_profile["median_warning_lead_seconds"]
        )
    )
    * 100,
    0
)

event_profile["lead_time_consistency_percent"] = (
    event_profile["lead_time_consistency_percent"]
    .clip(
        lower=0,
        upper=100
    )
)


# ----------------------------------------------------------------------
# 17. ALERT READINESS SCORE
# ----------------------------------------------------------------------

print_section("CALCULATING ALERT READINESS SCORE")

# Components:
#
# 1. Lead-time availability
# 2. Evidence depth
# 3. Signal diversity
# 4. Pattern diversity
# 5. Timing consistency
#
# This is an operational ranking score rather than a statistical
# probability of machine failure.

lead_component = (
    event_profile["first_warning_lead_seconds"]
    .clip(
        lower=0,
        upper=300
    )
    / 300
)

signal_component = (
    event_profile["unique_precursor_signals"]
    .clip(
        lower=0,
        upper=22
    )
    / 22
)

pattern_component = (
    event_profile["distinct_warning_patterns"]
    .clip(
        lower=0,
        upper=20
    )
    / 20
)

consistency_component = (
    event_profile["lead_time_consistency_percent"]
    / 100
)

evidence_component = (
    event_profile["warning_evidence_depth"]
    .clip(
        lower=0,
        upper=40
    )
    / 40
)

event_profile["alert_readiness_score"] = (
    0.35 * lead_component
    +
    0.20 * signal_component
    +
    0.20 * pattern_component
    +
    0.15 * consistency_component
    +
    0.10 * evidence_component
)

event_profile["alert_readiness_score"] = (
    event_profile["alert_readiness_score"]
    .clip(
        lower=0,
        upper=1
    )
)


# ----------------------------------------------------------------------
# 18. OPERATIONAL ALERT PRIORITY
# ----------------------------------------------------------------------

print_section("CLASSIFYING OPERATIONAL ALERT PRIORITY")

def classify_alert_priority(row):

    score = row["alert_readiness_score"]
    lead = row["first_warning_lead_seconds"]
    evidence = row["warning_evidence_depth"]

    if (
        score >= 0.75
        and lead >= 120
        and evidence >= 6
    ):
        return "CRITICAL PRIORITY"

    if (
        score >= 0.60
        and lead >= 60
        and evidence >= 4
    ):
        return "HIGH PRIORITY"

    if (
        score >= 0.40
        and lead >= 30
    ):
        return "MODERATE PRIORITY"

    if lead >= 10:
        return "LOW PRIORITY"

    return "IMMEDIATE / LIMITED LEAD"


event_profile["operational_alert_priority"] = (
    event_profile.apply(
        classify_alert_priority,
        axis=1
    )
)


# ----------------------------------------------------------------------
# 19. ALERT RECOMMENDATION
# ----------------------------------------------------------------------

print_section("BUILDING ALERT ACTION CLASSIFICATION")

def alert_action(row):

    priority = row["operational_alert_priority"]
    lead = row["first_warning_lead_seconds"]

    if priority == "CRITICAL PRIORITY":
        return "EARLY INVESTIGATION"

    if priority == "HIGH PRIORITY":
        return "OPERATOR INVESTIGATION"

    if priority == "MODERATE PRIORITY":
        return "ENHANCED MONITORING"

    if priority == "LOW PRIORITY":
        return "MONITOR"

    if lead < 10:
        return "IMMEDIATE RESPONSE"


event_profile["recommended_alert_action"] = (
    event_profile.apply(
        alert_action,
        axis=1
    )
)


# ----------------------------------------------------------------------
# 20. BUILD SIGNAL-LEVEL READINESS
# ----------------------------------------------------------------------

print_section("BUILDING SIGNAL-LEVEL ALERT READINESS PROFILE")

signal_loss = (
    valid_precursor
    .groupby(
        signal_col
    )
    .agg(
        loss_event_count=(
            loss_col,
            "nunique"
        ),
        precursor_event_count=(
            loss_col,
            "size"
        ),
        median_lead_time_seconds=(
            temporal_col,
            "median"
        ),
        mean_lead_time_seconds=(
            temporal_col,
            "mean"
        ),
        maximum_lead_time_seconds=(
            temporal_col,
            "max"
        ),
        minimum_lead_time_seconds=(
            temporal_col,
            "min"
        )
    )
    .reset_index()
)

total_losses = len(loss_population)

signal_loss["loss_event_coverage_percent"] = (
    signal_loss["loss_event_count"]
    /
    total_losses
    *
    100
)

signal_loss["lead_time_score"] = (
    signal_loss["median_lead_time_seconds"]
    .clip(
        lower=0,
        upper=300
    )
    /
    300
)

signal_loss["coverage_score"] = (
    signal_loss["loss_event_coverage_percent"]
    /
    100
)

signal_loss["early_warning_readiness_score"] = (
    0.60 * signal_loss["lead_time_score"]
    +
    0.40 * signal_loss["coverage_score"]
)

signal_loss["early_warning_readiness_score"] = (
    signal_loss["early_warning_readiness_score"]
    .clip(
        lower=0,
        upper=1
    )
)

signal_loss["early_warning_strength"] = np.select(
    [
        signal_loss["early_warning_readiness_score"] >= 0.80,
        signal_loss["early_warning_readiness_score"] >= 0.60,
        signal_loss["early_warning_readiness_score"] >= 0.40,
        signal_loss["early_warning_readiness_score"] >= 0.20
    ],
    [
        "VERY HIGH",
        "HIGH",
        "MODERATE",
        "LOW"
    ],
    default="VERY LOW"
)

signal_loss = signal_loss.sort_values(
    [
        "early_warning_readiness_score",
        "loss_event_coverage_percent"
    ],
    ascending=[
        False,
        False
    ]
)

signal_loss["alert_readiness_rank"] = (
    np.arange(
        1,
        len(signal_loss) + 1
    )
)


# ----------------------------------------------------------------------
# 21. BUILD PATTERN-LEVEL READINESS
# ----------------------------------------------------------------------

print_section("BUILDING PATTERN-LEVEL ALERT READINESS PROFILE")

pattern_profile = (
    pattern_loss
    .groupby(
        "three_signal_path"
    )
    .agg(
        loss_event_count=(
            loss_col,
            "nunique"
        ),
        occurrence_count=(
            loss_col,
            "size"
        ),
        median_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "median"
        ),
        mean_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "mean"
        ),
        std_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "std"
        ),
        maximum_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "max"
        ),
        minimum_lead_time_seconds=(
            "pattern_lead_time_seconds",
            "min"
        )
    )
    .reset_index()
)

pattern_profile["loss_event_coverage_percent"] = (
    pattern_profile["loss_event_count"]
    /
    total_losses
    *
    100
)

pattern_profile["lead_time_score"] = (
    pattern_profile["median_lead_time_seconds"]
    .clip(
        lower=0,
        upper=300
    )
    /
    300
)

pattern_profile["coverage_score"] = (
    pattern_profile["loss_event_coverage_percent"]
    /
    100
)

pattern_profile["pattern_alert_readiness_score"] = (
    0.60 * pattern_profile["lead_time_score"]
    +
    0.40 * pattern_profile["coverage_score"]
)

pattern_profile["pattern_alert_readiness_score"] = (
    pattern_profile["pattern_alert_readiness_score"]
    .clip(
        lower=0,
        upper=1
    )
)

pattern_profile["pattern_alert_strength"] = np.select(
    [
        pattern_profile["pattern_alert_readiness_score"] >= 0.75,
        pattern_profile["pattern_alert_readiness_score"] >= 0.55,
        pattern_profile["pattern_alert_readiness_score"] >= 0.35
    ],
    [
        "VERY HIGH",
        "HIGH",
        "MODERATE"
    ],
    default="LOW"
)

pattern_profile = pattern_profile.sort_values(
    [
        "pattern_alert_readiness_score",
        "loss_event_coverage_percent",
        "median_lead_time_seconds"
    ],
    ascending=[
        False,
        False,
        False
    ]
)

pattern_profile["alert_readiness_rank"] = (
    np.arange(
        1,
        len(pattern_profile) + 1
    )
)


# ----------------------------------------------------------------------
# 22. WINDOW-LEVEL ALERT READINESS
# ----------------------------------------------------------------------

print_section("BUILDING WARNING WINDOW READINESS PROFILE")

window_profile = (
    valid_precursor
    .groupby(window_col)
    .agg(
        precursor_event_count=(
            signal_col,
            "size"
        ),
        unique_signals=(
            signal_col,
            "nunique"
        ),
        loss_events_with_precursors=(
            loss_col,
            "nunique"
        ),
        mean_lead_time_seconds=(
            temporal_col,
            "mean"
        ),
        median_lead_time_seconds=(
            temporal_col,
            "median"
        ),
        maximum_lead_time_seconds=(
            temporal_col,
            "max"
        )
    )
    .reset_index()
)

window_profile["loss_event_coverage_percent"] = (
    window_profile["loss_events_with_precursors"]
    /
    total_losses
    *
    100
)

window_profile["lead_time_score"] = (
    window_profile["median_lead_time_seconds"]
    .clip(
        lower=0,
        upper=300
    )
    /
    300
)

window_profile["coverage_score"] = (
    window_profile["loss_event_coverage_percent"]
    /
    100
)

window_profile["window_alert_readiness_score"] = (
    0.50 * window_profile["lead_time_score"]
    +
    0.50 * window_profile["coverage_score"]
)

window_profile["window_alert_readiness_score"] = (
    window_profile["window_alert_readiness_score"]
    .clip(
        lower=0,
        upper=1
    )
)

window_profile = window_profile.sort_values(
    window_col
)

window_profile["window_rank"] = (
    window_profile["window_alert_readiness_score"]
    .rank(
        method="dense",
        ascending=False
    )
    .astype(int)
)


# ----------------------------------------------------------------------
# 23. WARNING PRIORITY SUMMARY
# ----------------------------------------------------------------------

print_section("BUILDING ALERT PRIORITY SUMMARY")

priority_summary = (
    event_profile
    .groupby(
        "operational_alert_priority"
    )
    .agg(
        loss_event_count=(
            loss_col,
            "nunique"
        ),
        mean_first_warning_lead_seconds=(
            "first_warning_lead_seconds",
            "mean"
        ),
        median_first_warning_lead_seconds=(
            "first_warning_lead_seconds",
            "median"
        ),
        mean_warning_evidence_depth=(
            "warning_evidence_depth",
            "mean"
        ),
        mean_alert_readiness_score=(
            "alert_readiness_score",
            "mean"
        )
    )
    .reset_index()
)

priority_summary["loss_event_share_percent"] = (
    priority_summary["loss_event_count"]
    /
    total_losses
    *
    100
)

priority_order = {
    "CRITICAL PRIORITY": 1,
    "HIGH PRIORITY": 2,
    "MODERATE PRIORITY": 3,
    "LOW PRIORITY": 4,
    "IMMEDIATE / LIMITED LEAD": 5
}

priority_summary["priority_rank"] = (
    priority_summary[
        "operational_alert_priority"
    ]
    .map(priority_order)
)

priority_summary = priority_summary.sort_values(
    "priority_rank"
)


# ----------------------------------------------------------------------
# 24. BEST WARNING WINDOW
# ----------------------------------------------------------------------

best_window_row = (
    window_profile
    .sort_values(
        [
            "window_alert_readiness_score",
            "loss_event_coverage_percent",
            "median_lead_time_seconds"
        ],
        ascending=[
            False,
            False,
            False
        ]
    )
    .iloc[0]
)

best_window = best_window_row[window_col]

best_window_coverage = (
    best_window_row[
        "loss_event_coverage_percent"
    ]
)

best_window_score = (
    best_window_row[
        "window_alert_readiness_score"
    ]
)


# ----------------------------------------------------------------------
# 25. TOP SIGNAL
# ----------------------------------------------------------------------

top_signal_row = signal_loss.iloc[0]

top_signal = top_signal_row[signal_col]

top_signal_score = (
    top_signal_row[
        "early_warning_readiness_score"
    ]
)

top_signal_coverage = (
    top_signal_row[
        "loss_event_coverage_percent"
    ]
)


# ----------------------------------------------------------------------
# 26. TOP PATTERN
# ----------------------------------------------------------------------

top_pattern_row = pattern_profile.iloc[0]

top_pattern = (
    top_pattern_row[
        "three_signal_path"
    ]
)

top_pattern_score = (
    top_pattern_row[
        "pattern_alert_readiness_score"
    ]
)

top_pattern_coverage = (
    top_pattern_row[
        "loss_event_coverage_percent"
    ]
)

top_pattern_lead = (
    top_pattern_row[
        "median_lead_time_seconds"
    ]
)


# ----------------------------------------------------------------------
# 27. EVENT PROFILE RANKING
# ----------------------------------------------------------------------

print_section("RANKING LOSS EVENTS BY ALERT READINESS")

event_profile = event_profile.sort_values(
    [
        "alert_readiness_score",
        "first_warning_lead_seconds",
        "warning_evidence_depth"
    ],
    ascending=[
        False,
        False,
        False
    ]
)

event_profile["alert_readiness_rank"] = (
    np.arange(
        1,
        len(event_profile) + 1
    )
)


# ----------------------------------------------------------------------
# 28. SELECT KEY OUTPUT COLUMNS
# ----------------------------------------------------------------------

loss_output_columns = [
    loss_col,
    "precursor_event_count",
    "unique_precursor_signals",
    "earliest_warning_lead_seconds",
    "latest_warning_lead_seconds",
    "mean_warning_lead_seconds",
    "median_warning_lead_seconds",
    "maximum_warning_window_seconds",
    "warning_window_count",
    "first_warning_signal",
    "first_warning_lead_seconds",
    "first_warning_window_seconds",
    "last_precursor_signal",
    "last_precursor_lead_seconds",
    "distinct_warning_patterns",
    "earliest_pattern_lead_seconds",
    "latest_pattern_lead_seconds",
    "median_pattern_lead_seconds",
    "warning_signal_depth",
    "warning_pattern_depth",
    "warning_evidence_depth",
    "warning_evidence_strength",
    "first_warning_lead_band",
    "lead_time_std_seconds",
    "lead_time_range_seconds",
    "lead_time_consistency_percent",
    "alert_readiness_score",
    "operational_alert_priority",
    "recommended_alert_action",
    "alert_readiness_rank"
]

loss_output_columns = [
    c for c in loss_output_columns
    if c in event_profile.columns
]

event_output = event_profile[
    loss_output_columns
].copy()


# ----------------------------------------------------------------------
# 29. ROUND NUMERIC OUTPUT
# ----------------------------------------------------------------------

for df in [
    event_output,
    signal_loss,
    pattern_profile,
    window_profile,
    priority_summary
]:

    numeric_columns = (
        df.select_dtypes(
            include=["float64", "float32"]
        )
        .columns
    )

    df[numeric_columns] = (
        df[numeric_columns]
        .round(6)
    )


# ----------------------------------------------------------------------
# 30. INTEGRITY TESTS
# ----------------------------------------------------------------------

print_section("RUNNING STEP 36 INTEGRITY TESTS")

integrity_rows = []


def add_test(name, passed, details):

    integrity_rows.append(
        {
            "test": name,
            "status": (
                "PASSED"
                if passed
                else "FAILED"
            ),
            "details": details
        }
    )


add_test(
    "LOSS population valid",
    len(loss_population) > 0,
    f"Unique LOSS events = {len(loss_population):,}"
)

add_test(
    "First-warning population valid",
    len(first_warning_calc) > 0,
    (
        "LOSS events with first warning = "
        f"{len(first_warning_calc):,}"
    )
)

first_warning_coverage = (
    len(first_warning_calc)
    /
    len(loss_population)
    *
    100
)

add_test(
    "First-warning coverage valid",
    first_warning_coverage >= 95,
    (
        "First-warning coverage = "
        f"{first_warning_coverage:.2f}%"
    )
)

negative_first_warning = (
    first_warning_calc[
        "first_warning_lead_seconds"
    ]
    < 0
).sum()

add_test(
    "Negative lead times absent",
    negative_first_warning == 0,
    (
        "Negative first-warning lead times = "
        f"{negative_first_warning:,}"
    )
)

invalid_alert_scores = (
    (
        event_output["alert_readiness_score"] < 0
    )
    |
    (
        event_output["alert_readiness_score"] > 1
    )
).sum()

add_test(
    "Alert readiness scores valid",
    invalid_alert_scores == 0,
    (
        "Invalid event alert readiness scores = "
        f"{invalid_alert_scores:,}"
    )
)

invalid_signal_scores = (
    (
        signal_loss[
            "early_warning_readiness_score"
        ] < 0
    )
    |
    (
        signal_loss[
            "early_warning_readiness_score"
        ] > 1
    )
).sum()

add_test(
    "Signal readiness scores valid",
    invalid_signal_scores == 0,
    (
        "Invalid signal readiness scores = "
        f"{invalid_signal_scores:,}"
    )
)

invalid_pattern_scores = (
    (
        pattern_profile[
            "pattern_alert_readiness_score"
        ] < 0
    )
    |
    (
        pattern_profile[
            "pattern_alert_readiness_score"
        ] > 1
    )
).sum()

add_test(
    "Pattern readiness scores valid",
    invalid_pattern_scores == 0,
    (
        "Invalid pattern readiness scores = "
        f"{invalid_pattern_scores:,}"
    )
)

invalid_window_coverage = (
    (
        window_profile[
            "loss_event_coverage_percent"
        ] < 0
    )
    |
    (
        window_profile[
            "loss_event_coverage_percent"
        ] > 100
    )
).sum()

add_test(
    "Window coverage valid",
    invalid_window_coverage == 0,
    (
        "Invalid window coverage values = "
        f"{invalid_window_coverage:,}"
    )
)

duplicate_event_ranks = (
    event_output[
        "alert_readiness_rank"
    ]
    .duplicated()
    .sum()
)

add_test(
    "Event alert ranks unique",
    duplicate_event_ranks == 0,
    (
        "Duplicate event alert ranks = "
        f"{duplicate_event_ranks:,}"
    )
)

duplicate_pattern_ranks = (
    pattern_profile[
        "alert_readiness_rank"
    ]
    .duplicated()
    .sum()
)

add_test(
    "Pattern alert ranks unique",
    duplicate_pattern_ranks == 0,
    (
        "Duplicate pattern alert ranks = "
        f"{duplicate_pattern_ranks:,}"
    )
)

expected_windows = 6

actual_windows = (
    window_profile[window_col]
    .nunique()
)

add_test(
    "Expected warning windows represented",
    actual_windows == expected_windows,
    (
        f"Windows represented = {actual_windows}; "
        f"expected = {expected_windows}"
    )
)

integrity = pd.DataFrame(
    integrity_rows
)


# ----------------------------------------------------------------------
# 31. DISPLAY INTEGRITY
# ----------------------------------------------------------------------

print(
    integrity.to_string(
        index=False
    )
)

integrity_failures = (
    integrity[
        integrity["status"] == "FAILED"
    ]
    .shape[0]
)

integrity_warnings = 0


# ----------------------------------------------------------------------
# 32. SAVE DATASETS
# ----------------------------------------------------------------------

print_section("SAVING STEP 36 ANALYTICAL DATASETS")

event_output.to_csv(
    ALERT_LOSS_OUTPUT,
    index=False
)

signal_loss.to_csv(
    ALERT_SIGNAL_OUTPUT,
    index=False
)

pattern_profile.to_csv(
    ALERT_PATTERN_OUTPUT,
    index=False
)

window_profile.to_csv(
    ALERT_WINDOW_OUTPUT,
    index=False
)

priority_summary.to_csv(
    ALERT_PRIORITY_OUTPUT,
    index=False
)

integrity.to_csv(
    INTEGRITY_OUTPUT,
    index=False
)


# ----------------------------------------------------------------------
# 33. SUMMARY
# ----------------------------------------------------------------------

print_section(
    "GENERATING PRECURSOR ALERT READINESS SUMMARY"
)

priority_counts = (
    event_output[
        "operational_alert_priority"
    ]
    .value_counts()
)

critical_count = priority_counts.get(
    "CRITICAL PRIORITY",
    0
)

high_count = priority_counts.get(
    "HIGH PRIORITY",
    0
)

moderate_count = priority_counts.get(
    "MODERATE PRIORITY",
    0
)

low_count = priority_counts.get(
    "LOW PRIORITY",
    0
)

immediate_count = priority_counts.get(
    "IMMEDIATE / LIMITED LEAD",
    0
)

median_first_warning_lead = (
    event_output[
        "first_warning_lead_seconds"
    ]
    .median()
)

mean_first_warning_lead = (
    event_output[
        "first_warning_lead_seconds"
    ]
    .mean()
)

mean_evidence_depth = (
    event_output[
        "warning_evidence_depth"
    ]
    .mean()
)

median_evidence_depth = (
    event_output[
        "warning_evidence_depth"
    ]
    .median()
)

summary_lines = [
    "=" * 70,
    "GFAgie01 PRECURSOR ALERT READINESS & PRIORITISATION ANALYSIS",
    "STEP 36",
    "=" * 70,
    "",
    f"Precursor records analysed       : {len(precursor):,}",
    f"Sequence records analysed        : {len(sequence):,}",
    f"Unique LOSS events               : {len(loss_population):,}",
    f"LOSS events with first warning   : {len(first_warning_calc):,}",
    f"First-warning coverage           : {first_warning_coverage:.2f}%",
    "",
    f"Median first-warning lead        : "
    f"{median_first_warning_lead:.3f} seconds",
    f"Mean first-warning lead          : "
    f"{mean_first_warning_lead:.3f} seconds",
    "",
    f"Median warning evidence depth    : "
    f"{median_evidence_depth:.3f}",
    f"Mean warning evidence depth      : "
    f"{mean_evidence_depth:.3f}",
    "",
    f"Top alert-readiness signal       : {top_signal}",
    f"Top signal readiness score       : "
    f"{top_signal_score:.4f}",
    f"Top signal LOSS coverage         : "
    f"{top_signal_coverage:.2f}%",
    "",
    f"Top alert-readiness pattern      : {top_pattern}",
    f"Top pattern readiness score      : "
    f"{top_pattern_score:.4f}",
    f"Top pattern LOSS coverage        : "
    f"{top_pattern_coverage:.2f}%",
    f"Top pattern median lead          : "
    f"{top_pattern_lead:.3f} seconds",
    "",
    f"Best warning window              : "
    f"{best_window} seconds",
    f"Best window LOSS coverage        : "
    f"{best_window_coverage:.2f}%",
    f"Best window readiness score      : "
    f"{best_window_score:.4f}",
    "",
    "OPERATIONAL ALERT PRIORITY DISTRIBUTION",
    "-" * 70,
    f"Critical priority LOSS events    : {critical_count:,}",
    f"High priority LOSS events        : {high_count:,}",
    f"Moderate priority LOSS events    : {moderate_count:,}",
    f"Low priority LOSS events         : {low_count:,}",
    f"Immediate/limited-lead events    : {immediate_count:,}",
    "",
    f"Integrity failures               : {integrity_failures:,}",
    f"Integrity warnings               : {integrity_warnings:,}",
    "",
    "=" * 70,
    "STEP 36 COMPLETE",
    "=" * 70
]

with open(
    SUMMARY_OUTPUT,
    "w",
    encoding="utf-8"
) as f:

    f.write(
        "\n".join(summary_lines)
    )


# ----------------------------------------------------------------------
# 34. FINAL CONSOLE OUTPUT
# ----------------------------------------------------------------------

print()
print("=" * 70)
print(
    "GFAgie01 PRECURSOR ALERT READINESS & "
    "PRIORITISATION ANALYSIS COMPLETE"
)
print("=" * 70)

print(
    f"Precursor records analysed       : "
    f"{len(precursor):,}"
)

print(
    f"Sequence records analysed        : "
    f"{len(sequence):,}"
)

print(
    f"Unique LOSS events               : "
    f"{len(loss_population):,}"
)

print(
    f"LOSS events with first warning   : "
    f"{len(first_warning_calc):,}"
)

print(
    f"First-warning coverage           : "
    f"{first_warning_coverage:.2f}%"
)

print(
    f"Median first-warning lead        : "
    f"{median_first_warning_lead:.3f} seconds"
)

print(
    f"Top alert-readiness signal       : "
    f"{top_signal}"
)

print(
    f"Top signal readiness score       : "
    f"{top_signal_score:.4f}"
)

print(
    f"Top alert-readiness pattern      : "
    f"{top_pattern}"
)

print(
    f"Top pattern LOSS coverage        : "
    f"{top_pattern_coverage:.2f}%"
)

print(
    f"Top pattern median lead          : "
    f"{top_pattern_lead:.3f} seconds"
)

print(
    f"Best warning window              : "
    f"{best_window} seconds"
)

print(
    f"Best window LOSS coverage        : "
    f"{best_window_coverage:.2f}%"
)

print(
    f"Critical priority events        : "
    f"{critical_count:,}"
)

print(
    f"High priority events             : "
    f"{high_count:,}"
)

print(
    f"Moderate priority events         : "
    f"{moderate_count:,}"
)

print(
    f"Low priority events              : "
    f"{low_count:,}"
)

print(
    f"Immediate/limited-lead events    : "
    f"{immediate_count:,}"
)

print(
    f"Integrity failures               : "
    f"{integrity_failures:,}"
)

print(
    f"Integrity warnings               : "
    f"{integrity_warnings:,}"
)

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(ALERT_LOSS_OUTPUT)
print(ALERT_SIGNAL_OUTPUT)
print(ALERT_PATTERN_OUTPUT)
print(ALERT_WINDOW_OUTPUT)
print(ALERT_PRIORITY_OUTPUT)
print(INTEGRITY_OUTPUT)
print(SUMMARY_OUTPUT)

print("=" * 70)
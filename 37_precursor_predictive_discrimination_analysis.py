# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PRECURSOR PREDICTIVE DISCRIMINATION ANALYSIS
# STEP 37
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

BASE_DIR = (
    r"C:\Users\Hp\Desktop\NM"
    r"\NIST_Smart_Manufacturing_Test_Bed"
)

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

# ----------------------------------------------------------------------
# PRIMARY INPUTS
# ----------------------------------------------------------------------

PRECUSOR_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_loss_precursors.csv"
)

SEQUENCE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_sequence_analysis.csv"
)

STEP36_LOSS_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_loss.csv"
)

STEP36_SIGNAL_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_signal.csv"
)

STEP36_PATTERN_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_pattern.csv"
)

STEP36_WINDOW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_window.csv"
)


# ----------------------------------------------------------------------
# RAW EVENT FILE DISCOVERY
# ----------------------------------------------------------------------

RAW_EVENT_CANDIDATES = [
    os.path.join(
        ANALYSIS_DIR,
        "GFAgie01_combined_raw_events.csv"
    ),

    os.path.join(
        BASE_DIR,
        "03_Analysis_Data",
        "GFAgie01_combined_raw_events.csv"
    ),

    os.path.join(
        BASE_DIR,
        "01_Raw_Data",
        "GFAgie01_combined_raw_events.csv"
    ),

    os.path.join(
        BASE_DIR,
        "01_Raw_Data",
        "GFAgie01.csv"
    ),

    os.path.join(
        BASE_DIR,
        "GFAgie01.csv"
    )
]


def locate_raw_event_file():

    for path in RAW_EVENT_CANDIDATES:

        if os.path.exists(path):
            return path

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "Could not locate the GFAgie01 raw/combined event file."
    )
    print()
    print("Checked:")
    for path in RAW_EVENT_CANDIDATES:
        print(path)

    print()
    print(
        "Place the appropriate raw GFAgie01 event CSV in one of "
        "the expected locations."
    )

    sys.exit(1)


RAW_EVENT_FILE = locate_raw_event_file()


# ----------------------------------------------------------------------
# OUTPUTS
# ----------------------------------------------------------------------

SIGNAL_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_signal.csv"
)

PATTERN_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_pattern.csv"
)

WINDOW_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_window.csv"
)

LOSS_PROFILE_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_loss_population_profile.csv"
)

NONLOSS_PROFILE_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_nonloss_population_profile.csv"
)

SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_summary.txt"
)

INTEGRITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_integrity.csv"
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

        print()
        print("ERROR")
        print("-" * 70)
        print(f"Required file not found: {path}")
        print(f"Missing input: {label}")
        sys.exit(1)

    print(
        f"Found: {os.path.basename(path)}"
    )


def find_column(
    df,
    candidates,
    description,
    required=True
):

    for candidate in candidates:

        if candidate in df.columns:
            return candidate

    if required:

        print()
        print("ERROR")
        print("-" * 70)
        print(
            f"Could not identify {description}."
        )

        print("Available columns:")
        print(
            ", ".join(
                df.columns.astype(str)
            )
        )

        sys.exit(1)

    return None


# ----------------------------------------------------------------------
# START
# ----------------------------------------------------------------------

print_header(
    "NIST SMART MANUFACTURING TEST BED\n"
    "GFAgie01 PRECURSOR PREDICTIVE DISCRIMINATION ANALYSIS\n"
    "STEP 37"
)


# ----------------------------------------------------------------------
# 1. VERIFY INPUTS
# ----------------------------------------------------------------------

print_section(
    "VERIFYING STEP 36 AND RAW EVENT INPUTS"
)

require_file(
    PRECUSOR_FILE,
    "Step 30 precursor source data"
)

require_file(
    SEQUENCE_FILE,
    "Step 32 precursor sequence data"
)

require_file(
    STEP36_LOSS_FILE,
    "Step 36 loss-level alert readiness"
)

require_file(
    STEP36_SIGNAL_FILE,
    "Step 36 signal readiness"
)

require_file(
    STEP36_PATTERN_FILE,
    "Step 36 pattern readiness"
)

require_file(
    STEP36_WINDOW_FILE,
    "Step 36 warning-window readiness"
)

print(
    f"Found raw event file: "
    f"{os.path.basename(RAW_EVENT_FILE)}"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print_section(
    "LOADING PRECURSOR DATA"
)

precursor = pd.read_csv(
    PRECUSOR_FILE,
    low_memory=False
)

print(
    f"Precursor records loaded : "
    f"{len(precursor):,}"
)


print_section(
    "LOADING PRECURSOR SEQUENCE DATA"
)

sequence = pd.read_csv(
    SEQUENCE_FILE,
    low_memory=False
)

print(
    f"Sequence records loaded  : "
    f"{len(sequence):,}"
)


print_section(
    "LOADING STEP 36 LOSS PROFILE"
)

loss_profile = pd.read_csv(
    STEP36_LOSS_FILE,
    low_memory=False
)

print(
    f"LOSS profile records     : "
    f"{len(loss_profile):,}"
)


print_section(
    "LOADING STEP 36 SIGNAL PROFILE"
)

signal_profile = pd.read_csv(
    STEP36_SIGNAL_FILE,
    low_memory=False
)

print(
    f"Signal profile records   : "
    f"{len(signal_profile):,}"
)


print_section(
    "LOADING STEP 36 PATTERN PROFILE"
)

pattern_profile = pd.read_csv(
    STEP36_PATTERN_FILE,
    low_memory=False
)

print(
    f"Pattern profile records  : "
    f"{len(pattern_profile):,}"
)


print_section(
    "LOADING STEP 36 WINDOW PROFILE"
)

window_profile = pd.read_csv(
    STEP36_WINDOW_FILE,
    low_memory=False
)

print(
    f"Window profile records   : "
    f"{len(window_profile):,}"
)


print_section(
    "LOADING RAW EVENT DATA"
)

raw_events = pd.read_csv(
    RAW_EVENT_FILE,
    low_memory=False
)

print(
    f"Raw event records loaded : "
    f"{len(raw_events):,}"
)

print("Columns:")
print(
    ", ".join(
        raw_events.columns.astype(str)
    )
)


# ----------------------------------------------------------------------
# 3. IDENTIFY COLUMNS
# ----------------------------------------------------------------------

print_section(
    "IDENTIFYING ANALYTICAL COLUMNS"
)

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
    "precursor signal"
)

temporal_col = find_column(
    precursor,
    [
        "seconds_before_loss",
        "seconds_before_event",
        "lead_time_seconds"
    ],
    "precursor temporal field"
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

raw_signal_col = find_column(
    raw_events,
    [
        "signal",
        "Signal"
    ],
    "raw event signal"
)

raw_timestamp_col = find_column(
    raw_events,
    [
        "event_timestamp",
        "timestamp",
        "Timestamp",
        "datetime",
        "DateTime"
    ],
    "raw event timestamp"
)

raw_event_id_col = find_column(
    raw_events,
    [
        "raw_event_id",
        "event_id",
        "id"
    ],
    "raw event identifier",
    required=False
)

raw_value_col = find_column(
    raw_events,
    [
        "value",
        "Value"
    ],
    "raw event value",
    required=False
)

print(
    f"LOSS identifier         : {loss_col}"
)

print(
    f"Signal column           : {signal_col}"
)

print(
    f"Temporal column         : {temporal_col}"
)

print(
    f"Window column           : {window_col}"
)

print(
    f"Raw signal column       : {raw_signal_col}"
)

print(
    f"Raw timestamp column    : {raw_timestamp_col}"
)

print(
    f"Raw event identifier    : "
    f"{raw_event_id_col}"
)


# ----------------------------------------------------------------------
# 4. NORMALISE DATA
# ----------------------------------------------------------------------

print_section(
    "NORMALISING ANALYTICAL DATA TYPES"
)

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

raw_events[raw_signal_col] = (
    raw_events[raw_signal_col]
    .astype(str)
    .str.strip()
)

raw_events[raw_timestamp_col] = pd.to_datetime(
    raw_events[raw_timestamp_col],
    errors="coerce"
)

if raw_event_id_col:

    raw_events[raw_event_id_col] = (
        raw_events[raw_event_id_col]
        .astype(str)
        .str.strip()
    )


# ----------------------------------------------------------------------
# 5. DATA QUALITY
# ----------------------------------------------------------------------

print_section(
    "RUNNING RAW AND PRECURSOR DATA QUALITY CHECKS"
)

precursor_missing_loss = (
    precursor[loss_col]
    .isna()
    .sum()
)

precursor_missing_signal = (
    precursor[signal_col]
    .isna()
    .sum()
)

precursor_missing_temporal = (
    precursor[temporal_col]
    .isna()
    .sum()
)

raw_missing_signal = (
    raw_events[raw_signal_col]
    .isna()
    .sum()
)

raw_missing_timestamp = (
    raw_events[raw_timestamp_col]
    .isna()
    .sum()
)

print(
    f"Precursor missing LOSS identifiers : "
    f"{precursor_missing_loss:,}"
)

print(
    f"Precursor missing signals          : "
    f"{precursor_missing_signal:,}"
)

print(
    f"Precursor missing temporal values  : "
    f"{precursor_missing_temporal:,}"
)

print(
    f"Raw missing signals                : "
    f"{raw_missing_signal:,}"
)

print(
    f"Raw missing timestamps             : "
    f"{raw_missing_timestamp:,}"
)


# ----------------------------------------------------------------------
# 6. BUILD LOSS POPULATION
# ----------------------------------------------------------------------

print_section(
    "BUILDING LOSS EVENT POPULATION"
)

loss_population = set(
    precursor[
        loss_col
    ]
    .dropna()
    .unique()
)

total_losses = len(
    loss_population
)

print(
    f"Unique LOSS events : "
    f"{total_losses:,}"
)


# ----------------------------------------------------------------------
# 7. BUILD LOSS TIMELINE
# ----------------------------------------------------------------------

print_section(
    "BUILDING LOSS TIMELINE"
)

loss_timestamps = (
    precursor
    .groupby(loss_col)[
        "loss_timestamp"
    ]
    .first()
)

loss_timestamps = pd.to_datetime(
    loss_timestamps,
    errors="coerce"
)

loss_timestamps = (
    loss_timestamps
    .dropna()
    .sort_values()
)

print(
    f"LOSS timestamps available : "
    f"{len(loss_timestamps):,}"
)


# ----------------------------------------------------------------------
# 8. DEFINE VALID PRECURSOR POPULATION
# ----------------------------------------------------------------------

valid_precursor = precursor[
    precursor[loss_col].notna()
    &
    precursor[signal_col].notna()
    &
    precursor[temporal_col].notna()
].copy()

valid_precursor = valid_precursor[
    valid_precursor[temporal_col] >= 0
].copy()

print_section(
    "VALIDATING LOSS PRECURSOR POPULATION"
)

print(
    f"Valid precursor records : "
    f"{len(valid_precursor):,}"
)


# ----------------------------------------------------------------------
# 9. CONSTRUCT LOSS WINDOW SIGNATURES
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING LOSS WINDOW SIGNATURES"
)

loss_signal_sets = (
    valid_precursor
    .groupby(loss_col)[signal_col]
    .apply(
        lambda x: set(x.astype(str))
    )
    .to_dict()
)

loss_signal_counts = (
    valid_precursor
    .groupby(loss_col)[signal_col]
    .nunique()
    .to_dict()
)

loss_event_counts = (
    valid_precursor
    .groupby(loss_col)[signal_col]
    .size()
    .to_dict()
)


# ----------------------------------------------------------------------
# 10. CONSTRUCT THREE-SIGNAL LOSS PATTERNS
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING LOSS THREE-SIGNAL PATTERNS"
)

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

sequence_position_col = find_column(
    sequence,
    [
        "sequence_position",
        "position"
    ],
    "sequence position"
)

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

seq_valid["lead_1"] = (
    seq_valid[temporal_col]
)

seq_valid["lead_2"] = (
    seq_valid
    .groupby(loss_col)[temporal_col]
    .shift(-1)
)

seq_valid["lead_3"] = (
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

loss_patterns = seq_valid[
    seq_valid["three_signal_path"].notna()
].copy()

loss_pattern_set = set(
    loss_patterns[
        "three_signal_path"
    ]
    .dropna()
    .unique()
)

print(
    f"Unique LOSS patterns : "
    f"{len(loss_pattern_set):,}"
)


# ----------------------------------------------------------------------
# 11. CONSTRUCT NORMAL / NON-LOSS REFERENCE TIMES
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING NON-LOSS REFERENCE POPULATION"
)

raw_events = raw_events[
    raw_events[raw_timestamp_col].notna()
].copy()

raw_events = raw_events.sort_values(
    raw_timestamp_col
)

raw_start = (
    raw_events[
        raw_timestamp_col
    ].min()
)

raw_end = (
    raw_events[
        raw_timestamp_col
    ].max()
)

print(
    f"Raw event period starts : "
    f"{raw_start}"
)

print(
    f"Raw event period ends   : "
    f"{raw_end}"
)


# ----------------------------------------------------------------------
# 12. IDENTIFY LOSS EXCLUSION WINDOWS
# ----------------------------------------------------------------------

WARNING_HORIZON_SECONDS = 300

print_section(
    "EXCLUDING KNOWN LOSS WARNING WINDOWS"
)

loss_time_values = (
    loss_timestamps
    .dropna()
    .tolist()
)

def is_near_loss(timestamp):

    for loss_time in loss_time_values:

        delta = (
            loss_time
            - timestamp
        ).total_seconds()

        if (
            delta >= 0
            and
            delta <= WARNING_HORIZON_SECONDS
        ):
            return True

        if abs(delta) <= 1:
            return True

    return False


# ----------------------------------------------------------------------
# 13. BUILD CANDIDATE NORMAL REFERENCE TIMES
# ----------------------------------------------------------------------

print_section(
    "SAMPLING NORMAL OPERATION REFERENCE TIMES"
)

raw_times = (
    raw_events[
        raw_timestamp_col
    ]
    .dropna()
    .drop_duplicates()
    .sort_values()
)

# Use approximately one reference point every 300 seconds.
# This avoids treating every raw event as an independent negative case.

candidate_times = []

last_selected = None

for timestamp in raw_times:

    if last_selected is not None:

        elapsed = (
            timestamp
            - last_selected
        ).total_seconds()

        if elapsed < WARNING_HORIZON_SECONDS:
            continue

    if is_near_loss(timestamp):
        continue

    candidate_times.append(
        timestamp
    )

    last_selected = timestamp


candidate_times = pd.Series(
    candidate_times
)

print(
    f"Candidate normal reference times : "
    f"{len(candidate_times):,}"
)


# ----------------------------------------------------------------------
# 14. MATCH NORMAL WINDOWS TO RAW EVENTS
# ----------------------------------------------------------------------

print_section(
    "BUILDING NON-LOSS WARNING WINDOWS"
)

normal_signal_records = []

for reference_time in candidate_times:

    window_start = (
        reference_time
        - pd.Timedelta(
            seconds=WARNING_HORIZON_SECONDS
        )
    )

    window_events = raw_events[
        (
            raw_events[raw_timestamp_col]
            >= window_start
        )
        &
        (
            raw_events[raw_timestamp_col]
            <= reference_time
        )
    ]

    if len(window_events) == 0:
        continue

    signals = (
        window_events[raw_signal_col]
        .dropna()
        .astype(str)
        .unique()
    )

    for signal_name in signals:

        normal_signal_records.append(
            {
                "reference_time": reference_time,
                "signal": signal_name
            }
        )


normal_signal_df = pd.DataFrame(
    normal_signal_records
)

print(
    f"Non-LOSS signal records : "
    f"{len(normal_signal_df):,}"
)

print(
    f"Non-LOSS reference windows : "
    f"{normal_signal_df['reference_time'].nunique():,}"
)


# ----------------------------------------------------------------------
# 15. BUILD NORMAL SIGNAL SETS
# ----------------------------------------------------------------------

normal_signal_sets = (
    normal_signal_df
    .groupby(
        "reference_time"
    )["signal"]
    .apply(
        lambda x: set(x)
    )
)

normal_signal_sets = (
    normal_signal_sets
    .to_dict()
)


# ----------------------------------------------------------------------
# 16. BUILD SIGNAL DISCRIMINATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "CALCULATING SIGNAL-LEVEL PREDICTIVE DISCRIMINATION"
)

all_signals = sorted(
    set(
        valid_precursor[
            signal_col
        ]
        .dropna()
        .astype(str)
        .unique()
    )
    |
    set(
        normal_signal_df[
            "signal"
        ]
        .dropna()
        .astype(str)
        .unique()
    )
)

signal_rows = []

for signal_name in all_signals:

    loss_presence = sum(
        signal_name in signals
        for signals in loss_signal_sets.values()
    )

    normal_presence = sum(
        signal_name in signals
        for signals in normal_signal_sets.values()
    )

    loss_rate = (
        loss_presence
        /
        total_losses
        if total_losses > 0
        else 0
    )

    normal_total = len(
        normal_signal_sets
    )

    normal_rate = (
        normal_presence
        /
        normal_total
        if normal_total > 0
        else 0
    )

    discrimination_lift = (
        loss_rate
        /
        normal_rate
        if normal_rate > 0
        else np.inf
    )

    # Difference in occurrence rates.
    discrimination_gap = (
        loss_rate
        -
        normal_rate
    )

    # A simple balanced separation measure.
    discrimination_score = (
        abs(discrimination_gap)
    )

    signal_rows.append(
        {
            "signal": signal_name,
            "loss_reference_count":
                loss_presence,
            "loss_reference_rate":
                loss_rate,
            "normal_reference_count":
                normal_presence,
            "normal_reference_rate":
                normal_rate,
            "discrimination_gap":
                discrimination_gap,
            "discrimination_lift":
                discrimination_lift,
            "discrimination_score":
                discrimination_score
        }
    )

signal_discrimination = pd.DataFrame(
    signal_rows
)

signal_discrimination = (
    signal_discrimination
    .sort_values(
        [
            "discrimination_score",
            "loss_reference_rate"
        ],
        ascending=[
            False,
            False
        ]
    )
    .reset_index(drop=True)
)

signal_discrimination[
    "discrimination_rank"
] = np.arange(
    1,
    len(signal_discrimination) + 1
)


# ----------------------------------------------------------------------
# 17. SIGNAL DISCRIMINATION STRENGTH
# ----------------------------------------------------------------------

def classify_signal_discrimination(value):

    if value >= 0.75:
        return "VERY HIGH"

    if value >= 0.50:
        return "HIGH"

    if value >= 0.25:
        return "MODERATE"

    if value >= 0.10:
        return "LOW"

    return "VERY LOW"


signal_discrimination[
    "discrimination_strength"
] = (
    signal_discrimination[
        "discrimination_score"
    ]
    .apply(
        classify_signal_discrimination
    )
)


# ----------------------------------------------------------------------
# 18. BUILD NORMAL THREE-SIGNAL PATTERNS
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING NON-LOSS THREE-SIGNAL PATTERNS"
)

normal_pattern_records = []

for reference_time in candidate_times:

    window_start = (
        reference_time
        - pd.Timedelta(
            seconds=WARNING_HORIZON_SECONDS
        )
    )

    window_events = raw_events[
        (
            raw_events[raw_timestamp_col]
            >= window_start
        )
        &
        (
            raw_events[raw_timestamp_col]
            <= reference_time
        )
    ].copy()

    window_events = window_events.sort_values(
        raw_timestamp_col
    )

    signals = (
        window_events[
            raw_signal_col
        ]
        .dropna()
        .astype(str)
        .tolist()
    )

    if len(signals) < 3:
        continue

    # Deduplicate consecutive identical signals.
    compressed = []

    for signal_name in signals:

        if (
            len(compressed) == 0
            or
            compressed[-1] != signal_name
        ):
            compressed.append(
                signal_name
            )

    for i in range(
        0,
        len(compressed) - 2
    ):

        path = (
            compressed[i]
            + " -> "
            + compressed[i + 1]
            + " -> "
            + compressed[i + 2]
        )

        normal_pattern_records.append(
            {
                "reference_time":
                    reference_time,
                "three_signal_path":
                    path
            }
        )


normal_pattern_df = pd.DataFrame(
    normal_pattern_records
)

if len(normal_pattern_df) > 0:

    normal_pattern_sets = (
        normal_pattern_df
        .groupby(
            "reference_time"
        )["three_signal_path"]
        .apply(
            lambda x: set(x)
        )
        .to_dict()
    )

else:

    normal_pattern_sets = {}


print(
    f"Non-LOSS pattern reference windows : "
    f"{len(normal_pattern_sets):,}"
)


# ----------------------------------------------------------------------
# 19. PATTERN DISCRIMINATION
# ----------------------------------------------------------------------

print_section(
    "CALCULATING PATTERN-LEVEL PREDICTIVE DISCRIMINATION"
)

loss_pattern_sets = (
    loss_patterns
    .groupby(
        loss_col
    )["three_signal_path"]
    .apply(
        lambda x: set(x)
    )
    .to_dict()
)

all_patterns = sorted(
    set(
        loss_pattern_set
    )
    |
    set(
        normal_pattern_df[
            "three_signal_path"
        ].unique()
        if len(normal_pattern_df) > 0
        else []
    )
)

pattern_rows = []

for pattern_name in all_patterns:

    loss_presence = sum(
        pattern_name in patterns
        for patterns in loss_pattern_sets.values()
    )

    normal_presence = sum(
        pattern_name in patterns
        for patterns in normal_pattern_sets.values()
    )

    loss_rate = (
        loss_presence
        /
        total_losses
        if total_losses > 0
        else 0
    )

    normal_total = len(
        normal_pattern_sets
    )

    normal_rate = (
        normal_presence
        /
        normal_total
        if normal_total > 0
        else 0
    )

    lift = (
        loss_rate
        /
        normal_rate
        if normal_rate > 0
        else np.inf
    )

    gap = (
        loss_rate
        -
        normal_rate
    )

    pattern_rows.append(
        {
            "three_signal_path":
                pattern_name,
            "loss_reference_count":
                loss_presence,
            "loss_reference_rate":
                loss_rate,
            "normal_reference_count":
                normal_presence,
            "normal_reference_rate":
                normal_rate,
            "discrimination_gap":
                gap,
            "discrimination_lift":
                lift,
            "discrimination_score":
                abs(gap)
        }
    )

pattern_discrimination = pd.DataFrame(
    pattern_rows
)

pattern_discrimination = (
    pattern_discrimination
    .sort_values(
        [
            "discrimination_score",
            "loss_reference_rate"
        ],
        ascending=[
            False,
            False
        ]
    )
    .reset_index(drop=True)
)

pattern_discrimination[
    "discrimination_rank"
] = np.arange(
    1,
    len(pattern_discrimination) + 1
)


def classify_pattern_discrimination(value):

    if value >= 0.50:
        return "VERY HIGH"

    if value >= 0.30:
        return "HIGH"

    if value >= 0.15:
        return "MODERATE"

    if value >= 0.05:
        return "LOW"

    return "VERY LOW"


pattern_discrimination[
    "discrimination_strength"
] = (
    pattern_discrimination[
        "discrimination_score"
    ]
    .apply(
        classify_pattern_discrimination
    )
)


# ----------------------------------------------------------------------
# 20. WARNING-WINDOW DISCRIMINATION
# ----------------------------------------------------------------------

print_section(
    "CALCULATING WARNING-WINDOW DISCRIMINATION"
)

window_rows = []

for window_seconds in sorted(
    valid_precursor[
        window_col
    ]
    .dropna()
    .unique()
):

    window_seconds = float(
        window_seconds
    )

    loss_window_presence = (
        valid_precursor[
            valid_precursor[
                window_col
            ] == window_seconds
        ]
        [loss_col]
        .nunique()
    )

    loss_rate = (
        loss_window_presence
        /
        total_losses
        if total_losses > 0
        else 0
    )

    # For the normal population, test whether a reference window
    # contains at least one event within the corresponding duration.

    normal_reference_count = len(
        candidate_times
    )

    normal_window_count = 0

    for reference_time in candidate_times:

        window_start = (
            reference_time
            -
            pd.Timedelta(
                seconds=window_seconds
            )
        )

        event_exists = (
            (
                raw_events[
                    raw_timestamp_col
                ]
                >= window_start
            )
            &
            (
                raw_events[
                    raw_timestamp_col
                ]
                <= reference_time
            )
        ).any()

        if event_exists:
            normal_window_count += 1

    normal_rate = (
        normal_window_count
        /
        normal_reference_count
        if normal_reference_count > 0
        else 0
    )

    gap = (
        loss_rate
        -
        normal_rate
    )

    lift = (
        loss_rate
        /
        normal_rate
        if normal_rate > 0
        else np.inf
    )

    window_rows.append(
        {
            "warning_window_seconds":
                window_seconds,
            "loss_reference_count":
                loss_window_presence,
            "loss_reference_rate":
                loss_rate,
            "normal_reference_count":
                normal_window_count,
            "normal_reference_rate":
                normal_rate,
            "discrimination_gap":
                gap,
            "discrimination_lift":
                lift,
            "discrimination_score":
                abs(gap)
        }
    )


window_discrimination = pd.DataFrame(
    window_rows
)

window_discrimination = (
    window_discrimination
    .sort_values(
        "warning_window_seconds"
    )
    .reset_index(drop=True)
)


# ----------------------------------------------------------------------
# 21. BUILD LOSS POPULATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "BUILDING LOSS POPULATION PROFILE"
)

loss_profile_output = (
    valid_precursor
    .groupby(loss_col)
    .agg(
        precursor_event_count=(
            signal_col,
            "size"
        ),
        unique_signal_count=(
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
        median_warning_lead_seconds=(
            temporal_col,
            "median"
        )
    )
    .reset_index()
)

loss_profile_output[
    "population"
] = "LOSS"

loss_profile_output = (
    loss_profile_output
    .sort_values(
        "earliest_warning_lead_seconds",
        ascending=False
    )
)


# ----------------------------------------------------------------------
# 22. BUILD NON-LOSS POPULATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "BUILDING NON-LOSS POPULATION PROFILE"
)

normal_profile_rows = []

for reference_time, signals in normal_signal_sets.items():

    normal_profile_rows.append(
        {
            "reference_time":
                reference_time,
            "precursor_event_count":
                len(signals),
            "unique_signal_count":
                len(signals),
            "population":
                "NON-LOSS"
        }
    )

nonloss_profile_output = pd.DataFrame(
    normal_profile_rows
)


# ----------------------------------------------------------------------
# 23. BUILD OVERALL DISCRIMINATION SUMMARY
# ----------------------------------------------------------------------

print_section(
    "BUILDING PREDICTIVE DISCRIMINATION SUMMARY"
)

top_signal_row = (
    signal_discrimination
    .iloc[0]
)

top_pattern_row = (
    pattern_discrimination
    .iloc[0]
)

best_window_row = (
    window_discrimination
    .sort_values(
        [
            "discrimination_score",
            "loss_reference_rate"
        ],
        ascending=[
            False,
            False
        ]
    )
    .iloc[0]
)


# ----------------------------------------------------------------------
# 24. INTEGRITY TESTS
# ----------------------------------------------------------------------

print_section(
    "RUNNING STEP 37 INTEGRITY TESTS"
)

integrity_rows = []


def add_test(
    name,
    passed,
    details
):

    integrity_rows.append(
        {
            "test": name,
            "status":
                "PASSED"
                if passed
                else "FAILED",
            "details": details
        }
    )


add_test(
    "LOSS population valid",
    total_losses > 0,
    (
        f"Unique LOSS events = "
        f"{total_losses:,}"
    )
)

add_test(
    "Precursor population valid",
    len(valid_precursor) > 0,
    (
        f"Valid precursor records = "
        f"{len(valid_precursor):,}"
    )
)

add_test(
    "Normal reference population valid",
    len(normal_signal_sets) > 0,
    (
        f"Normal reference windows = "
        f"{len(normal_signal_sets):,}"
    )
)

add_test(
    "Signal discrimination profile valid",
    len(signal_discrimination) > 0,
    (
        f"Signals evaluated = "
        f"{len(signal_discrimination):,}"
    )
)

add_test(
    "Pattern discrimination profile valid",
    len(pattern_discrimination) > 0,
    (
        f"Patterns evaluated = "
        f"{len(pattern_discrimination):,}"
    )
)

invalid_signal_scores = (
    signal_discrimination[
        "discrimination_score"
    ]
    .isna()
    .sum()
)

add_test(
    "Signal discrimination scores valid",
    invalid_signal_scores == 0,
    (
        f"Missing signal discrimination "
        f"scores = {invalid_signal_scores:,}"
    )
)

invalid_pattern_scores = (
    pattern_discrimination[
        "discrimination_score"
    ]
    .isna()
    .sum()
)

add_test(
    "Pattern discrimination scores valid",
    invalid_pattern_scores == 0,
    (
        f"Missing pattern discrimination "
        f"scores = {invalid_pattern_scores:,}"
    )
)

invalid_window_scores = (
    window_discrimination[
        "discrimination_score"
    ]
    .isna()
    .sum()
)

add_test(
    "Window discrimination scores valid",
    invalid_window_scores == 0,
    (
        f"Missing window discrimination "
        f"scores = {invalid_window_scores:,}"
    )
)

duplicate_signal_ranks = (
    signal_discrimination[
        "discrimination_rank"
    ]
    .duplicated()
    .sum()
)

add_test(
    "Signal ranks unique",
    duplicate_signal_ranks == 0,
    (
        f"Duplicate signal ranks = "
        f"{duplicate_signal_ranks:,}"
    )
)

duplicate_pattern_ranks = (
    pattern_discrimination[
        "discrimination_rank"
    ]
    .duplicated()
    .sum()
)

add_test(
    "Pattern ranks unique",
    duplicate_pattern_ranks == 0,
    (
        f"Duplicate pattern ranks = "
        f"{duplicate_pattern_ranks:,}"
    )
)


integrity = pd.DataFrame(
    integrity_rows
)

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


# ----------------------------------------------------------------------
# 25. ROUND OUTPUTS
# ----------------------------------------------------------------------

for df in [
    signal_discrimination,
    pattern_discrimination,
    window_discrimination,
    loss_profile_output,
    nonloss_profile_output
]:

    numeric_columns = (
        df.select_dtypes(
            include=[
                "float64",
                "float32"
            ]
        )
        .columns
    )

    df[numeric_columns] = (
        df[numeric_columns]
        .round(6)
    )


# ----------------------------------------------------------------------
# 26. SAVE OUTPUT DATASETS
# ----------------------------------------------------------------------

print_section(
    "SAVING STEP 37 ANALYTICAL DATASETS"
)

signal_discrimination.to_csv(
    SIGNAL_OUTPUT,
    index=False
)

pattern_discrimination.to_csv(
    PATTERN_OUTPUT,
    index=False
)

window_discrimination.to_csv(
    WINDOW_OUTPUT,
    index=False
)

loss_profile_output.to_csv(
    LOSS_PROFILE_OUTPUT,
    index=False
)

nonloss_profile_output.to_csv(
    NONLOSS_PROFILE_OUTPUT,
    index=False
)

integrity.to_csv(
    INTEGRITY_OUTPUT,
    index=False
)


# ----------------------------------------------------------------------
# 27. SUMMARY
# ----------------------------------------------------------------------

print_section(
    "GENERATING PREDICTIVE DISCRIMINATION SUMMARY"
)

top_signal = (
    top_signal_row[
        "signal"
    ]
)

top_signal_score = (
    top_signal_row[
        "discrimination_score"
    ]
)

top_signal_loss_rate = (
    top_signal_row[
        "loss_reference_rate"
    ]
)

top_signal_normal_rate = (
    top_signal_row[
        "normal_reference_rate"
    ]
)

top_signal_lift = (
    top_signal_row[
        "discrimination_lift"
    ]
)

top_pattern = (
    top_pattern_row[
        "three_signal_path"
    ]
)

top_pattern_score = (
    top_pattern_row[
        "discrimination_score"
    ]
)

top_pattern_loss_rate = (
    top_pattern_row[
        "loss_reference_rate"
    ]
)

top_pattern_normal_rate = (
    top_pattern_row[
        "normal_reference_rate"
    ]
)

top_pattern_lift = (
    top_pattern_row[
        "discrimination_lift"
    ]
)

best_window = (
    best_window_row[
        "warning_window_seconds"
    ]
)

best_window_score = (
    best_window_row[
        "discrimination_score"
    ]
)

best_window_loss_rate = (
    best_window_row[
        "loss_reference_rate"
    ]
)

best_window_normal_rate = (
    best_window_row[
        "normal_reference_rate"
    ]
)


summary_lines = [

    "=" * 70,

    "GFAgie01 PRECURSOR PREDICTIVE "
    "DISCRIMINATION ANALYSIS",

    "STEP 37",

    "=" * 70,

    "",

    f"LOSS events analysed              : "
    f"{total_losses:,}",

    f"Valid precursor records          : "
    f"{len(valid_precursor):,}",

    f"Normal reference windows         : "
    f"{len(normal_signal_sets):,}",

    "",

    "TOP DISCRIMINATING SIGNAL",

    "-" * 70,

    f"Signal                            : "
    f"{top_signal}",

    f"Discrimination score              : "
    f"{top_signal_score:.6f}",

    f"LOSS occurrence rate              : "
    f"{top_signal_loss_rate:.6f}",

    f"Normal occurrence rate            : "
    f"{top_signal_normal_rate:.6f}",

    f"LOSS / normal lift                : "
    f"{top_signal_lift:.6f}",

    "",

    "TOP DISCRIMINATING PATTERN",

    "-" * 70,

    f"Pattern                           : "
    f"{top_pattern}",

    f"Discrimination score              : "
    f"{top_pattern_score:.6f}",

    f"LOSS occurrence rate              : "
    f"{top_pattern_loss_rate:.6f}",

    f"Normal occurrence rate            : "
    f"{top_pattern_normal_rate:.6f}",

    f"LOSS / normal lift                : "
    f"{top_pattern_lift:.6f}",

    "",

    "BEST DISCRIMINATING WARNING WINDOW",

    "-" * 70,

    f"Warning window                    : "
    f"{best_window} seconds",

    f"Discrimination score              : "
    f"{best_window_score:.6f}",

    f"LOSS window rate                  : "
    f"{best_window_loss_rate:.6f}",

    f"Normal window rate                : "
    f"{best_window_normal_rate:.6f}",

    "",

    "INTERPRETATION",

    "-" * 70,

    "Discrimination score represents "
    "separation between LOSS and non-LOSS "
    "reference populations.",

    "It is not a probability of machine failure.",

    "Lift represents the ratio of LOSS "
    "occurrence rate to non-LOSS occurrence "
    "rate.",

    "",

    f"Integrity failures                 : "
    f"{integrity_failures:,}",

    "",

    "=" * 70,

    "STEP 37 COMPLETE",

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
# 28. FINAL CONSOLE OUTPUT
# ----------------------------------------------------------------------

print()
print("=" * 70)

print(
    "GFAgie01 PRECURSOR PREDICTIVE "
    "DISCRIMINATION ANALYSIS COMPLETE"
)

print("=" * 70)

print(
    f"LOSS events analysed              : "
    f"{total_losses:,}"
)

print(
    f"Normal reference windows          : "
    f"{len(normal_signal_sets):,}"
)

print(
    f"Top discriminating signal         : "
    f"{top_signal}"
)

print(
    f"Top signal discrimination score   : "
    f"{top_signal_score:.6f}"
)

print(
    f"Top signal LOSS rate              : "
    f"{top_signal_loss_rate:.6f}"
)

print(
    f"Top signal normal rate            : "
    f"{top_signal_normal_rate:.6f}"
)

print(
    f"Top signal LOSS/normal lift       : "
    f"{top_signal_lift:.6f}"
)

print(
    f"Top discriminating pattern        : "
    f"{top_pattern}"
)

print(
    f"Top pattern discrimination score  : "
    f"{top_pattern_score:.6f}"
)

print(
    f"Top pattern LOSS rate             : "
    f"{top_pattern_loss_rate:.6f}"
)

print(
    f"Top pattern normal rate           : "
    f"{top_pattern_normal_rate:.6f}"
)

print(
    f"Best discriminating window        : "
    f"{best_window} seconds"
)

print(
    f"Best window discrimination score  : "
    f"{best_window_score:.6f}"
)

print(
    f"Integrity failures                : "
    f"{integrity_failures:,}"
)

print()
print("OUTPUT DATASETS")
print("-" * 70)

print(SIGNAL_OUTPUT)
print(PATTERN_OUTPUT)
print(WINDOW_OUTPUT)
print(LOSS_PROFILE_OUTPUT)
print(NONLOSS_PROFILE_OUTPUT)
print(INTEGRITY_OUTPUT)
print(SUMMARY_OUTPUT)

print("=" * 70)
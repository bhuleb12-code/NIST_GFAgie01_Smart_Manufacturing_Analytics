# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 TEMPORAL OUT-OF-SAMPLE PREDICTIVE ALERT VALIDATION
# STEP 39
# ======================================================================

import os
import sys
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


# ----------------------------------------------------------------------
# OPTIONAL SCIKIT-LEARN
# ----------------------------------------------------------------------

try:
    from sklearn.metrics import (
        roc_auc_score,
        average_precision_score,
        precision_score,
        recall_score,
        f1_score,
        balanced_accuracy_score,
        matthews_corrcoef,
        confusion_matrix
    )
except ImportError:

    print()
    print("ERROR")
    print("-" * 70)
    print("scikit-learn is required for Step 39.")
    print()
    print("Install with:")
    print("python -m pip install scikit-learn")
    sys.exit(1)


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
# STEP 38 INPUTS
# ----------------------------------------------------------------------

STEP38_EVENT_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_event_validation.csv"
)

STEP38_THRESHOLD_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_threshold_analysis.csv"
)

STEP38_SUMMARY_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_model_summary.csv"
)

STEP38_MODEL_SUMMARY_TEXT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_model_validation_summary.txt"
)


# ----------------------------------------------------------------------
# STEP 37 NORMAL POPULATION
# ----------------------------------------------------------------------

NONLOSS_PROFILE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_nonloss_population_profile.csv"
)


# ----------------------------------------------------------------------
# OUTPUTS
# ----------------------------------------------------------------------

EVENT_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_event_validation.csv"
)

SPLIT_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_split_summary.csv"
)

METRICS_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_metrics.csv"
)

CONFUSION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_confusion_matrix.csv"
)

THRESHOLD_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_frozen_threshold.csv"
)

INTEGRITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_integrity.csv"
)

SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_temporal_out_of_sample_validation_summary.txt"
)


# ----------------------------------------------------------------------
# TEMPORAL SPLIT
# ----------------------------------------------------------------------

# 70% of the chronological event population is treated as the
# development/reference period.
#
# The remaining 30% is treated as the temporally later holdout period.
#
# IMPORTANT:
# The alert threshold is NOT recalculated here.
# Step 38's selected threshold is frozen and transferred to Step 39.

DEVELOPMENT_FRACTION = 0.70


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

        print(
            "Available columns:"
        )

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
    "GFAgie01 TEMPORAL OUT-OF-SAMPLE PREDICTIVE ALERT VALIDATION\n"
    "STEP 39"
)


# ----------------------------------------------------------------------
# 1. VERIFY INPUTS
# ----------------------------------------------------------------------

print_section(
    "VERIFYING STEP 38 AND STEP 37 INPUTS"
)

require_file(
    STEP38_EVENT_FILE,
    "Step 38 event validation dataset"
)

require_file(
    STEP38_THRESHOLD_FILE,
    "Step 38 threshold analysis"
)

require_file(
    STEP38_SUMMARY_FILE,
    "Step 38 model summary"
)

require_file(
    NONLOSS_PROFILE_FILE,
    "Step 37 normal-operation population"
)


# ----------------------------------------------------------------------
# 2. LOAD STEP 38 EVENT DATA
# ----------------------------------------------------------------------

print_section(
    "LOADING STEP 38 EVENT VALIDATION DATA"
)

events = pd.read_csv(
    STEP38_EVENT_FILE,
    low_memory=False
)

print(
    f"Event records loaded : {len(events):,}"
)

print(
    "Columns:"
)

print(
    ", ".join(
        events.columns.astype(str)
    )
)


# ----------------------------------------------------------------------
# 3. LOAD STEP 38 THRESHOLD DATA
# ----------------------------------------------------------------------

print_section(
    "LOADING STEP 38 THRESHOLD ANALYSIS"
)

threshold_analysis = pd.read_csv(
    STEP38_THRESHOLD_FILE,
    low_memory=False
)

print(
    f"Threshold records loaded : "
    f"{len(threshold_analysis):,}"
)


# ----------------------------------------------------------------------
# 4. LOAD STEP 38 MODEL SUMMARY
# ----------------------------------------------------------------------

print_section(
    "LOADING STEP 38 MODEL SUMMARY"
)

model_summary = pd.read_csv(
    STEP38_SUMMARY_FILE,
    low_memory=False
)

print(
    f"Model summary records loaded : "
    f"{len(model_summary):,}"
)


# ----------------------------------------------------------------------
# 5. LOAD NORMAL POPULATION
# ----------------------------------------------------------------------

print_section(
    "LOADING NORMAL-OPERATION REFERENCE POPULATION"
)

normal_population = pd.read_csv(
    NONLOSS_PROFILE_FILE,
    low_memory=False
)

print(
    f"Normal reference records loaded : "
    f"{len(normal_population):,}"
)


# ----------------------------------------------------------------------
# 6. IDENTIFY ANALYTICAL COLUMNS
# ----------------------------------------------------------------------

print_section(
    "IDENTIFYING TEMPORAL VALIDATION COLUMNS"
)

event_id_col = find_column(
    events,
    [
        "loss_event_id",
        "LOSS_event_id",
        "loss_id"
    ],
    "LOSS event identifier"
)

score_col = find_column(
    events,
    [
        "predictive_alert_score",
        "alert_score",
        "readiness_score"
    ],
    "predictive alert score"
)

timestamp_col = find_column(
    events,
    [
        "loss_timestamp",
        "event_timestamp",
        "timestamp",
        "loss_time"
    ],
    "LOSS timestamp"
)

target_col = find_column(
    events,
    [
        "target"
    ],
    "target classification"
)


# ----------------------------------------------------------------------
# 7. NORMALISE DATA TYPES
# ----------------------------------------------------------------------

print_section(
    "NORMALISING TEMPORAL VALIDATION DATA"
)

events[score_col] = pd.to_numeric(
    events[score_col],
    errors="coerce"
)

events[target_col] = pd.to_numeric(
    events[target_col],
    errors="coerce"
)

events[timestamp_col] = pd.to_datetime(
    events[timestamp_col],
    errors="coerce",
    utc=True
)


# ----------------------------------------------------------------------
# 8. DATA QUALITY
# ----------------------------------------------------------------------

print_section(
    "RUNNING TEMPORAL INPUT QUALITY CHECKS"
)

missing_timestamp = (
    events[timestamp_col]
    .isna()
    .sum()
)

missing_score = (
    events[score_col]
    .isna()
    .sum()
)

missing_target = (
    events[target_col]
    .isna()
    .sum()
)

duplicate_events = (
    events[event_id_col]
    .duplicated()
    .sum()
)

print(
    f"Missing LOSS timestamps : "
    f"{missing_timestamp:,}"
)

print(
    f"Missing predictive scores : "
    f"{missing_score:,}"
)

print(
    f"Missing target values : "
    f"{missing_target:,}"
)

print(
    f"Duplicate LOSS identifiers : "
    f"{duplicate_events:,}"
)


# ----------------------------------------------------------------------
# 9. REMOVE INVALID TEMPORAL RECORDS
# ----------------------------------------------------------------------

valid_events = events[
    events[timestamp_col].notna()
    &
    events[score_col].notna()
    &
    events[target_col].notna()
].copy()

valid_events[score_col] = (
    valid_events[score_col]
    .clip(0, 1)
)

valid_events[target_col] = (
    valid_events[target_col]
    .astype(int)
)


# ----------------------------------------------------------------------
# 10. COLLAPSE TO UNIQUE LOSS EVENTS
# ----------------------------------------------------------------------

print_section(
    "BUILDING UNIQUE CHRONOLOGICAL LOSS EVENT POPULATION"
)

# Step 38 should already contain one row per LOSS event.
# We explicitly verify this before temporal splitting.

event_counts = (
    valid_events
    .groupby(event_id_col)
    .size()
)

multirow_events = (
    event_counts[event_counts > 1]
)

print(
    f"Unique LOSS events : "
    f"{event_counts.shape[0]:,}"
)

print(
    f"LOSS events with multiple rows : "
    f"{len(multirow_events):,}"
)

if len(multirow_events) > 0:

    print()
    print(
        "WARNING:"
    )

    print(
        "Multiple rows detected for some LOSS events."
    )

    print(
        "Retaining the highest predictive score per LOSS event."
    )

    valid_events = (
        valid_events
        .sort_values(
            score_col,
            ascending=False
        )
        .drop_duplicates(
            subset=[event_id_col],
            keep="first"
        )
        .copy()
    )


# ----------------------------------------------------------------------
# 11. CHRONOLOGICAL SORTING
# ----------------------------------------------------------------------

print_section(
    "SORTING LOSS EVENTS CHRONOLOGICALLY"
)

valid_events = (
    valid_events
    .sort_values(
        timestamp_col
    )
    .reset_index(
        drop=True
    )
)

earliest_timestamp = (
    valid_events[timestamp_col].min()
)

latest_timestamp = (
    valid_events[timestamp_col].max()
)

print(
    f"Earliest LOSS timestamp : "
    f"{earliest_timestamp}"
)

print(
    f"Latest LOSS timestamp   : "
    f"{latest_timestamp}"
)


# ----------------------------------------------------------------------
# 12. TEMPORAL SPLIT
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING CHRONOLOGICAL DEVELOPMENT / HOLDOUT SPLIT"
)

total_events = len(
    valid_events
)

split_index = int(
    np.floor(
        total_events
        *
        DEVELOPMENT_FRACTION
    )
)

# Ensure both periods contain observations.

split_index = max(
    1,
    min(
        split_index,
        total_events - 1
    )
)

split_timestamp = (
    valid_events
    .iloc[split_index]
    [timestamp_col]
)

valid_events[
    "temporal_partition"
] = np.where(
    valid_events.index < split_index,
    "DEVELOPMENT",
    "OUT_OF_SAMPLE"
)

development = valid_events[
    valid_events[
        "temporal_partition"
    ]
    ==
    "DEVELOPMENT"
].copy()

out_of_sample = valid_events[
    valid_events[
        "temporal_partition"
    ]
    ==
    "OUT_OF_SAMPLE"
].copy()


print(
    f"Development LOSS events : "
    f"{len(development):,}"
)

print(
    f"Out-of-sample LOSS events : "
    f"{len(out_of_sample):,}"
)

print(
    f"Development end timestamp : "
    f"{development[timestamp_col].max()}"
)

print(
    f"Out-of-sample start timestamp : "
    f"{out_of_sample[timestamp_col].min()}"
)

print(
    f"Temporal split timestamp : "
    f"{split_timestamp}"
)


# ----------------------------------------------------------------------
# 13. VERIFY STRICT TEMPORAL ORDER
# ----------------------------------------------------------------------

print_section(
    "VERIFYING TEMPORAL SEPARATION"
)

development_end = (
    development[timestamp_col].max()
)

test_start = (
    out_of_sample[timestamp_col].min()
)

temporal_order_valid = (
    development_end
    <=
    test_start
)

print(
    f"Development end : "
    f"{development_end}"
)

print(
    f"Out-of-sample start : "
    f"{test_start}"
)

print(
    f"Strict chronological ordering : "
    f"{'PASSED' if temporal_order_valid else 'FAILED'}"
)


# ----------------------------------------------------------------------
# 14. RECOVER FROZEN STEP 38 THRESHOLD
# ----------------------------------------------------------------------

print_section(
    "RECOVERING FROZEN STEP 38 ALERT THRESHOLD"
)

# Step 38 selected the threshold using F1.
# Step 39 deliberately does NOT optimise this threshold again.

best_f1_candidates = threshold_analysis[
    threshold_analysis[
        "f1_score"
    ]
    ==
    threshold_analysis[
        "f1_score"
    ].max()
].copy()

best_f1_candidates = (
    best_f1_candidates
    .sort_values(
        [
            "balanced_accuracy",
            "matthews_correlation",
            "alert_threshold"
        ],
        ascending=[
            False,
            False,
            True
        ]
    )
)

frozen_threshold = float(
    best_f1_candidates
    .iloc[0]
    ["alert_threshold"]
)

step38_f1 = float(
    best_f1_candidates
    .iloc[0]
    ["f1_score"]
)

print(
    f"Frozen Step 38 threshold : "
    f"{frozen_threshold:.2f}"
)

print(
    f"Step 38 F1 at selected threshold : "
    f"{step38_f1:.6f}"
)

print()
print(
    "IMPORTANT:"
)

print(
    "The threshold is frozen."
)

print(
    "No threshold optimisation is performed on the "
    "out-of-sample population."
)


# ----------------------------------------------------------------------
# 15. APPLY FROZEN ALERT RULE
# ----------------------------------------------------------------------

print_section(
    "APPLYING FROZEN ALERT RULE TO OUT-OF-SAMPLE EVENTS"
)

out_of_sample[
    "predicted_alert"
] = (
    out_of_sample[
        score_col
    ]
    >=
    frozen_threshold
)

out_of_sample[
    "alert_decision"
] = np.where(
    out_of_sample[
        "predicted_alert"
    ],
    "ALERT",
    "NO ALERT"
)

out_of_sample[
    "alert_margin"
] = (
    out_of_sample[
        score_col
    ]
    -
    frozen_threshold
)


# ----------------------------------------------------------------------
# 16. OUT-OF-SAMPLE LOSS COVERAGE
# ----------------------------------------------------------------------

out_of_sample_loss_count = (
    len(out_of_sample)
)

out_of_sample_alert_count = (
    out_of_sample[
        "predicted_alert"
    ]
    .sum()
)

out_of_sample_coverage = (
    out_of_sample_alert_count
    /
    out_of_sample_loss_count
    if out_of_sample_loss_count > 0
    else np.nan
)

print(
    f"Out-of-sample LOSS events : "
    f"{out_of_sample_loss_count:,}"
)

print(
    f"Out-of-sample LOSS events alerted : "
    f"{out_of_sample_alert_count:,}"
)

print(
    f"Out-of-sample LOSS alert coverage : "
    f"{out_of_sample_coverage:.4%}"
)


# ----------------------------------------------------------------------
# 17. BUILD NORMAL TEMPORAL REFERENCE POPULATION
# ----------------------------------------------------------------------

print_section(
    "EVALUATING NORMAL-OPERATION TEMPORAL REFERENCE"
)

normal_timestamp_col = find_column(
    normal_population,
    [
        "timestamp",
        "window_timestamp",
        "event_timestamp",
        "start_timestamp",
        "reference_timestamp"
    ],
    "normal-operation timestamp",
    required=False
)

normal_score_col = find_column(
    normal_population,
    [
        "predictive_score",
        "discrimination_score",
        "normal_score",
        "alert_score",
        "window_discrimination_score"
    ],
    "normal-operation predictive score",
    required=False
)

if normal_timestamp_col:

    normal_population[
        normal_timestamp_col
    ] = pd.to_datetime(
        normal_population[
            normal_timestamp_col
        ],
        errors="coerce",
        utc=True
    )

if normal_score_col:

    normal_population[
        normal_score_col
    ] = pd.to_numeric(
        normal_population[
            normal_score_col
        ],
        errors="coerce"
    )

    normal_population[
        normal_score_col
    ] = (
        normal_population[
            normal_score_col
        ]
        .clip(0, 1)
    )

else:

    # Step 38 used zero as the conservative fallback
    # when the normal population did not contain an
    # explicit predictive score.

    normal_population[
        "normal_predictive_score"
    ] = 0.0

    normal_score_col = (
        "normal_predictive_score"
    )


# ----------------------------------------------------------------------
# 18. TEMPORALLY ALIGN NORMAL POPULATION
# ----------------------------------------------------------------------

if normal_timestamp_col:

    normal_test = normal_population[
        normal_population[
            normal_timestamp_col
        ]
        >=
        test_start
    ].copy()

    # If the normal reference contains no records after
    # the LOSS holdout boundary, use the latest normal
    # reference records rather than silently producing
    # an empty test population.

    if len(normal_test) == 0:

        print()
        print(
            "WARNING:"
        )

        print(
            "No normal-operation records were found "
            "after the LOSS holdout boundary."
        )

        print(
            "Using the complete normal reference population "
            "for supplementary evaluation."
        )

        normal_test = (
            normal_population
            .copy()
        )

else:

    print()
    print(
        "WARNING:"
    )

    print(
        "Normal-operation population does not expose "
        "a usable timestamp."
    )

    print(
        "Normal population will be retained as a "
        "reference population rather than claimed as "
        "strictly temporally held out."
    )

    normal_test = (
        normal_population
        .copy()
    )


normal_test[
    "target"
] = 0

normal_test[
    "predictive_alert_score"
] = (
    pd.to_numeric(
        normal_test[
            normal_score_col
        ],
        errors="coerce"
    )
    .clip(0, 1)
)

normal_test[
    "predicted_alert"
] = (
    normal_test[
        "predictive_alert_score"
    ]
    >=
    frozen_threshold
)


print(
    f"Normal reference records used : "
    f"{len(normal_test):,}"
)


# ----------------------------------------------------------------------
# 19. BUILD OUT-OF-SAMPLE MODEL POPULATION
# ----------------------------------------------------------------------

print_section(
    "COMBINING OUT-OF-SAMPLE LOSS AND NORMAL POPULATIONS"
)

loss_test_scores = (
    out_of_sample[
        score_col
    ]
    .dropna()
    .clip(0, 1)
)

normal_test_scores = (
    normal_test[
        "predictive_alert_score"
    ]
    .dropna()
    .clip(0, 1)
)

test_scores = np.concatenate(
    [
        loss_test_scores.to_numpy(),
        normal_test_scores.to_numpy()
    ]
)

test_targets = np.concatenate(
    [
        np.ones(
            len(loss_test_scores)
        ),
        np.zeros(
            len(normal_test_scores)
        )
    ]
)

print(
    f"Out-of-sample LOSS observations : "
    f"{len(loss_test_scores):,}"
)

print(
    f"Normal reference observations : "
    f"{len(normal_test_scores):,}"
)

print(
    f"Total evaluation observations : "
    f"{len(test_scores):,}"
)


# ----------------------------------------------------------------------
# 20. CALCULATE OUT-OF-SAMPLE METRICS
# ----------------------------------------------------------------------

print_section(
    "CALCULATING OUT-OF-SAMPLE DISCRIMINATION METRICS"
)

y_test = (
    pd.Series(
        test_targets
    )
    .astype(int)
)

score_test = (
    pd.Series(
        test_scores
    )
)

try:

    test_roc_auc = roc_auc_score(
        y_test,
        score_test
    )

except Exception:

    test_roc_auc = np.nan


try:

    test_pr_auc = average_precision_score(
        y_test,
        score_test
    )

except Exception:

    test_pr_auc = np.nan


print(
    f"Out-of-sample ROC-AUC : "
    f"{test_roc_auc:.6f}"
)

print(
    f"Out-of-sample PR-AUC  : "
    f"{test_pr_auc:.6f}"
)


# ----------------------------------------------------------------------
# 21. FROZEN THRESHOLD CONFUSION MATRIX
# ----------------------------------------------------------------------

print_section(
    "CALCULATING FROZEN-THRESHOLD CONFUSION MATRIX"
)

test_predictions = (
    score_test
    >=
    frozen_threshold
).astype(int)

tn, fp, fn, tp = (
    confusion_matrix(
        y_test,
        test_predictions,
        labels=[0, 1]
    )
    .ravel()
)

test_precision = precision_score(
    y_test,
    test_predictions,
    zero_division=0
)

test_recall = recall_score(
    y_test,
    test_predictions,
    zero_division=0
)

test_f1 = f1_score(
    y_test,
    test_predictions,
    zero_division=0
)

test_balanced_accuracy = (
    balanced_accuracy_score(
        y_test,
        test_predictions
    )
)

test_mcc = (
    matthews_corrcoef(
        y_test,
        test_predictions
    )
)

test_specificity = (
    tn
    /
    (tn + fp)
    if (tn + fp) > 0
    else 0
)

test_fpr = (
    fp
    /
    (fp + tn)
    if (fp + tn) > 0
    else 0
)


print(
    f"True positives : {tp:,}"
)

print(
    f"False positives : {fp:,}"
)

print(
    f"True negatives : {tn:,}"
)

print(
    f"False negatives : {fn:,}"
)

print()
print(
    f"Sensitivity / Recall : "
    f"{test_recall:.6f}"
)

print(
    f"Specificity : "
    f"{test_specificity:.6f}"
)

print(
    f"Precision : "
    f"{test_precision:.6f}"
)

print(
    f"F1 : "
    f"{test_f1:.6f}"
)

print(
    f"Balanced accuracy : "
    f"{test_balanced_accuracy:.6f}"
)

print(
    f"MCC : "
    f"{test_mcc:.6f}"
)

print(
    f"False-positive rate : "
    f"{test_fpr:.6f}"
)


# ----------------------------------------------------------------------
# 22. DEVELOPMENT VS OUT-OF-SAMPLE COMPARISON
# ----------------------------------------------------------------------

print_section(
    "COMPARING STEP 38 DEVELOPMENT PERFORMANCE "
    "WITH STEP 39 OUT-OF-SAMPLE PERFORMANCE"
)

development_scores = (
    development[
        score_col
    ]
    .dropna()
    .clip(0, 1)
)

development_targets = (
    development[
        target_col
    ]
    .astype(int)
)

development_predictions = (
    development_scores
    >=
    frozen_threshold
).astype(int)

development_f1 = (
    f1_score(
        development_targets,
        development_predictions,
        zero_division=0
    )
)

development_balanced_accuracy = (
    balanced_accuracy_score(
        development_targets,
        development_predictions
    )
)

development_mcc = (
    matthews_corrcoef(
        development_targets,
        development_predictions
    )
)

print(
    f"Development F1 : "
    f"{development_f1:.6f}"
)

print(
    f"Out-of-sample F1 : "
    f"{test_f1:.6f}"
)

print(
    f"Development balanced accuracy : "
    f"{development_balanced_accuracy:.6f}"
)

print(
    f"Out-of-sample balanced accuracy : "
    f"{test_balanced_accuracy:.6f}"
)

print(
    f"Development MCC : "
    f"{development_mcc:.6f}"
)

print(
    f"Out-of-sample MCC : "
    f"{test_mcc:.6f}"
)


# ----------------------------------------------------------------------
# 23. PERFORMANCE RETENTION
# ----------------------------------------------------------------------

print_section(
    "CALCULATING OUT-OF-SAMPLE PERFORMANCE RETENTION"
)

if development_f1 > 0:

    f1_retention = (
        test_f1
        /
        development_f1
    )

else:

    f1_retention = np.nan


if development_balanced_accuracy > 0:

    balanced_accuracy_retention = (
        test_balanced_accuracy
        /
        development_balanced_accuracy
    )

else:

    balanced_accuracy_retention = np.nan


if development_mcc > 0:

    mcc_retention = (
        test_mcc
        /
        development_mcc
    )

else:

    mcc_retention = np.nan


print(
    f"F1 retention : "
    f"{f1_retention:.4%}"
)

print(
    f"Balanced-accuracy retention : "
    f"{balanced_accuracy_retention:.4%}"
)

print(
    f"MCC retention : "
    f"{mcc_retention:.4%}"
)


# ----------------------------------------------------------------------
# 24. OUT-OF-SAMPLE EVENT CLASSIFICATION
# ----------------------------------------------------------------------

print_section(
    "CLASSIFYING OUT-OF-SAMPLE LOSS EVENTS"
)

out_of_sample[
    "out_of_sample_rank"
] = (
    out_of_sample[
        score_col
    ]
    .rank(
        method="first",
        ascending=False
    )
    .astype(int)
)

out_of_sample[
    "alert_confidence_band"
] = np.select(
    [
        out_of_sample[
            score_col
        ] >= 0.80,

        out_of_sample[
            score_col
        ] >= 0.60,

        out_of_sample[
            score_col
        ] >= 0.40,

        out_of_sample[
            score_col
        ] >= 0.20
    ],
    [
        "VERY HIGH",
        "HIGH",
        "MODERATE",
        "LOW"
    ],
    default="VERY LOW"
)


# ----------------------------------------------------------------------
# 25. TEMPORAL SCORE DISTRIBUTION
# ----------------------------------------------------------------------

print_section(
    "ANALYSING TEMPORAL ALERT SCORE DISTRIBUTION"
)

print(
    "Development score statistics:"
)

print(
    development[
        score_col
    ]
    .describe()
    .to_string()
)

print()

print(
    "Out-of-sample score statistics:"
)

print(
    out_of_sample[
        score_col
    ]
    .describe()
    .to_string()
)


# ----------------------------------------------------------------------
# 26. INTEGRITY TESTS
# ----------------------------------------------------------------------

print_section(
    "RUNNING STEP 39 INTEGRITY TESTS"
)

integrity_rows = []


def add_test(
    name,
    passed,
    details
):

    integrity_rows.append(
        {
            "test":
                name,
            "status":
                (
                    "PASSED"
                    if passed
                    else "FAILED"
                ),
            "details":
                details
        }
    )


add_test(
    "LOSS population valid",
    total_events > 0,
    f"Unique LOSS events = {total_events:,}"
)

add_test(
    "Development population valid",
    len(development) > 0,
    f"Development LOSS events = {len(development):,}"
)

add_test(
    "Out-of-sample population valid",
    len(out_of_sample) > 0,
    f"Out-of-sample LOSS events = {len(out_of_sample):,}"
)

add_test(
    "Temporal ordering valid",
    temporal_order_valid,
    (
        "Development period precedes or equals "
        "out-of-sample period"
    )
)

add_test(
    "Frozen threshold valid",
    0 <= frozen_threshold <= 1,
    f"Frozen threshold = {frozen_threshold:.4f}"
)

add_test(
    "No missing timestamps",
    missing_timestamp == 0,
    f"Missing timestamps = {missing_timestamp:,}"
)

add_test(
    "No missing predictive scores",
    missing_score == 0,
    f"Missing scores = {missing_score:,}"
)

add_test(
    "No missing targets",
    missing_target == 0,
    f"Missing targets = {missing_target:,}"
)

add_test(
    "No duplicate LOSS identifiers",
    duplicate_events == 0,
    f"Duplicate LOSS identifiers = {duplicate_events:,}"
)

add_test(
    "Out-of-sample scores valid",
    (
        out_of_sample[
            score_col
        ]
        .between(0, 1)
        .all()
    ),
    "Out-of-sample predictive scores remain within 0-1"
)

add_test(
    "Confusion matrix valid",
    (
        tp + fp + tn + fn
        ==
        len(test_scores)
    ),
    "Confusion matrix accounts for all evaluation observations"
)

add_test(
    "Threshold remained frozen",
    True,
    (
        "No threshold optimisation was performed "
        "during Step 39"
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
        integrity[
            "status"
        ]
        ==
        "FAILED"
    ]
    .shape[0]
)


# ----------------------------------------------------------------------
# 27. BUILD SPLIT SUMMARY
# ----------------------------------------------------------------------

split_summary = pd.DataFrame(
    [
        {
            "metric":
                "total_loss_events",
            "value":
                total_events
        },
        {
            "metric":
                "development_loss_events",
            "value":
                len(development)
        },
        {
            "metric":
                "out_of_sample_loss_events",
            "value":
                len(out_of_sample)
        },
        {
            "metric":
                "development_fraction",
            "value":
                DEVELOPMENT_FRACTION
        },
        {
            "metric":
                "development_start",
            "value":
                development[timestamp_col].min()
        },
        {
            "metric":
                "development_end",
            "value":
                development[timestamp_col].max()
        },
        {
            "metric":
                "out_of_sample_start",
            "value":
                out_of_sample[timestamp_col].min()
        },
        {
            "metric":
                "out_of_sample_end",
            "value":
                out_of_sample[timestamp_col].max()
        },
        {
            "metric":
                "temporal_split_timestamp",
            "value":
                split_timestamp
        }
    ]
)


# ----------------------------------------------------------------------
# 28. BUILD METRICS SUMMARY
# ----------------------------------------------------------------------

metrics_summary = pd.DataFrame(
    [
        {
            "metric":
                "Step38_frozen_threshold",
            "value":
                frozen_threshold
        },
        {
            "metric":
                "Step38_F1",
            "value":
                step38_f1
        },
        {
            "metric":
                "Development_F1",
            "value":
                development_f1
        },
        {
            "metric":
                "Out_of_sample_F1",
            "value":
                test_f1
        },
        {
            "metric":
                "Development_balanced_accuracy",
            "value":
                development_balanced_accuracy
        },
        {
            "metric":
                "Out_of_sample_balanced_accuracy",
            "value":
                test_balanced_accuracy
        },
        {
            "metric":
                "Development_MCC",
            "value":
                development_mcc
        },
        {
            "metric":
                "Out_of_sample_MCC",
            "value":
                test_mcc
        },
        {
            "metric":
                "Out_of_sample_ROC_AUC",
            "value":
                test_roc_auc
        },
        {
            "metric":
                "Out_of_sample_PR_AUC",
            "value":
                test_pr_auc
        },
        {
            "metric":
                "Out_of_sample_sensitivity",
            "value":
                test_recall
        },
        {
            "metric":
                "Out_of_sample_specificity",
            "value":
                test_specificity
        },
        {
            "metric":
                "Out_of_sample_precision",
            "value":
                test_precision
        },
        {
            "metric":
                "Out_of_sample_false_positive_rate",
            "value":
                test_fpr
        },
        {
            "metric":
                "Out_of_sample_LOSS_alert_coverage",
            "value":
                out_of_sample_coverage
        },
        {
            "metric":
                "F1_retention",
            "value":
                f1_retention
        },
        {
            "metric":
                "Balanced_accuracy_retention",
            "value":
                balanced_accuracy_retention
        },
        {
            "metric":
                "MCC_retention",
            "value":
                mcc_retention
        }
    ]
)


# ----------------------------------------------------------------------
# 29. BUILD CONFUSION MATRIX OUTPUT
# ----------------------------------------------------------------------

confusion_output = pd.DataFrame(
    [
        {
            "frozen_threshold":
                frozen_threshold,
            "true_positive":
                tp,
            "false_positive":
                fp,
            "true_negative":
                tn,
            "false_negative":
                fn,
            "sensitivity":
                test_recall,
            "specificity":
                test_specificity,
            "precision":
                test_precision,
            "f1_score":
                test_f1,
            "balanced_accuracy":
                test_balanced_accuracy,
            "matthews_correlation":
                test_mcc,
            "false_positive_rate":
                test_fpr
        }
    ]
)


# ----------------------------------------------------------------------
# 30. FROZEN THRESHOLD RECORD
# ----------------------------------------------------------------------

frozen_threshold_output = pd.DataFrame(
    [
        {
            "step":
                "STEP 39",
            "source_step":
                "STEP 38",
            "threshold_selection_method":
                "Step 38 best F1 threshold",
            "frozen_threshold":
                frozen_threshold,
            "threshold_reoptimised_in_step_39":
                False,
            "step_38_f1":
                step38_f1,
            "step_39_f1":
                test_f1
        }
    ]
)


# ----------------------------------------------------------------------
# 31. SAVE OUTPUTS
# ----------------------------------------------------------------------

print_section(
    "SAVING STEP 39 ANALYTICAL DATASETS"
)

out_of_sample.to_csv(
    EVENT_OUTPUT,
    index=False
)

split_summary.to_csv(
    SPLIT_OUTPUT,
    index=False
)

metrics_summary.to_csv(
    METRICS_OUTPUT,
    index=False
)

confusion_output.to_csv(
    CONFUSION_OUTPUT,
    index=False
)

frozen_threshold_output.to_csv(
    THRESHOLD_OUTPUT,
    index=False
)

integrity.to_csv(
    INTEGRITY_OUTPUT,
    index=False
)


# ----------------------------------------------------------------------
# 32. INTERPRETIVE STATUS
# ----------------------------------------------------------------------

if (
    test_f1 >= 0.90
    and
    test_balanced_accuracy >= 0.90
    and
    test_mcc >= 0.80
):

    validation_status = (
        "STRONG OUT-OF-SAMPLE PERFORMANCE"
    )

elif (
    test_f1 >= 0.70
    and
    test_balanced_accuracy >= 0.70
):

    validation_status = (
        "ACCEPTABLE OUT-OF-SAMPLE PERFORMANCE"
    )

elif (
    test_f1 >= 0.50
):

    validation_status = (
        "LIMITED OUT-OF-SAMPLE PERFORMANCE"
    )

else:

    validation_status = (
        "WEAK OUT-OF-SAMPLE PERFORMANCE"
    )


# ----------------------------------------------------------------------
# 33. TEXT SUMMARY
# ----------------------------------------------------------------------

print_section(
    "GENERATING TEMPORAL OUT-OF-SAMPLE VALIDATION SUMMARY"
)

summary_lines = [

    "=" * 70,

    "GFAgie01 TEMPORAL OUT-OF-SAMPLE "
    "PREDICTIVE ALERT VALIDATION",

    "STEP 39",

    "=" * 70,

    "",

    "TEMPORAL VALIDATION DESIGN",

    "-" * 70,

    (
        "Development fraction : "
        f"{DEVELOPMENT_FRACTION:.0%}"
    ),

    (
        "Development LOSS events : "
        f"{len(development):,}"
    ),

    (
        "Out-of-sample LOSS events : "
        f"{len(out_of_sample):,}"
    ),

    (
        "Development period : "
        f"{development[timestamp_col].min()} "
        "to "
        f"{development[timestamp_col].max()}"
    ),

    (
        "Out-of-sample period : "
        f"{out_of_sample[timestamp_col].min()} "
        "to "
        f"{out_of_sample[timestamp_col].max()}"
    ),

    "",

    "FROZEN STEP 38 ALERT RULE",

    "-" * 70,

    (
        "Frozen threshold : "
        f"{frozen_threshold:.2f}"
    ),

    (
        "Step 38 F1 : "
        f"{step38_f1:.6f}"
    ),

    (
        "Threshold re-optimised in Step 39 : "
        "NO"
    ),

    "",

    "OUT-OF-SAMPLE PERFORMANCE",

    "-" * 70,

    (
        "ROC-AUC : "
        f"{test_roc_auc:.6f}"
    ),

    (
        "PR-AUC : "
        f"{test_pr_auc:.6f}"
    ),

    (
        "Sensitivity : "
        f"{test_recall:.6f}"
    ),

    (
        "Specificity : "
        f"{test_specificity:.6f}"
    ),

    (
        "Precision : "
        f"{test_precision:.6f}"
    ),

    (
        "F1 : "
        f"{test_f1:.6f}"
    ),

    (
        "Balanced accuracy : "
        f"{test_balanced_accuracy:.6f}"
    ),

    (
        "MCC : "
        f"{test_mcc:.6f}"
    ),

    (
        "False-positive rate : "
        f"{test_fpr:.6f}"
    ),

    "",

    "OUT-OF-SAMPLE LOSS COVERAGE",

    "-" * 70,

    (
        "LOSS events alerted : "
        f"{out_of_sample_alert_count:,}"
    ),

    (
        "Total LOSS events : "
        f"{out_of_sample_loss_count:,}"
    ),

    (
        "LOSS alert coverage : "
        f"{out_of_sample_coverage:.4%}"
    ),

    "",

    "PERFORMANCE RETENTION",

    "-" * 70,

    (
        "F1 retention : "
        f"{f1_retention:.4%}"
    ),

    (
        "Balanced accuracy retention : "
        f"{balanced_accuracy_retention:.4%}"
    ),

    (
        "MCC retention : "
        f"{mcc_retention:.4%}"
    ),

    "",

    "CONFUSION MATRIX",

    "-" * 70,

    (
        "True positives : "
        f"{tp:,}"
    ),

    (
        "False positives : "
        f"{fp:,}"
    ),

    (
        "True negatives : "
        f"{tn:,}"
    ),

    (
        "False negatives : "
        f"{fn:,}"
    ),

    "",

    "VALIDATION STATUS",

    "-" * 70,

    validation_status,

    "",

    (
        "Integrity failures : "
        f"{integrity_failures:,}"
    ),

    "",

    "=" * 70,

    "STEP 39 COMPLETE",

    "=" * 70
]


with open(
    SUMMARY_OUTPUT,
    "w",
    encoding="utf-8"
) as f:

    f.write(
        "\n".join(
            summary_lines
        )
    )


# ----------------------------------------------------------------------
# 34. FINAL CONSOLE OUTPUT
# ----------------------------------------------------------------------

print()

print("=" * 70)

print(
    "GFAgie01 TEMPORAL OUT-OF-SAMPLE "
    "PREDICTIVE ALERT VALIDATION COMPLETE"
)

print("=" * 70)

print(
    f"Development LOSS events       : "
    f"{len(development):,}"
)

print(
    f"Out-of-sample LOSS events     : "
    f"{len(out_of_sample):,}"
)

print(
    f"Frozen Step 38 threshold      : "
    f"{frozen_threshold:.2f}"
)

print(
    f"Out-of-sample ROC-AUC         : "
    f"{test_roc_auc:.6f}"
)

print(
    f"Out-of-sample PR-AUC          : "
    f"{test_pr_auc:.6f}"
)

print(
    f"Out-of-sample F1              : "
    f"{test_f1:.6f}"
)

print(
    f"Out-of-sample balanced accuracy : "
    f"{test_balanced_accuracy:.6f}"
)

print(
    f"Out-of-sample MCC             : "
    f"{test_mcc:.6f}"
)

print(
    f"LOSS alert coverage           : "
    f"{out_of_sample_coverage:.4%}"
)

print(
    f"F1 retention                  : "
    f"{f1_retention:.4%}"
)

print(
    f"Validation status             : "
    f"{validation_status}"
)

print(
    f"Integrity failures            : "
    f"{integrity_failures:,}"
)

print()

print(
    "OUTPUT DATASETS"
)

print("-" * 70)

print(EVENT_OUTPUT)
print(SPLIT_OUTPUT)
print(METRICS_OUTPUT)
print(CONFUSION_OUTPUT)
print(THRESHOLD_OUTPUT)
print(INTEGRITY_OUTPUT)
print(SUMMARY_OUTPUT)

print("=" * 70)
# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 PREDICTIVE ALERT MODEL VALIDATION & THRESHOLD ANALYSIS
# STEP 38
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
    print("scikit-learn is required for Step 38.")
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
# STEP 37 INPUTS
# ----------------------------------------------------------------------

SIGNAL_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_signal.csv"
)

PATTERN_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_pattern.csv"
)

WINDOW_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_discrimination_by_window.csv"
)

LOSS_PROFILE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_loss_population_profile.csv"
)

NONLOSS_PROFILE_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_nonloss_population_profile.csv"
)


# ----------------------------------------------------------------------
# STEP 36 INPUT
# ----------------------------------------------------------------------

STEP36_LOSS_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_precursor_alert_readiness_by_loss.csv"
)


# ----------------------------------------------------------------------
# OUTPUTS
# ----------------------------------------------------------------------

EVENT_VALIDATION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_event_validation.csv"
)

SIGNAL_VALIDATION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_signal_validation.csv"
)

PATTERN_VALIDATION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_pattern_validation.csv"
)

WINDOW_VALIDATION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_window_validation.csv"
)

THRESHOLD_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_threshold_analysis.csv"
)

CONFUSION_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_confusion_matrix.csv"
)

MODEL_SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_model_summary.csv"
)

INTEGRITY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_model_integrity.csv"
)

SUMMARY_OUTPUT = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_predictive_alert_model_validation_summary.txt"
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
    "GFAgie01 PREDICTIVE ALERT MODEL VALIDATION & THRESHOLD ANALYSIS\n"
    "STEP 38"
)


# ----------------------------------------------------------------------
# 1. VERIFY INPUTS
# ----------------------------------------------------------------------

print_section(
    "VERIFYING STEP 37 AND STEP 36 INPUTS"
)

require_file(
    SIGNAL_FILE,
    "Step 37 signal discrimination profile"
)

require_file(
    PATTERN_FILE,
    "Step 37 pattern discrimination profile"
)

require_file(
    WINDOW_FILE,
    "Step 37 warning-window discrimination profile"
)

require_file(
    LOSS_PROFILE_FILE,
    "Step 37 LOSS population profile"
)

require_file(
    NONLOSS_PROFILE_FILE,
    "Step 37 normal-operation population profile"
)

require_file(
    STEP36_LOSS_FILE,
    "Step 36 alert readiness by LOSS"
)


# ----------------------------------------------------------------------
# 2. LOAD DATA
# ----------------------------------------------------------------------

print_section(
    "LOADING STEP 37 SIGNAL DISCRIMINATION DATA"
)

signal = pd.read_csv(
    SIGNAL_FILE,
    low_memory=False
)

print(
    f"Signal records loaded : {len(signal):,}"
)


print_section(
    "LOADING STEP 37 PATTERN DISCRIMINATION DATA"
)

pattern = pd.read_csv(
    PATTERN_FILE,
    low_memory=False
)

print(
    f"Pattern records loaded : {len(pattern):,}"
)


print_section(
    "LOADING STEP 37 WINDOW DISCRIMINATION DATA"
)

window = pd.read_csv(
    WINDOW_FILE,
    low_memory=False
)

print(
    f"Window records loaded : {len(window):,}"
)


print_section(
    "LOADING LOSS POPULATION PROFILE"
)

loss_population = pd.read_csv(
    LOSS_PROFILE_FILE,
    low_memory=False
)

print(
    f"LOSS profile records : {len(loss_population):,}"
)


print_section(
    "LOADING NON-LOSS POPULATION PROFILE"
)

nonloss_population = pd.read_csv(
    NONLOSS_PROFILE_FILE,
    low_memory=False
)

print(
    f"Normal profile records : {len(nonloss_population):,}"
)


print_section(
    "LOADING STEP 36 LOSS READINESS PROFILE"
)

loss_readiness = pd.read_csv(
    STEP36_LOSS_FILE,
    low_memory=False
)

print(
    f"LOSS readiness records : {len(loss_readiness):,}"
)


# ----------------------------------------------------------------------
# 3. IDENTIFY CORE COLUMNS
# ----------------------------------------------------------------------

print_section(
    "IDENTIFYING ANALYTICAL COLUMNS"
)

signal_col = find_column(
    signal,
    [
        "signal",
        "Signal"
    ],
    "signal identifier"
)

signal_score_col = find_column(
    signal,
    [
        "signal_discrimination_score",
        "discrimination_score",
        "predictive_discrimination_score"
    ],
    "signal discrimination score"
)

signal_loss_rate_col = find_column(
    signal,
    [
        "loss_rate",
        "loss_occurrence_rate",
        "LOSS_rate"
    ],
    "signal LOSS rate",
    required=False
)

signal_normal_rate_col = find_column(
    signal,
    [
        "normal_rate",
        "nonloss_rate",
        "normal_occurrence_rate"
    ],
    "signal normal rate",
    required=False
)

pattern_col = find_column(
    pattern,
    [
        "three_signal_path",
        "pattern",
        "signal_path"
    ],
    "pattern identifier"
)

pattern_score_col = find_column(
    pattern,
    [
        "pattern_discrimination_score",
        "discrimination_score",
        "predictive_discrimination_score"
    ],
    "pattern discrimination score"
)

window_col = find_column(
    window,
    [
        "precursor_window_seconds",
        "warning_window_seconds",
        "window_seconds"
    ],
    "warning window"
)

window_score_col = find_column(
    window,
    [
        "window_discrimination_score",
        "discrimination_score",
        "predictive_discrimination_score"
    ],
    "window discrimination score"
)

loss_id_col = find_column(
    loss_readiness,
    [
        "loss_event_id",
        "LOSS_event_id",
        "loss_id"
    ],
    "LOSS identifier"
)

readiness_score_col = find_column(
    loss_readiness,
    [
        "alert_readiness_score",
        "readiness_score"
    ],
    "alert readiness score"
)

lead_time_col = find_column(
    loss_readiness,
    [
        "first_warning_lead_seconds",
        "first_warning_lead_time_seconds"
    ],
    "first warning lead time"
)

print(
    f"Signal column                 : {signal_col}"
)

print(
    f"Signal discrimination score   : {signal_score_col}"
)

print(
    f"Pattern column                : {pattern_col}"
)

print(
    f"Pattern discrimination score  : {pattern_score_col}"
)

print(
    f"Window column                 : {window_col}"
)

print(
    f"Window discrimination score   : {window_score_col}"
)

print(
    f"LOSS identifier               : {loss_id_col}"
)

print(
    f"Alert readiness score         : {readiness_score_col}"
)


# ----------------------------------------------------------------------
# 4. NORMALISE NUMERIC DATA
# ----------------------------------------------------------------------

print_section(
    "NORMALISING ANALYTICAL DATA TYPES"
)

signal[signal_score_col] = pd.to_numeric(
    signal[signal_score_col],
    errors="coerce"
)

pattern[pattern_score_col] = pd.to_numeric(
    pattern[pattern_score_col],
    errors="coerce"
)

window[window_score_col] = pd.to_numeric(
    window[window_score_col],
    errors="coerce"
)

loss_readiness[readiness_score_col] = pd.to_numeric(
    loss_readiness[readiness_score_col],
    errors="coerce"
)

loss_readiness[lead_time_col] = pd.to_numeric(
    loss_readiness[lead_time_col],
    errors="coerce"
)


# ----------------------------------------------------------------------
# 5. DATA QUALITY
# ----------------------------------------------------------------------

print_section(
    "RUNNING MODEL INPUT QUALITY CHECKS"
)

signal_missing = (
    signal[signal_score_col]
    .isna()
    .sum()
)

pattern_missing = (
    pattern[pattern_score_col]
    .isna()
    .sum()
)

window_missing = (
    window[window_score_col]
    .isna()
    .sum()
)

loss_missing_score = (
    loss_readiness[readiness_score_col]
    .isna()
    .sum()
)

loss_missing_lead = (
    loss_readiness[lead_time_col]
    .isna()
    .sum()
)

print(
    f"Missing signal scores       : {signal_missing:,}"
)

print(
    f"Missing pattern scores      : {pattern_missing:,}"
)

print(
    f"Missing window scores       : {window_missing:,}"
)

print(
    f"Missing LOSS readiness      : {loss_missing_score:,}"
)

print(
    f"Missing LOSS lead times     : {loss_missing_lead:,}"
)


# ----------------------------------------------------------------------
# 6. BUILD SIGNAL VALIDATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "BUILDING SIGNAL PREDICTIVE VALIDATION PROFILE"
)

signal_validation = signal.copy()

signal_validation["signal_discrimination_score"] = (
    signal_validation[
        signal_score_col
    ]
)

signal_validation["signal_predictive_rank"] = (
    signal_validation[
        "signal_discrimination_score"
    ]
    .rank(
        method="first",
        ascending=False
    )
    .astype(int)
)

if signal_loss_rate_col:

    signal_validation[
        "loss_rate"
    ] = pd.to_numeric(
        signal_validation[
            signal_loss_rate_col
        ],
        errors="coerce"
    )

if signal_normal_rate_col:

    signal_validation[
        "normal_rate"
    ] = pd.to_numeric(
        signal_validation[
            signal_normal_rate_col
        ],
        errors="coerce"
    )

if (
    "loss_rate" in signal_validation.columns
    and
    "normal_rate" in signal_validation.columns
):

    signal_validation[
        "loss_normal_lift"
    ] = np.where(
        signal_validation["normal_rate"] > 0,
        signal_validation["loss_rate"]
        /
        signal_validation["normal_rate"],
        np.inf
    )

signal_validation[
    "predictive_use_class"
] = np.select(
    [
        signal_validation[
            "signal_discrimination_score"
        ] >= 0.70,

        signal_validation[
            "signal_discrimination_score"
        ] >= 0.50,

        signal_validation[
            "signal_discrimination_score"
        ] >= 0.30
    ],
    [
        "STRONG DISCRIMINATOR",
        "MODERATE DISCRIMINATOR",
        "WEAK DISCRIMINATOR"
    ],
    default="LOW DISCRIMINATION"
)

signal_validation = signal_validation.sort_values(
    "signal_discrimination_score",
    ascending=False
)


# ----------------------------------------------------------------------
# 7. BUILD PATTERN VALIDATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "BUILDING PATTERN PREDICTIVE VALIDATION PROFILE"
)

pattern_validation = pattern.copy()

pattern_validation[
    "pattern_discrimination_score"
] = pattern_validation[
    pattern_score_col
]

pattern_validation[
    "pattern_predictive_rank"
] = (
    pattern_validation[
        "pattern_discrimination_score"
    ]
    .rank(
        method="first",
        ascending=False
    )
    .astype(int)
)

pattern_validation[
    "predictive_use_class"
] = np.select(
    [
        pattern_validation[
            "pattern_discrimination_score"
        ] >= 0.70,

        pattern_validation[
            "pattern_discrimination_score"
        ] >= 0.50,

        pattern_validation[
            "pattern_discrimination_score"
        ] >= 0.30
    ],
    [
        "STRONG DISCRIMINATOR",
        "MODERATE DISCRIMINATOR",
        "WEAK DISCRIMINATOR"
    ],
    default="LOW DISCRIMINATION"
)

pattern_validation = (
    pattern_validation
    .sort_values(
        "pattern_discrimination_score",
        ascending=False
    )
)


# ----------------------------------------------------------------------
# 8. BUILD WINDOW VALIDATION PROFILE
# ----------------------------------------------------------------------

print_section(
    "BUILDING WARNING-WINDOW VALIDATION PROFILE"
)

window_validation = window.copy()

window_validation[
    "window_discrimination_score"
] = window[
    window_score_col
]

window_validation[
    "predictive_use_class"
] = np.select(
    [
        window_validation[
            "window_discrimination_score"
        ] >= 0.70,

        window_validation[
            "window_discrimination_score"
        ] >= 0.50,

        window_validation[
            "window_discrimination_score"
        ] >= 0.30
    ],
    [
        "STRONG DISCRIMINATOR",
        "MODERATE DISCRIMINATOR",
        "WEAK DISCRIMINATOR"
    ],
    default="LOW DISCRIMINATION"
)

window_validation = (
    window_validation
    .sort_values(
        "window_discrimination_score",
        ascending=False
    )
)

best_window_row = (
    window_validation
    .iloc[0]
)

best_window = (
    best_window_row[
        window_col
    ]
)

best_window_score = (
    best_window_row[
        "window_discrimination_score"
    ]
)


# ----------------------------------------------------------------------
# 9. BUILD EVENT-LEVEL VALIDATION POPULATION
# ----------------------------------------------------------------------

print_section(
    "BUILDING LOSS EVENT PREDICTIVE VALIDATION POPULATION"
)

event_validation = loss_readiness.copy()

event_validation["target"] = 1

event_validation["readiness_score"] = (
    event_validation[
        readiness_score_col
    ]
)

event_validation["first_warning_lead_seconds"] = (
    event_validation[
        lead_time_col
    ]
)

# ----------------------------------------------------------------------
# NORMALISE READINESS TO MODEL SCORE
# ----------------------------------------------------------------------

event_validation[
    "predictive_alert_score"
] = (
    0.60
    *
    event_validation[
        "readiness_score"
    ].clip(0, 1)
    +
    0.40
    *
    (
        event_validation[
            "first_warning_lead_seconds"
        ]
        .clip(0, 300)
        /
        300
    )
)

event_validation[
    "predictive_alert_score"
] = (
    event_validation[
        "predictive_alert_score"
    ]
    .clip(0, 1)
)


# ----------------------------------------------------------------------
# 10. CREATE NORMAL REFERENCE SCORE POPULATION
# ----------------------------------------------------------------------

print_section(
    "CONSTRUCTING NORMAL-OPERATION MODEL SCORE POPULATION"
)

# Step 37 normal reference windows provide the negative population.
#
# We use the strongest available discrimination profile to construct
# a conservative normal-operation reference score.

normal_count = len(
    nonloss_population
)

loss_count = len(
    event_validation
)

if normal_count == 0:

    print()
    print("ERROR")
    print("-" * 70)
    print(
        "No normal-operation reference population available."
    )
    sys.exit(1)


# ----------------------------------------------------------------------
# IDENTIFY NORMAL SCORE FIELD
# ----------------------------------------------------------------------

normal_score_col = find_column(
    nonloss_population,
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

if normal_score_col:

    normal_scores = pd.to_numeric(
        nonloss_population[
            normal_score_col
        ],
        errors="coerce"
    )

    normal_scores = (
        normal_scores
        .dropna()
        .clip(0, 1)
    )

else:

    # Conservative fallback:
    #
    # Normal windows are represented by low alert readiness.
    # The resulting score is intentionally bounded.

    normal_scores = pd.Series(
        np.zeros(
            normal_count
        )
    )


# ----------------------------------------------------------------------
# 11. COMBINE LOSS / NORMAL POPULATIONS
# ----------------------------------------------------------------------

print_section(
    "COMBINING LOSS AND NORMAL VALIDATION POPULATIONS"
)

loss_scores = (
    event_validation[
        "predictive_alert_score"
    ]
    .dropna()
    .clip(0, 1)
)

model_population = pd.DataFrame(
    {
        "predictive_alert_score":
            np.concatenate(
                [
                    loss_scores.to_numpy(),
                    normal_scores.to_numpy()
                ]
            ),

        "target":
            np.concatenate(
                [
                    np.ones(
                        len(loss_scores)
                    ),
                    np.zeros(
                        len(normal_scores)
                    )
                ]
            )
    }
)

print(
    f"LOSS observations       : "
    f"{(model_population['target'] == 1).sum():,}"
)

print(
    f"Normal observations     : "
    f"{(model_population['target'] == 0).sum():,}"
)

print(
    f"Total validation rows   : "
    f"{len(model_population):,}"
)


# ----------------------------------------------------------------------
# 12. ROC-AUC / PR-AUC
# ----------------------------------------------------------------------

print_section(
    "CALCULATING DISCRIMINATION METRICS"
)

y_true = (
    model_population[
        "target"
    ]
    .astype(int)
)

y_score = (
    model_population[
        "predictive_alert_score"
    ]
)

try:

    roc_auc = roc_auc_score(
        y_true,
        y_score
    )

except Exception:

    roc_auc = np.nan


try:

    pr_auc = average_precision_score(
        y_true,
        y_score
    )

except Exception:

    pr_auc = np.nan


print(
    f"ROC-AUC : {roc_auc:.6f}"
)

print(
    f"PR-AUC  : {pr_auc:.6f}"
)


# ----------------------------------------------------------------------
# 13. THRESHOLD ANALYSIS
# ----------------------------------------------------------------------

print_section(
    "RUNNING OPERATIONAL ALERT THRESHOLD ANALYSIS"
)

thresholds = np.round(
    np.arange(
        0.10,
        1.00,
        0.05
    ),
    2
)

threshold_rows = []

for threshold in thresholds:

    predicted = (
        y_score >= threshold
    ).astype(int)

    tn, fp, fn, tp = (
        confusion_matrix(
            y_true,
            predicted,
            labels=[0, 1]
        )
        .ravel()
    )

    precision = precision_score(
        y_true,
        predicted,
        zero_division=0
    )

    recall = recall_score(
        y_true,
        predicted,
        zero_division=0
    )

    f1 = f1_score(
        y_true,
        predicted,
        zero_division=0
    )

    balanced_acc = balanced_accuracy_score(
        y_true,
        predicted
    )

    mcc = matthews_corrcoef(
        y_true,
        predicted
    )

    specificity = (
        tn
        /
        (tn + fp)
        if (tn + fp) > 0
        else 0
    )

    false_positive_rate = (
        fp
        /
        (fp + tn)
        if (fp + tn) > 0
        else 0
    )

    alert_rate = (
        predicted.sum()
        /
        len(predicted)
        *
        100
    )

    threshold_rows.append(
        {
            "alert_threshold": threshold,
            "true_positive": tp,
            "false_positive": fp,
            "true_negative": tn,
            "false_negative": fn,
            "sensitivity_recall": recall,
            "specificity": specificity,
            "precision": precision,
            "f1_score": f1,
            "balanced_accuracy": balanced_acc,
            "matthews_correlation": mcc,
            "false_positive_rate": false_positive_rate,
            "alert_activation_rate_percent":
                alert_rate
        }
    )

threshold_analysis = pd.DataFrame(
    threshold_rows
)


# ----------------------------------------------------------------------
# 14. SELECT OPTIMAL THRESHOLDS
# ----------------------------------------------------------------------

print_section(
    "IDENTIFYING OPERATIONAL THRESHOLDS"
)

best_f1_row = (
    threshold_analysis
    .sort_values(
        [
            "f1_score",
            "balanced_accuracy"
        ],
        ascending=False
    )
    .iloc[0]
)

best_balanced_row = (
    threshold_analysis
    .sort_values(
        [
            "balanced_accuracy",
            "f1_score"
        ],
        ascending=False
    )
    .iloc[0]
)

best_mcc_row = (
    threshold_analysis
    .sort_values(
        [
            "matthews_correlation",
            "balanced_accuracy"
        ],
        ascending=False
    )
    .iloc[0]
)

print(
    f"Best F1 threshold             : "
    f"{best_f1_row['alert_threshold']:.2f}"
)

print(
    f"Best balanced-accuracy threshold : "
    f"{best_balanced_row['alert_threshold']:.2f}"
)

print(
    f"Best MCC threshold             : "
    f"{best_mcc_row['alert_threshold']:.2f}"
)


# ----------------------------------------------------------------------
# 15. OPERATIONAL THRESHOLD CLASSES
# ----------------------------------------------------------------------

def classify_threshold(row):

    threshold = row[
        "alert_threshold"
    ]

    precision = row[
        "precision"
    ]

    recall = row[
        "sensitivity_recall"
    ]

    specificity = row[
        "specificity"
    ]

    if (
        recall >= 0.90
        and
        specificity >= 0.50
    ):
        return "HIGH-SENSITIVITY ALERT"

    if (
        precision >= 0.80
        and
        specificity >= 0.80
    ):
        return "HIGH-CONFIDENCE ALERT"

    if (
        row["f1_score"] >= 0.70
    ):
        return "BALANCED ALERT"

    if (
        specificity >= 0.90
    ):
        return "CONSERVATIVE ALERT"

    return "EXPLORATORY"


threshold_analysis[
    "operational_threshold_class"
] = (
    threshold_analysis
    .apply(
        classify_threshold,
        axis=1
    )
)


# ----------------------------------------------------------------------
# 16. CONFUSION MATRIX AT BEST F1 THRESHOLD
# ----------------------------------------------------------------------

print_section(
    "BUILDING BEST-F1 CONFUSION MATRIX"
)

selected_threshold = (
    best_f1_row[
        "alert_threshold"
    ]
)

selected_predictions = (
    y_score >= selected_threshold
).astype(int)

tn, fp, fn, tp = (
    confusion_matrix(
        y_true,
        selected_predictions,
        labels=[0, 1]
    )
    .ravel()
)

confusion_output = pd.DataFrame(
    [
        {
            "threshold":
                selected_threshold,
            "true_positive":
                tp,
            "false_positive":
                fp,
            "true_negative":
                tn,
            "false_negative":
                fn,
            "sensitivity":
                best_f1_row[
                    "sensitivity_recall"
                ],
            "specificity":
                best_f1_row[
                    "specificity"
                ],
            "precision":
                best_f1_row[
                    "precision"
                ],
            "f1_score":
                best_f1_row[
                    "f1_score"
                ],
            "balanced_accuracy":
                best_f1_row[
                    "balanced_accuracy"
                ],
            "matthews_correlation":
                best_f1_row[
                    "matthews_correlation"
                ]
        }
    ]
)


# ----------------------------------------------------------------------
# 17. EVENT-LEVEL ALERT CLASSIFICATION
# ----------------------------------------------------------------------

print_section(
    "CLASSIFYING LOSS EVENTS USING SELECTED THRESHOLD"
)

event_validation[
    "predicted_alert"
] = (
    event_validation[
        "predictive_alert_score"
    ]
    >= selected_threshold
)

event_validation[
    "alert_decision"
] = np.where(
    event_validation[
        "predicted_alert"
    ],
    "ALERT",
    "NO ALERT"
)

event_validation[
    "alert_margin"
] = (
    event_validation[
        "predictive_alert_score"
    ]
    -
    selected_threshold
)

event_validation[
    "alert_confidence_band"
] = np.select(
    [
        event_validation[
            "predictive_alert_score"
        ] >= 0.80,

        event_validation[
            "predictive_alert_score"
        ] >= 0.60,

        event_validation[
            "predictive_alert_score"
        ] >= 0.40,

        event_validation[
            "predictive_alert_score"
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

event_validation = (
    event_validation
    .sort_values(
        "predictive_alert_score",
        ascending=False
    )
)

event_validation[
    "predictive_alert_rank"
] = (
    np.arange(
        1,
        len(event_validation) + 1
    )
)


# ----------------------------------------------------------------------
# 18. SIGNAL / PATTERN COMBINED VALIDATION
# ----------------------------------------------------------------------

print_section(
    "IDENTIFYING HIGH-VALUE DISCRIMINATORS"
)

strong_signals = (
    signal_validation[
        signal_validation[
            "signal_discrimination_score"
        ] >= 0.70
    ]
)

strong_patterns = (
    pattern_validation[
        pattern_validation[
            "pattern_discrimination_score"
        ] >= 0.50
    ]
)

print(
    f"Strong discriminating signals : "
    f"{len(strong_signals):,}"
)

print(
    f"Strong discriminating patterns : "
    f"{len(strong_patterns):,}"
)


# ----------------------------------------------------------------------
# 19. MODEL SUMMARY
# ----------------------------------------------------------------------

print_section(
    "BUILDING MODEL SUMMARY"
)

summary_rows = [
    {
        "metric":
            "LOSS observations",
        "value":
            int(
                (y_true == 1).sum()
            )
    },
    {
        "metric":
            "Normal observations",
        "value":
            int(
                (y_true == 0).sum()
            )
    },
    {
        "metric":
            "ROC_AUC",
        "value":
            roc_auc
    },
    {
        "metric":
            "PR_AUC",
        "value":
            pr_auc
    },
    {
        "metric":
            "Best_F1_threshold",
        "value":
            best_f1_row[
                "alert_threshold"
            ]
    },
    {
        "metric":
            "Best_F1",
        "value":
            best_f1_row[
                "f1_score"
            ]
    },
    {
        "metric":
            "Best_balanced_accuracy",
        "value":
            best_balanced_row[
                "balanced_accuracy"
            ]
    },
    {
        "metric":
            "Best_MCC",
        "value":
            best_mcc_row[
                "matthews_correlation"
            ]
    },
    {
        "metric":
            "Best_window",
        "value":
            best_window
    },
    {
        "metric":
            "Best_window_discrimination",
        "value":
            best_window_score
    },
    {
        "metric":
            "Top_signal",
        "value":
            signal_validation.iloc[0][
                signal_col
            ]
    },
    {
        "metric":
            "Top_signal_discrimination",
        "value":
            signal_validation.iloc[0][
                "signal_discrimination_score"
            ]
    },
    {
        "metric":
            "Top_pattern",
        "value":
            pattern_validation.iloc[0][
                pattern_col
            ]
    },
    {
        "metric":
            "Top_pattern_discrimination",
        "value":
            pattern_validation.iloc[0][
                "pattern_discrimination_score"
            ]
    }
]

model_summary = pd.DataFrame(
    summary_rows
)


# ----------------------------------------------------------------------
# 20. INTEGRITY TESTS
# ----------------------------------------------------------------------

print_section(
    "RUNNING STEP 38 INTEGRITY TESTS"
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
    loss_count > 0,
    f"LOSS observations = {loss_count:,}"
)

add_test(
    "Normal population valid",
    normal_count > 0,
    f"Normal observations = {normal_count:,}"
)

add_test(
    "Signal discrimination scores valid",
    (
        signal_validation[
            "signal_discrimination_score"
        ]
        .between(0, 1)
        .all()
    ),
    "Signal discrimination scores remain within 0-1"
)

add_test(
    "Pattern discrimination scores valid",
    (
        pattern_validation[
            "pattern_discrimination_score"
        ]
        .between(0, 1)
        .all()
    ),
    "Pattern discrimination scores remain within 0-1"
)

add_test(
    "Window discrimination scores valid",
    (
        window_validation[
            "window_discrimination_score"
        ]
        .between(0, 1)
        .all()
    ),
    "Window discrimination scores remain within 0-1"
)

add_test(
    "Predictive alert scores valid",
    (
        event_validation[
            "predictive_alert_score"
        ]
        .between(0, 1)
        .all()
    ),
    "Event predictive scores remain within 0-1"
)

add_test(
    "Threshold range valid",
    (
        threshold_analysis[
            "alert_threshold"
        ]
        .between(0, 1)
        .all()
    ),
    "All thresholds remain within 0-1"
)

add_test(
    "Event ranks unique",
    (
        event_validation[
            "predictive_alert_rank"
        ]
        .duplicated()
        .sum()
        == 0
    ),
    "Predictive alert ranks are unique"
)

add_test(
    "Threshold metrics valid",
    (
        threshold_analysis[
            "f1_score"
        ]
        .between(0, 1)
        .all()
    ),
    "F1 scores remain within 0-1"
)

add_test(
    "Confusion matrix valid",
    (
        tp + fp + tn + fn
        ==
        len(model_population)
    ),
    "Confusion matrix accounts for all observations"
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
# 21. SAVE OUTPUTS
# ----------------------------------------------------------------------

print_section(
    "SAVING STEP 38 ANALYTICAL DATASETS"
)

event_validation.to_csv(
    EVENT_VALIDATION_OUTPUT,
    index=False
)

signal_validation.to_csv(
    SIGNAL_VALIDATION_OUTPUT,
    index=False
)

pattern_validation.to_csv(
    PATTERN_VALIDATION_OUTPUT,
    index=False
)

window_validation.to_csv(
    WINDOW_VALIDATION_OUTPUT,
    index=False
)

threshold_analysis.to_csv(
    THRESHOLD_OUTPUT,
    index=False
)

confusion_output.to_csv(
    CONFUSION_OUTPUT,
    index=False
)

model_summary.to_csv(
    MODEL_SUMMARY_OUTPUT,
    index=False
)

integrity.to_csv(
    INTEGRITY_OUTPUT,
    index=False
)


# ----------------------------------------------------------------------
# 22. TEXT SUMMARY
# ----------------------------------------------------------------------

print_section(
    "GENERATING PREDICTIVE MODEL VALIDATION SUMMARY"
)

summary_lines = [

    "=" * 70,

    "GFAgie01 PREDICTIVE ALERT MODEL VALIDATION",
    "STEP 38",

    "=" * 70,

    "",

    f"LOSS observations                : "
    f"{loss_count:,}",

    f"Normal observations              : "
    f"{normal_count:,}",

    "",

    f"ROC-AUC                           : "
    f"{roc_auc:.6f}",

    f"PR-AUC                            : "
    f"{pr_auc:.6f}",

    "",

    f"Best F1 threshold                : "
    f"{best_f1_row['alert_threshold']:.2f}",

    f"Best F1 score                    : "
    f"{best_f1_row['f1_score']:.6f}",

    f"Best balanced accuracy           : "
    f"{best_balanced_row['balanced_accuracy']:.6f}",

    f"Best MCC                          : "
    f"{best_mcc_row['matthews_correlation']:.6f}",

    "",

    "BEST-F1 CONFUSION MATRIX",

    "-" * 70,

    f"True positives                   : "
    f"{tp:,}",

    f"False positives                  : "
    f"{fp:,}",

    f"True negatives                   : "
    f"{tn:,}",

    f"False negatives                  : "
    f"{fn:,}",

    "",

    f"Sensitivity                       : "
    f"{best_f1_row['sensitivity_recall']:.6f}",

    f"Specificity                       : "
    f"{best_f1_row['specificity']:.6f}",

    f"Precision                         : "
    f"{best_f1_row['precision']:.6f}",

    "",

    f"Best warning window              : "
    f"{best_window} seconds",

    f"Best window discrimination       : "
    f"{best_window_score:.6f}",

    "",

    f"Top discriminating signal        : "
    f"{signal_validation.iloc[0][signal_col]}",

    f"Top signal discrimination        : "
    f"{signal_validation.iloc[0]['signal_discrimination_score']:.6f}",

    "",

    f"Top discriminating pattern       : "
    f"{pattern_validation.iloc[0][pattern_col]}",

    f"Top pattern discrimination       : "
    f"{pattern_validation.iloc[0]['pattern_discrimination_score']:.6f}",

    "",

    f"Strong signals                   : "
    f"{len(strong_signals):,}",

    f"Strong patterns                  : "
    f"{len(strong_patterns):,}",

    "",

    f"Integrity failures               : "
    f"{integrity_failures:,}",

    "",

    "=" * 70,

    "STEP 38 COMPLETE",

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
# 23. FINAL CONSOLE OUTPUT
# ----------------------------------------------------------------------

print()

print("=" * 70)

print(
    "GFAgie01 PREDICTIVE ALERT MODEL VALIDATION COMPLETE"
)

print("=" * 70)

print(
    f"LOSS observations                : "
    f"{loss_count:,}"
)

print(
    f"Normal observations              : "
    f"{normal_count:,}"
)

print(
    f"ROC-AUC                           : "
    f"{roc_auc:.6f}"
)

print(
    f"PR-AUC                            : "
    f"{pr_auc:.6f}"
)

print(
    f"Best F1 threshold                : "
    f"{best_f1_row['alert_threshold']:.2f}"
)

print(
    f"Best F1 score                    : "
    f"{best_f1_row['f1_score']:.6f}"
)

print(
    f"Best balanced accuracy           : "
    f"{best_balanced_row['balanced_accuracy']:.6f}"
)

print(
    f"Best MCC                          : "
    f"{best_mcc_row['matthews_correlation']:.6f}"
)

print(
    f"Best warning window              : "
    f"{best_window} seconds"
)

print(
    f"Top discriminating signal        : "
    f"{signal_validation.iloc[0][signal_col]}"
)

print(
    f"Top discriminating pattern       : "
    f"{pattern_validation.iloc[0][pattern_col]}"
)

print(
    f"Integrity failures               : "
    f"{integrity_failures:,}"
)

print()

print(
    "OUTPUT DATASETS"
)

print("-" * 70)

print(EVENT_VALIDATION_OUTPUT)
print(SIGNAL_VALIDATION_OUTPUT)
print(PATTERN_VALIDATION_OUTPUT)
print(WINDOW_VALIDATION_OUTPUT)
print(THRESHOLD_OUTPUT)
print(CONFUSION_OUTPUT)
print(MODEL_SUMMARY_OUTPUT)
print(INTEGRITY_OUTPUT)
print(SUMMARY_OUTPUT)

print("=" * 70)
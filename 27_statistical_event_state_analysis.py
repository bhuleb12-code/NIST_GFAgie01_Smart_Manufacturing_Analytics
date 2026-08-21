import os
import pandas as pd
import numpy as np

from scipy.stats import chi2_contingency


# ======================================================================
# NIST SMART MANUFACTURING TEST BED
# GFAgie01 STATISTICAL EVENT / STATE ANALYSIS
# STEP 27
# ======================================================================

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 STATISTICAL EVENT / STATE ANALYSIS")
print("STEP 27")
print("=" * 70)


# ----------------------------------------------------------------------
# 1. PATHS
# ----------------------------------------------------------------------

BASE_DIR = (
    r"C:\Users\Hp\Desktop\NM"
    r"\NIST_Smart_Manufacturing_Test_Bed"
)

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ----------------------------------------------------------------------
# 2. INPUT FILES
# ----------------------------------------------------------------------

STATE_AVAILABILITY_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_state_availability_relationships.csv"
)

ESTOP_AVAILABILITY_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_estop_availability_analysis.csv"
)

AVAILABILITY_TRANSITIONS_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_availability_transitions_analysis.csv"
)

MACHINE_STATE_TRANSITION_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_machine_state_transition_analysis.csv"
)

SYNCHRONIZED_TRANSITIONS_FILE = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_synchronized_state_transitions.csv"
)


# ----------------------------------------------------------------------
# 3. OUTPUT FILES
# ----------------------------------------------------------------------

STATE_ASSOCIATION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_state_availability_statistical_association.csv"
)

ESTOP_ASSOCIATION_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_estop_availability_statistical_association.csv"
)

STATE_SIGNIFICANCE_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_state_significance_ranking.csv"
)

TRANSITION_STATISTICS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_transition_statistics.csv"
)

SYNCHRONIZED_STATISTICS_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_synchronized_transition_statistics.csv"
)

STATISTICAL_SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "GFAgie01_statistical_event_state_summary.txt"
)


# ----------------------------------------------------------------------
# 4. VERIFY INPUTS
# ----------------------------------------------------------------------

print()
print("VERIFYING INPUT DATA")
print("-" * 70)


required_files = [
    STATE_AVAILABILITY_FILE,
    ESTOP_AVAILABILITY_FILE,
    AVAILABILITY_TRANSITIONS_FILE,
    MACHINE_STATE_TRANSITION_FILE,
    SYNCHRONIZED_TRANSITIONS_FILE
]


for file_path in required_files:

    if not os.path.exists(file_path):

        print()
        print("ERROR")
        print("-" * 70)
        print("Required input file not found:")
        print(file_path)
        print()

        raise SystemExit(1)

    print(
        f"Found: {os.path.basename(file_path)}"
    )


# ----------------------------------------------------------------------
# 5. LOAD STATE / AVAILABILITY RELATIONSHIPS
# ----------------------------------------------------------------------

print()
print("LOADING STATE / AVAILABILITY RELATIONSHIPS")
print("-" * 70)


state_availability = pd.read_csv(
    STATE_AVAILABILITY_FILE
)


print(
    f"Records loaded        : "
    f"{len(state_availability):,}"
)


print(
    "Columns               : "
    + ", ".join(
        state_availability.columns
    )
)


# ----------------------------------------------------------------------
# 6. DEFINE ANALYTIC MACHINE STATES
#
# These signals represent meaningful categorical machine states.
#
# We deliberately exclude "line" from the first categorical association
# analysis because line values are program/position-like identifiers,
# rather than simple machine operating states.
# ----------------------------------------------------------------------

analysis_signals = [
    "servo",
    "comms",
    "pneumatic",
    "hydraulic",
    "logic",
    "motion",
    "system",
    "execution"
]


state_availability = state_availability[
    state_availability["signal"].isin(
        analysis_signals
    )
].copy()


print()
print("STATISTICAL SIGNALS")
print("-" * 70)

print(
    "Signals included:"
)

for signal in analysis_signals:

    print(
        f"  - {signal}"
    )


print()
print(
    f"Analytical records   : "
    f"{len(state_availability):,}"
)


# ----------------------------------------------------------------------
# 7. CLEAN CATEGORICAL VARIABLES
# ----------------------------------------------------------------------

state_availability["signal"] = (
    state_availability["signal"]
    .astype(str)
    .str.strip()
)

state_availability["value"] = (
    state_availability["value"]
    .astype(str)
    .str.strip()
)

state_availability["availability_value"] = (
    state_availability["availability_value"]
    .astype(str)
    .str.strip()
)


# ----------------------------------------------------------------------
# 8. CRAMER'S V FUNCTION
# ----------------------------------------------------------------------

def cramers_v(
    contingency_table,
    chi2_value
):

    n = contingency_table.to_numpy().sum()

    if n == 0:

        return np.nan

    rows, columns = (
        contingency_table.shape
    )

    minimum_dimension = min(
        rows - 1,
        columns - 1
    )

    if minimum_dimension <= 0:

        return np.nan

    return np.sqrt(
        (
            chi2_value
            /
            n
        )
        /
        minimum_dimension
    )


# ----------------------------------------------------------------------
# 9. INTERPRET EFFECT SIZE
# ----------------------------------------------------------------------

def interpret_cramers_v(
    value
):

    if pd.isna(value):

        return "Not available"

    if value < 0.10:

        return "Very weak"

    if value < 0.20:

        return "Weak"

    if value < 0.30:

        return "Moderate"

    if value < 0.50:

        return "Strong"

    return "Very strong"


# ----------------------------------------------------------------------
# 10. STATISTICAL ASSOCIATION BY SIGNAL
# ----------------------------------------------------------------------

print()
print("CALCULATING STATE / AVAILABILITY ASSOCIATIONS")
print("-" * 70)


association_results = []


for signal in analysis_signals:

    signal_df = state_availability[
        state_availability["signal"]
        ==
        signal
    ].copy()


    contingency_table = pd.crosstab(
        signal_df["value"],
        signal_df["availability_value"]
    )


    if contingency_table.shape[0] < 2:

        print(
            f"{signal:12s} : insufficient state variation"
        )

        continue


    if contingency_table.shape[1] < 2:

        print(
            f"{signal:12s} : insufficient availability variation"
        )

        continue


    try:

        chi2_value, p_value, degrees_freedom, expected = (
            chi2_contingency(
                contingency_table
            )
        )

    except ValueError:

        print(
            f"{signal:12s} : statistical test unavailable"
        )

        continue


    effect_size = cramers_v(
        contingency_table,
        chi2_value
    )


    total_observations = int(
        contingency_table.to_numpy().sum()
    )


    significant = (
        p_value < 0.05
    )


    association_results.append(
        {
            "signal": signal,
            "observations": total_observations,
            "chi_square": chi2_value,
            "degrees_of_freedom": degrees_freedom,
            "p_value": p_value,
            "cramers_v": effect_size,
            "effect_interpretation":
                interpret_cramers_v(
                    effect_size
                ),
            "statistically_significant":
                significant
        }
    )


    print(
        f"{signal:12s} | "
        f"n={total_observations:<7,} | "
        f"chi2={chi2_value:<12.3f} | "
        f"p={p_value:<12.6g} | "
        f"V={effect_size:.4f} | "
        f"{interpret_cramers_v(effect_size)}"
    )


state_association = pd.DataFrame(
    association_results
)


# ----------------------------------------------------------------------
# 11. MULTIPLE-TESTING ADJUSTMENT
#
# We are performing several signal-level statistical tests.
#
# Bonferroni adjustment is intentionally conservative and easy to
# explain in an industrial analytics context.
# ----------------------------------------------------------------------

if not state_association.empty:

    number_of_tests = len(
        state_association
    )


    state_association[
        "bonferroni_adjusted_p_value"
    ] = (
        state_association["p_value"]
        *
        number_of_tests
    ).clip(
        upper=1.0
    )


    state_association[
        "significant_after_bonferroni"
    ] = (
        state_association[
            "bonferroni_adjusted_p_value"
        ]
        <
        0.05
    )


    state_association = (
        state_association
        .sort_values(
            "cramers_v",
            ascending=False
        )
        .reset_index(
            drop=True
        )
    )


# ----------------------------------------------------------------------
# 12. STATE-LEVEL ASSOCIATION DETAILS
# ----------------------------------------------------------------------

print()
print("BUILDING STATE-LEVEL ASSOCIATION DETAILS")
print("-" * 70)


state_detail_results = []


for signal in analysis_signals:

    signal_df = state_availability[
        state_availability["signal"]
        ==
        signal
    ].copy()


    if signal_df.empty:

        continue


    contingency_table = pd.crosstab(
        signal_df["value"],
        signal_df["availability_value"]
    )


    if contingency_table.empty:

        continue


    total = (
        contingency_table
        .to_numpy()
        .sum()
    )


    for state_value in contingency_table.index:

        row_total = (
            contingency_table
            .loc[state_value]
            .sum()
        )


        for availability_value in contingency_table.columns:

            count = (
                contingency_table
                .loc[
                    state_value,
                    availability_value
                ]
            )


            state_share = (
                count
                /
                row_total
                *
                100
            )


            overall_share = (
                count
                /
                total
                *
                100
            )


            state_detail_results.append(
                {
                    "signal": signal,
                    "state_value":
                        state_value,
                    "availability_value":
                        availability_value,
                    "observations":
                        int(count),
                    "state_total":
                        int(row_total),
                    "state_share_percent":
                        state_share,
                    "overall_share_percent":
                        overall_share
                }
            )


state_detail = pd.DataFrame(
    state_detail_results
)


state_detail = (
    state_detail
    .sort_values(
        [
            "signal",
            "observations"
        ],
        ascending=[
            True,
            False
        ]
    )
)


print(
    state_detail
    .head(40)
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 13. ESTOP / AVAILABILITY STATISTICAL TEST
# ----------------------------------------------------------------------

print()
print("ANALYSING ESTOP / AVAILABILITY ASSOCIATION")
print("-" * 70)


estop_availability = pd.read_csv(
    ESTOP_AVAILABILITY_FILE
)


print(
    f"ESTOP relationship rows : "
    f"{len(estop_availability):,}"
)


if {
    "estop_value",
    "availability_value",
    "occurrences"
}.issubset(
    estop_availability.columns
):

    estop_contingency = (
        estop_availability
        .pivot_table(
            index="estop_value",
            columns="availability_value",
            values="occurrences",
            aggfunc="sum",
            fill_value=0
        )
    )


    if (
        estop_contingency.shape[0] >= 2
        and
        estop_contingency.shape[1] >= 2
    ):

        (
            estop_chi2,
            estop_p,
            estop_dof,
            estop_expected
        ) = chi2_contingency(
            estop_contingency
        )


        estop_v = cramers_v(
            estop_contingency,
            estop_chi2
        )


        estop_total = int(
            estop_contingency
            .to_numpy()
            .sum()
        )


        estop_result = pd.DataFrame(
            [
                {
                    "observations":
                        estop_total,
                    "chi_square":
                        estop_chi2,
                    "degrees_of_freedom":
                        estop_dof,
                    "p_value":
                        estop_p,
                    "cramers_v":
                        estop_v,
                    "effect_interpretation":
                        interpret_cramers_v(
                            estop_v
                        ),
                    "statistically_significant":
                        estop_p < 0.05
                }
            ]
        )


        print(
            estop_contingency
            .to_string()
        )

        print()

        print(
            f"Chi-square       : "
            f"{estop_chi2:.6f}"
        )

        print(
            f"Degrees freedom  : "
            f"{estop_dof}"
        )

        print(
            f"P-value          : "
            f"{estop_p:.6g}"
        )

        print(
            f"Cramer's V       : "
            f"{estop_v:.6f}"
        )

        print(
            f"Effect            : "
            f"{interpret_cramers_v(estop_v)}"
        )


    else:

        print(
            "Insufficient variation for ESTOP "
            "chi-square analysis."
        )

        estop_result = pd.DataFrame()


else:

    print(
        "Required ESTOP columns are missing."
    )

    estop_result = pd.DataFrame()


# ----------------------------------------------------------------------
# 14. MACHINE STATE TRANSITION STATISTICS
# ----------------------------------------------------------------------

print()
print("ANALYSING MACHINE STATE TRANSITIONS")
print("-" * 70)


machine_transitions = pd.read_csv(
    MACHINE_STATE_TRANSITION_FILE
)


if machine_transitions.empty:

    transition_statistics = pd.DataFrame()

else:

    transition_statistics = (
        machine_transitions
        .groupby("signal")
        .agg(
            total_transition_events=(
                "transition_count",
                "sum"
            ),
            distinct_transition_types=(
                "transition_count",
                "size"
            ),
            maximum_transition_frequency=(
                "transition_count",
                "max"
            ),
            mean_transition_frequency=(
                "transition_count",
                "mean"
            )
        )
        .reset_index()
    )


    transition_statistics[
        "transition_concentration_percent"
    ] = (
        transition_statistics[
            "maximum_transition_frequency"
        ]
        /
        transition_statistics[
            "total_transition_events"
        ]
        *
        100
    )


    transition_statistics = (
        transition_statistics
        .sort_values(
            "total_transition_events",
            ascending=False
        )
    )


print(
    transition_statistics
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 15. SYNCHRONIZED TRANSITION STATISTICS
# ----------------------------------------------------------------------

print()
print("ANALYSING SYNCHRONIZED TRANSITIONS")
print("-" * 70)


synchronized = pd.read_csv(
    SYNCHRONIZED_TRANSITIONS_FILE
)


if synchronized.empty:

    synchronized_statistics = pd.DataFrame(
        [
            {
                "synchronized_windows": 0,
                "mean_transitions_per_window": np.nan,
                "median_transitions_per_window": np.nan,
                "maximum_transitions_per_window": 0,
                "mean_window_duration_seconds": np.nan,
                "median_window_duration_seconds": np.nan
            }
        ]
    )

else:

    synchronized_statistics = pd.DataFrame(
        [
            {
                "synchronized_windows":
                    len(synchronized),

                "mean_transitions_per_window":
                    synchronized[
                        "transition_count"
                    ].mean(),

                "median_transitions_per_window":
                    synchronized[
                        "transition_count"
                    ].median(),

                "maximum_transitions_per_window":
                    synchronized[
                        "transition_count"
                    ].max(),

                "mean_window_duration_seconds":
                    synchronized[
                        "window_duration_seconds"
                    ].mean(),

                "median_window_duration_seconds":
                    synchronized[
                        "window_duration_seconds"
                    ].median()
            }
        ]
    )


print(
    synchronized_statistics
    .to_string(
        index=False
    )
)


# ----------------------------------------------------------------------
# 16. IDENTIFY STRONGEST STATE ASSOCIATIONS
# ----------------------------------------------------------------------

print()
print("IDENTIFYING STRONGEST STATISTICAL ASSOCIATIONS")
print("-" * 70)


if not state_association.empty:

    strongest_associations = (
        state_association
        .head(10)
    )


    print(
        strongest_associations
        [
            [
                "signal",
                "chi_square",
                "p_value",
                "cramers_v",
                "effect_interpretation",
                "significant_after_bonferroni"
            ]
        ]
        .to_string(
            index=False
        )
    )


else:

    strongest_associations = (
        pd.DataFrame()
    )

    print(
        "No valid statistical associations found."
    )


# ----------------------------------------------------------------------
# 17. SAVE STATISTICAL DATASETS
# ----------------------------------------------------------------------

print()
print("SAVING STATISTICAL DATASETS")
print("-" * 70)


state_association.to_csv(
    STATE_ASSOCIATION_FILE,
    index=False
)


state_detail.to_csv(
    STATE_SIGNIFICANCE_FILE,
    index=False
)


estop_result.to_csv(
    ESTOP_ASSOCIATION_FILE,
    index=False
)


transition_statistics.to_csv(
    TRANSITION_STATISTICS_FILE,
    index=False
)


synchronized_statistics.to_csv(
    SYNCHRONIZED_STATISTICS_FILE,
    index=False
)


print(
    f"State association analysis : "
    f"{STATE_ASSOCIATION_FILE}"
)

print(
    f"State-level statistics     : "
    f"{STATE_SIGNIFICANCE_FILE}"
)

print(
    f"ESTOP association          : "
    f"{ESTOP_ASSOCIATION_FILE}"
)

print(
    f"Transition statistics      : "
    f"{TRANSITION_STATISTICS_FILE}"
)

print(
    f"Synchronized statistics    : "
    f"{SYNCHRONIZED_STATISTICS_FILE}"
)


# ----------------------------------------------------------------------
# 18. GENERATE STATISTICAL SUMMARY
# ----------------------------------------------------------------------

print()
print("GENERATING STATISTICAL SUMMARY")
print("-" * 70)


with open(
    STATISTICAL_SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "=" * 70 + "\n"
    )

    report.write(
        "GFAgie01 STATISTICAL EVENT / STATE ANALYSIS\n"
    )

    report.write(
        "=" * 70 + "\n\n"
    )


    report.write(
        "ANALYTICAL PURPOSE\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        "This analysis evaluates statistical associations between "
        "machine-state signals and machine availability.\n"
    )

    report.write(
        "Chi-square tests are used for categorical association, "
        "while Cramer's V is used as the effect-size measure.\n"
    )

    report.write(
        "Statistical association does not establish causality.\n\n"
    )


    report.write(
        "STATE / AVAILABILITY ASSOCIATIONS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not state_association.empty:

        report.write(
            state_association
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No valid associations calculated."
        )


    report.write(
        "\n\n"
    )


    report.write(
        "STRONGEST ASSOCIATIONS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not strongest_associations.empty:

        report.write(
            strongest_associations[
                [
                    "signal",
                    "chi_square",
                    "p_value",
                    "cramers_v",
                    "effect_interpretation",
                    "significant_after_bonferroni"
                ]
            ]
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No associations available."
        )


    report.write(
        "\n\n"
    )


    report.write(
        "ESTOP / AVAILABILITY ASSOCIATION\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not estop_result.empty:

        report.write(
            estop_result
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "ESTOP statistical association "
            "could not be calculated."
        )


    report.write(
        "\n\n"
    )


    report.write(
        "MACHINE STATE TRANSITION STATISTICS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )


    if not transition_statistics.empty:

        report.write(
            transition_statistics
            .to_string(
                index=False
            )
        )

    else:

        report.write(
            "No machine-state transition statistics available."
        )


    report.write(
        "\n\n"
    )


    report.write(
        "SYNCHRONIZED TRANSITION STATISTICS\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        synchronized_statistics
        .to_string(
            index=False
        )
    )


    report.write(
        "\n\n"
    )


    report.write(
        "INTERPRETATION GUIDANCE\n"
    )

    report.write(
        "-" * 70 + "\n"
    )

    report.write(
        "A low p-value indicates evidence against independence "
        "between the machine-state signal and availability.\n"
    )

    report.write(
        "Cramer's V measures the strength of the categorical "
        "association independently of sample size.\n"
    )

    report.write(
        "The Bonferroni-adjusted results provide a conservative "
        "correction for the multiple signal-level tests.\n"
    )

    report.write(
        "These results identify statistical relationships, "
        "not causal mechanisms.\n"
    )


# ----------------------------------------------------------------------
# 19. FINAL SUMMARY
# ----------------------------------------------------------------------

print()
print("=" * 70)
print("GFAgie01 STATISTICAL EVENT / STATE ANALYSIS COMPLETE")
print("=" * 70)

print()

print(
    f"Signals statistically analysed : "
    f"{len(state_association):,}"
)

if not state_association.empty:

    significant_count = int(
        state_association[
            "statistically_significant"
        ].sum()
    )

    bonferroni_count = int(
        state_association[
            "significant_after_bonferroni"
        ].sum()
    )

    print(
        f"Significant associations       : "
        f"{significant_count:,}"
    )

    print(
        f"Bonferroni-significant         : "
        f"{bonferroni_count:,}"
    )

    strongest_signal = (
        state_association
        .iloc[0]["signal"]
    )

    strongest_v = (
        state_association
        .iloc[0]["cramers_v"]
    )

    print(
        f"Strongest association          : "
        f"{strongest_signal}"
    )

    print(
        f"Strongest Cramer's V           : "
        f"{strongest_v:.6f}"
    )


print()

print(
    "OUTPUT DATASETS"
)

print(
    "-" * 70
)

print(
    STATE_ASSOCIATION_FILE
)

print(
    STATE_SIGNIFICANCE_FILE
)

print(
    ESTOP_ASSOCIATION_FILE
)

print(
    TRANSITION_STATISTICS_FILE
)

print(
    SYNCHRONIZED_STATISTICS_FILE
)

print(
    STATISTICAL_SUMMARY_FILE
)

print()

print("=" * 70)
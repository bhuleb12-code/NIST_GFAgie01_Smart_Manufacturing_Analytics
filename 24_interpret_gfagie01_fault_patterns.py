import os
import pandas as pd
import numpy as np


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 FAULT CODE INTERPRETATION & PATTERN PROFILING")
print("=" * 70)


# ======================================================================
# 1. PROJECT PATHS
# ======================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "03_Analysis_Data"
)

RAW_DIR = os.path.join(
    BASE_DIR,
    "01_Raw_Data"
)

os.makedirs(ANALYSIS_DIR, exist_ok=True)


# ======================================================================
# 2. HELPER FUNCTIONS
# ======================================================================

def clean_code(value):

    if pd.isna(value):
        return np.nan

    value = str(value).strip()

    if value == "":
        return np.nan

    return value


def first_existing_column(df, candidates):

    for column in candidates:

        if column in df.columns:
            return column

    return None


def numeric(df, column):

    if column in df.columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df


def aggregate_unique(df, key):

    if df.empty or key not in df.columns:
        return df

    return (
        df
        .drop_duplicates(subset=[key])
        .copy()
    )


# ======================================================================
# 3. LOCATE ANALYTICAL DATA
# ======================================================================

print()
print("LOCATING ANALYTICAL DATA")
print("-" * 70)


sequence_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_sequence_analysis.csv"
)

progression_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_progression_paths.csv"
)

entry_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_high_risk_entry_faults.csv"
)

leading_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_faults_leading_to_high_risk.csv"
)

loop_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_loop_analysis.csv"
)

position_file = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_position_risk_analysis.csv"
)


required_files = {
    "Sequence analysis": sequence_file,
    "Progression paths": progression_file,
    "High-risk entry": entry_file,
    "Leading faults": leading_file,
    "Fault loops": loop_file,
    "Position risk": position_file
}


missing_files = []

for label, path in required_files.items():

    if os.path.exists(path):

        print(f"{label:<25}: FOUND")

    else:

        print(f"{label:<25}: NOT FOUND")
        missing_files.append(label)


if missing_files:

    print()
    print("ERROR")
    print("-" * 70)
    print("The following analytical files are missing:")

    for item in missing_files:
        print(f"  - {item}")

    print()
    print("Run the preceding analytical scripts before running Script 24.")

    raise SystemExit(1)


# ======================================================================
# 4. LOAD ANALYTICAL DATA
# ======================================================================

print()
print("LOADING ANALYTICAL DATA")
print("-" * 70)


sequence_df = pd.read_csv(
    sequence_file,
    dtype=str
)

progression_df = pd.read_csv(
    progression_file,
    dtype=str
)

entry_df = pd.read_csv(
    entry_file,
    dtype=str
)

leading_df = pd.read_csv(
    leading_file,
    dtype=str
)

loop_df = pd.read_csv(
    loop_file,
    dtype=str
)

position_df = pd.read_csv(
    position_file,
    dtype=str
)


print(f"Sequence records       : {len(sequence_df):,}")
print(f"Progression paths      : {len(progression_df):,}")
print(f"High-risk entry faults : {len(entry_df):,}")
print(f"Leading faults         : {len(leading_df):,}")
print(f"Fault loops            : {len(loop_df):,}")
print(f"Position records       : {len(position_df):,}")


# ======================================================================
# 5. NORMALISE ANALYTICAL DATA
# ======================================================================

print()
print("NORMALISING ANALYTICAL DATA")
print("-" * 70)


for df in [
    sequence_df,
    progression_df,
    entry_df,
    leading_df,
    loop_df,
    position_df
]:

    if "diagnostic_code" in df.columns:

        df["diagnostic_code"] = (
            df["diagnostic_code"]
            .apply(clean_code)
        )

    if "next_fault_code" in df.columns:

        df["next_fault_code"] = (
            df["next_fault_code"]
            .apply(clean_code)
        )


# ======================================================================
# 6. LOCATE THE ACTUAL RAW GFAgie01 DATA
# ======================================================================

print()
print("LOCATING RAW GFAgie01 DATA")
print("-" * 70)


# IMPORTANT:
# Do NOT search for any CSV merely containing "GFAgie01".
# That can incorrectly select analytical files such as:
#
# GFAgie01_active_event_context.csv
#
# We specifically search for the actual raw GFAgie01.csv.

raw_file = None

preferred_names = [
    "GFAgie01.csv",
    "GFAgie01.CSV"
]


# First search the raw-data directory.
if os.path.exists(RAW_DIR):

    for root, dirs, files in os.walk(RAW_DIR):

        for file in files:

            if file.lower() == "gfagie01.csv":

                raw_file = os.path.join(
                    root,
                    file
                )

                break

        if raw_file:
            break


# If not found, search entire project but only accept exact
# GFAgie01.csv and exclude analytical output.
if raw_file is None:

    for root, dirs, files in os.walk(BASE_DIR):

        # Never use files inside the analysis directory.
        if os.path.abspath(root).startswith(
            os.path.abspath(ANALYSIS_DIR)
        ):
            continue

        for file in files:

            if file.lower() == "gfagie01.csv":

                raw_file = os.path.join(
                    root,
                    file
                )

                break

        if raw_file:
            break


if raw_file:

    print(
        f"Raw data file          : {raw_file}"
    )

else:

    print(
        "Raw GFAgie01 CSV       : NOT FOUND"
    )

    print()
    print(
        "WARNING: The actual raw GFAgie01.csv could not be located."
    )

    print(
        "The analysis will continue using analytical datasets only."
    )


# ======================================================================
# 7. LOAD RAW DATA
# ======================================================================

raw_df = pd.DataFrame()


if raw_file:

    try:

        raw_df = pd.read_csv(
            raw_file,
            low_memory=False
        )

        print(
            f"Raw records            : {len(raw_df):,}"
        )

        print(
            f"Raw columns            : {len(raw_df.columns):,}"
        )

    except Exception as error:

        print()
        print("WARNING")
        print("-" * 70)

        print(
            f"Could not load raw GFAgie01 CSV: {error}"
        )

        raw_df = pd.DataFrame()


# ======================================================================
# 8. IDENTIFY RAW COLUMNS
# ======================================================================

print()
print("IDENTIFYING RAW DATA STRUCTURE")
print("-" * 70)


raw_code_column = first_existing_column(
    raw_df,
    [
        "diagnostic_code",
        "DiagnosticCode",
        "diagnosticCode",
        "fault_code",
        "FaultCode",
        "code",
        "Code"
    ]
)


raw_message_column = first_existing_column(
    raw_df,
    [
        "diagnostic_message",
        "DiagnosticMessage",
        "diagnosticMessage",
        "fault_message",
        "FaultMessage",
        "message",
        "Message"
    ]
)


raw_signal_column = first_existing_column(
    raw_df,
    [
        "signal",
        "Signal",
        "signal_name",
        "SignalName",
        "tag",
        "Tag"
    ]
)


raw_timestamp_column = first_existing_column(
    raw_df,
    [
        "event_timestamp",
        "EventTimestamp",
        "timestamp",
        "Timestamp",
        "datetime",
        "DateTime"
    ]
)


print(
    f"Diagnostic code column : "
    f"{raw_code_column if raw_code_column else 'NOT FOUND'}"
)

print(
    f"Diagnostic message     : "
    f"{raw_message_column if raw_message_column else 'NOT FOUND'}"
)

print(
    f"Signal column          : "
    f"{raw_signal_column if raw_signal_column else 'NOT FOUND'}"
)

print(
    f"Timestamp column       : "
    f"{raw_timestamp_column if raw_timestamp_column else 'NOT FOUND'}"
)


# ======================================================================
# 9. BUILD FAULT REFERENCE TABLE
# ======================================================================

print()
print("BUILDING FAULT REFERENCE TABLE")
print("-" * 70)


fault_reference = pd.DataFrame()


if (
    not raw_df.empty
    and raw_code_column
):

    reference_columns = [
        raw_code_column
    ]

    if raw_message_column:
        reference_columns.append(
            raw_message_column
        )

    if raw_signal_column:
        reference_columns.append(
            raw_signal_column
        )

    reference_df = raw_df[
        reference_columns
    ].copy()

    reference_df["diagnostic_code"] = (
        reference_df[raw_code_column]
        .apply(clean_code)
    )

    if raw_message_column:

        reference_df["diagnostic_message"] = (
            reference_df[raw_message_column]
            .astype(str)
            .str.strip()
        )

    if raw_signal_column:

        reference_df["signal"] = (
            reference_df[raw_signal_column]
            .astype(str)
            .str.strip()
        )

    keep_columns = [
        "diagnostic_code"
    ]

    if "diagnostic_message" in reference_df.columns:
        keep_columns.append(
            "diagnostic_message"
        )

    if "signal" in reference_df.columns:
        keep_columns.append(
            "signal"
        )

    fault_reference = (
        reference_df[
            keep_columns
        ]
        .dropna(
            subset=["diagnostic_code"]
        )
    )

    print(
        f"Reference records       : "
        f"{len(fault_reference):,}"
    )

    print(
        f"Unique code descriptions: "
        f"{fault_reference['diagnostic_code'].nunique():,}"
    )

else:

    print(
        "No raw fault reference table could be constructed."
    )


# ======================================================================
# 10. BUILD FAULT POPULATION
# ======================================================================

print()
print("BUILDING FAULT POPULATION")
print("-" * 70)


fault_codes = set()


for df in [
    sequence_df,
    progression_df,
    entry_df,
    leading_df,
    loop_df,
    position_df
]:

    if "diagnostic_code" in df.columns:

        fault_codes.update(
            df["diagnostic_code"]
            .dropna()
            .tolist()
        )

    if "next_fault_code" in df.columns:

        fault_codes.update(
            df["next_fault_code"]
            .dropna()
            .tolist()
        )


fault_profile = pd.DataFrame(
    {
        "diagnostic_code":
            sorted(fault_codes)
    }
)


print(
    f"Unique fault codes      : "
    f"{len(fault_profile):,}"
)


# ======================================================================
# 11. FAULT FREQUENCY
# ======================================================================

print()
print("CALCULATING FAULT FREQUENCY")
print("-" * 70)


if {
    "diagnostic_code",
    "episode_id"
}.issubset(sequence_df.columns):

    sequence_frequency = (
        sequence_df
        .groupby("diagnostic_code")
        .agg(
            fault_occurrences=(
                "diagnostic_code",
                "size"
            ),
            episodes=(
                "episode_id",
                "nunique"
            )
        )
        .reset_index()
    )

else:

    sequence_frequency = (
        sequence_df
        .groupby("diagnostic_code")
        .size()
        .reset_index(
            name="fault_occurrences"
        )
    )

    sequence_frequency["episodes"] = 0


fault_profile = fault_profile.merge(
    sequence_frequency,
    on="diagnostic_code",
    how="left"
)


# ======================================================================
# 12. PROGRESSION-BASED RISK PROFILE
# ======================================================================

print()
print("CALCULATING RISK PROFILE")
print("-" * 70)


progression_work = progression_df.copy()


for column in [
    "transition_count",
    "episodes",
    "average_risk_score",
    "high_risk_transitions",
    "high_risk_share_percent",
    "progression_risk_score"
]:

    if column in progression_work.columns:

        progression_work[column] = pd.to_numeric(
            progression_work[column],
            errors="coerce"
        )


# ----------------------------------------------------------------------
# Risk must be derived from progression evidence.
#
# The previous version relied on sequence_df["risk_score"], which was
# zero / unsuitable for this analytical purpose.
# ----------------------------------------------------------------------

if {
    "diagnostic_code",
    "transition_count",
    "average_risk_score"
}.issubset(progression_work.columns):

    progression_work["risk_weight"] = (
        progression_work[
            "transition_count"
        ].fillna(0)
    )

    progression_work["weighted_risk"] = (
        progression_work[
            "average_risk_score"
        ].fillna(0)
        *
        progression_work[
            "risk_weight"
        ]
    )

    risk_aggregation = (
        progression_work
        .groupby("diagnostic_code")
        .agg(
            total_transitions=(
                "transition_count",
                "sum"
            ),
            weighted_risk=(
                "weighted_risk",
                "sum"
            )
        )
        .reset_index()
    )

    risk_aggregation[
        "average_risk_score"
    ] = np.where(
        risk_aggregation[
            "total_transitions"
        ] > 0,
        risk_aggregation[
            "weighted_risk"
        ]
        /
        risk_aggregation[
            "total_transitions"
        ],
        0
    )

    risk_aggregation = risk_aggregation[
        [
            "diagnostic_code",
            "average_risk_score"
        ]
    ]

    fault_profile = fault_profile.merge(
        risk_aggregation,
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "average_risk_score"
    ] = 0


# ======================================================================
# 13. HIGH-RISK CONCENTRATION
# ======================================================================

if {
    "diagnostic_code",
    "transition_count",
    "high_risk_transitions"
}.issubset(progression_work.columns):

    high_risk_aggregation = (
        progression_work
        .groupby("diagnostic_code")
        .agg(
            total_transitions=(
                "transition_count",
                "sum"
            ),
            high_risk_transitions=(
                "high_risk_transitions",
                "sum"
            )
        )
        .reset_index()
    )

    high_risk_aggregation[
        "high_risk_share_percent"
    ] = np.where(
        high_risk_aggregation[
            "total_transitions"
        ] > 0,

        (
            high_risk_aggregation[
                "high_risk_transitions"
            ]
            /
            high_risk_aggregation[
                "total_transitions"
            ]
            * 100
        ),

        0
    )

    fault_profile = fault_profile.merge(
        high_risk_aggregation[
            [
                "diagnostic_code",
                "high_risk_share_percent"
            ]
        ],
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "high_risk_share_percent"
    ] = 0


fault_profile[
    "average_risk_score"
] = pd.to_numeric(
    fault_profile[
        "average_risk_score"
    ],
    errors="coerce"
).fillna(0)


fault_profile[
    "high_risk_share_percent"
] = pd.to_numeric(
    fault_profile[
        "high_risk_share_percent"
    ],
    errors="coerce"
).fillna(0)


# ======================================================================
# 14. HIGH-RISK ENTRY PROFILE
# ======================================================================

print()
print("CALCULATING HIGH-RISK ENTRY ROLE")
print("-" * 70)


if "diagnostic_code" in entry_df.columns:

    entry_work = entry_df.copy()

    for column in [
        "high_risk_episode_count",
        "average_entry_position"
    ]:

        if column in entry_work.columns:

            entry_work[column] = pd.to_numeric(
                entry_work[column],
                errors="coerce"
            )

    entry_columns = [
        "diagnostic_code"
    ]

    for column in [
        "high_risk_episode_count",
        "average_entry_position"
    ]:

        if column in entry_work.columns:
            entry_columns.append(column)

    entry_work = entry_work[
        entry_columns
    ]

    entry_work = (
        entry_work
        .groupby("diagnostic_code", as_index=False)
        .agg({
            column:
                "max"
            for column in entry_columns
            if column != "diagnostic_code"
        })
    )

    fault_profile = fault_profile.merge(
        entry_work,
        on="diagnostic_code",
        how="left"
    )


if "high_risk_episode_count" not in fault_profile.columns:

    fault_profile[
        "high_risk_episode_count"
    ] = 0


fault_profile[
    "high_risk_episode_count"
] = pd.to_numeric(
    fault_profile[
        "high_risk_episode_count"
    ],
    errors="coerce"
).fillna(0)


# ======================================================================
# 15. FAULT LOOP PROFILE
# ======================================================================

print()
print("CALCULATING FAULT LOOP PROFILE")
print("-" * 70)


if {
    "diagnostic_code",
    "next_fault_code",
    "transition_count"
}.issubset(loop_df.columns):

    loop_work = loop_df.copy()

    loop_work["transition_count"] = pd.to_numeric(
        loop_work["transition_count"],
        errors="coerce"
    ).fillna(0)

    self_loops = loop_work[
        loop_work["diagnostic_code"]
        ==
        loop_work["next_fault_code"]
    ]

    loop_profile = (
        self_loops
        .groupby("diagnostic_code")
        .agg(
            repeated_loop_count=(
                "transition_count",
                "sum"
            )
        )
        .reset_index()
    )

    fault_profile = fault_profile.merge(
        loop_profile,
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "repeated_loop_count"
    ] = 0


fault_profile[
    "repeated_loop_count"
] = pd.to_numeric(
    fault_profile[
        "repeated_loop_count"
    ],
    errors="coerce"
).fillna(0)


# ======================================================================
# 16. MOST COMMON NEXT FAULT
# ======================================================================

print()
print("CALCULATING NEXT-FAULT RELATIONSHIPS")
print("-" * 70)


if {
    "diagnostic_code",
    "next_fault_code",
    "transition_count"
}.issubset(progression_work.columns):

    next_fault = (
        progression_work
        .sort_values(
            [
                "diagnostic_code",
                "transition_count"
            ],
            ascending=[
                True,
                False
            ]
        )
        .drop_duplicates(
            subset=["diagnostic_code"]
        )
        [
            [
                "diagnostic_code",
                "next_fault_code",
                "transition_count"
            ]
        ]
        .rename(
            columns={
                "next_fault_code":
                    "most_common_next_fault",
                "transition_count":
                    "most_common_next_fault_count"
            }
        )
    )

    fault_profile = fault_profile.merge(
        next_fault,
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "most_common_next_fault"
    ] = np.nan

    fault_profile[
        "most_common_next_fault_count"
    ] = 0


# ======================================================================
# 17. STRONGEST PROGRESSION PATH
# ======================================================================

print()
print("CALCULATING STRONGEST PROGRESSION PATH")
print("-" * 70)


if {
    "diagnostic_code",
    "next_fault_code",
    "progression_risk_score"
}.issubset(progression_work.columns):

    strongest_path = (
        progression_work
        .sort_values(
            "progression_risk_score",
            ascending=False
        )
        .drop_duplicates(
            subset=["diagnostic_code"]
        )
        [
            [
                "diagnostic_code",
                "next_fault_code",
                "progression_risk_score"
            ]
        ]
        .rename(
            columns={
                "next_fault_code":
                    "strongest_progression_to",
                "progression_risk_score":
                    "strongest_progression_risk_score"
            }
        )
    )

    fault_profile = fault_profile.merge(
        strongest_path,
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "strongest_progression_to"
    ] = np.nan

    fault_profile[
        "strongest_progression_risk_score"
    ] = 0


# ======================================================================
# 18. LEADING INTO HIGH-RISK EPISODES
# ======================================================================

print()
print("CALCULATING HIGH-RISK LEAD-IN ROLE")
print("-" * 70)


if "diagnostic_code" in leading_df.columns:

    leading_work = leading_df.copy()

    numeric_columns = [
        "transitions_into_high_risk",
        "episodes",
        "average_risk_score"
    ]

    for column in numeric_columns:

        if column in leading_work.columns:

            leading_work[column] = pd.to_numeric(
                leading_work[column],
                errors="coerce"
            )

    leading_columns = [
        "diagnostic_code"
    ]

    for column in [
        "transitions_into_high_risk",
        "episodes",
        "average_risk_score",
        "most_common_next_fault"
    ]:

        if column in leading_work.columns:

            leading_columns.append(column)

    leading_work = leading_work[
        leading_columns
    ]

    rename_map = {
        "transitions_into_high_risk":
            "transitions_into_high_risk_episodes",

        "episodes":
            "high_risk_lead_in_episodes",

        "average_risk_score":
            "lead_in_average_risk_score",

        "most_common_next_fault":
            "high_risk_next_fault"
    }

    leading_work = leading_work.rename(
        columns=rename_map
    )

    # Prevent duplicate diagnostic-code rows.
    aggregation = {}

    for column in leading_work.columns:

        if column == "diagnostic_code":
            continue

        if column == "high_risk_next_fault":
            aggregation[column] = "first"

        else:
            aggregation[column] = "max"

    leading_work = (
        leading_work
        .groupby(
            "diagnostic_code",
            as_index=False
        )
        .agg(aggregation)
    )

    fault_profile = fault_profile.merge(
        leading_work,
        on="diagnostic_code",
        how="left"
    )


# ======================================================================
# 19. RAW SIGNAL PROFILE
# ======================================================================

print()
print("CALCULATING SIGNAL ASSOCIATIONS")
print("-" * 70)


if (
    not raw_df.empty
    and raw_code_column
    and raw_signal_column
):

    signal_work = raw_df[
        [
            raw_code_column,
            raw_signal_column
        ]
    ].copy()

    signal_work["diagnostic_code"] = (
        signal_work[raw_code_column]
        .apply(clean_code)
    )

    signal_work["signal"] = (
        signal_work[raw_signal_column]
        .astype(str)
        .str.strip()
    )

    signal_work = signal_work[
        signal_work["diagnostic_code"].notna()
    ]

    signal_work = signal_work[
        signal_work["signal"] != ""
    ]

    signal_counts = (
        signal_work
        .groupby(
            [
                "diagnostic_code",
                "signal"
            ]
        )
        .size()
        .reset_index(
            name="signal_occurrences"
        )
    )

    dominant_signal = (
        signal_counts
        .sort_values(
            "signal_occurrences",
            ascending=False
        )
        .drop_duplicates(
            subset=["diagnostic_code"]
        )
        .rename(
            columns={
                "signal":
                    "dominant_signal",
                "signal_occurrences":
                    "dominant_signal_occurrences"
            }
        )
    )

    fault_profile = fault_profile.merge(
        dominant_signal[
            [
                "diagnostic_code",
                "dominant_signal",
                "dominant_signal_occurrences"
            ]
        ],
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "dominant_signal"
    ] = np.nan


# ======================================================================
# 20. RAW DIAGNOSTIC MESSAGE PROFILE
# ======================================================================

print()
print("CALCULATING DIAGNOSTIC MESSAGE PROFILE")
print("-" * 70)


if (
    not raw_df.empty
    and raw_code_column
    and raw_message_column
):

    message_work = raw_df[
        [
            raw_code_column,
            raw_message_column
        ]
    ].copy()

    message_work["diagnostic_code"] = (
        message_work[raw_code_column]
        .apply(clean_code)
    )

    message_work["diagnostic_message"] = (
        message_work[raw_message_column]
        .astype(str)
        .str.strip()
    )

    message_work = message_work[
        message_work["diagnostic_code"].notna()
    ]

    message_work = message_work[
        message_work["diagnostic_message"] != ""
    ]

    message_counts = (
        message_work
        .groupby(
            [
                "diagnostic_code",
                "diagnostic_message"
            ]
        )
        .size()
        .reset_index(
            name="diagnostic_message_occurrences"
        )
    )

    dominant_message = (
        message_counts
        .sort_values(
            "diagnostic_message_occurrences",
            ascending=False
        )
        .drop_duplicates(
            subset=["diagnostic_code"]
        )
    )

    fault_profile = fault_profile.merge(
        dominant_message[
            [
                "diagnostic_code",
                "diagnostic_message",
                "diagnostic_message_occurrences"
            ]
        ],
        on="diagnostic_code",
        how="left"
    )

else:

    fault_profile[
        "diagnostic_message"
    ] = np.nan


# ======================================================================
# 21. CLASSIFY OPERATIONAL ROLE
# ======================================================================

print()
print("CLASSIFYING FAULT OPERATIONAL ROLE")
print("-" * 70)


def classify_fault_role(row):

    high_risk_share = row.get(
        "high_risk_share_percent",
        0
    )

    high_risk_entry = row.get(
        "high_risk_episode_count",
        0
    )

    loops = row.get(
        "repeated_loop_count",
        0
    )

    occurrences = row.get(
        "fault_occurrences",
        0
    )

    average_risk = row.get(
        "average_risk_score",
        0
    )

    if pd.isna(high_risk_share):
        high_risk_share = 0

    if pd.isna(high_risk_entry):
        high_risk_entry = 0

    if pd.isna(loops):
        loops = 0

    if pd.isna(occurrences):
        occurrences = 0

    if pd.isna(average_risk):
        average_risk = 0

    if high_risk_entry >= 5:

        return "HIGH_RISK_ENTRY"

    if (
        loops >= 5
        and
        high_risk_share >= 50
    ):

        return "RECURRING_HIGH_RISK"

    if (
        high_risk_share >= 75
        and
        average_risk >= 80
    ):

        return "HIGH_RISK_CONCENTRATED"

    if occurrences >= 100:

        return "FREQUENT_FAULT"

    if loops >= 3:

        return "RECURRING_FAULT"

    if high_risk_share >= 50:

        return "HIGH_RISK_PATTERN"

    return "OTHER"


fault_profile[
    "operational_role"
] = fault_profile.apply(
    classify_fault_role,
    axis=1
)


# ======================================================================
# 22. NORMALISE NUMERIC FIELDS
# ======================================================================

print()
print("NORMALISING PROFILE METRICS")
print("-" * 70)


numeric_profile_columns = [
    "fault_occurrences",
    "episodes",
    "average_risk_score",
    "high_risk_share_percent",
    "high_risk_episode_count",
    "repeated_loop_count",
    "most_common_next_fault_count",
    "strongest_progression_risk_score",
    "transitions_into_high_risk_episodes",
    "high_risk_lead_in_episodes",
    "lead_in_average_risk_score"
]


for column in numeric_profile_columns:

    if column in fault_profile.columns:

        fault_profile[column] = pd.to_numeric(
            fault_profile[column],
            errors="coerce"
        )


# ======================================================================
# 23. INVESTIGATION PRIORITY SCORE
# ======================================================================

print()
print("CALCULATING FAULT INVESTIGATION PRIORITY")
print("-" * 70)


for column in [
    "fault_occurrences",
    "episodes",
    "average_risk_score",
    "high_risk_share_percent",
    "high_risk_episode_count",
    "repeated_loop_count"
]:

    fault_profile[column] = (
        fault_profile[column]
        .fillna(0)
    )


# ----------------------------------------------------------------------
# Frequency factor
# ----------------------------------------------------------------------

max_frequency = fault_profile[
    "fault_occurrences"
].max()

if max_frequency > 0:

    frequency_factor = (
        fault_profile[
            "fault_occurrences"
        ]
        /
        max_frequency
    )

else:

    frequency_factor = 0


# ----------------------------------------------------------------------
# Risk factor
# ----------------------------------------------------------------------

risk_factor = (
    fault_profile[
        "average_risk_score"
    ]
    /
    100
)


# ----------------------------------------------------------------------
# High-risk concentration
# ----------------------------------------------------------------------

high_risk_factor = (
    fault_profile[
        "high_risk_share_percent"
    ]
    /
    100
)


# ----------------------------------------------------------------------
# Loop factor
# ----------------------------------------------------------------------

max_loops = fault_profile[
    "repeated_loop_count"
].max()

if max_loops > 0:

    loop_factor = (
        fault_profile[
            "repeated_loop_count"
        ]
        /
        max_loops
    )

else:

    loop_factor = 0


# ----------------------------------------------------------------------
# High-risk entry factor
# ----------------------------------------------------------------------

max_entry = fault_profile[
    "high_risk_episode_count"
].max()

if max_entry > 0:

    entry_factor = (
        fault_profile[
            "high_risk_episode_count"
        ]
        /
        max_entry
    )

else:

    entry_factor = 0


# ----------------------------------------------------------------------
# Strong progression factor
# ----------------------------------------------------------------------

if (
    "strongest_progression_risk_score"
    in fault_profile.columns
):

    progression_factor = (
        fault_profile[
            "strongest_progression_risk_score"
        ]
        .fillna(0)
        /
        fault_profile[
            "strongest_progression_risk_score"
        ]
        .max()
    )

    progression_factor = progression_factor.fillna(0)

else:

    progression_factor = 0


# ----------------------------------------------------------------------
# Final priority score
#
# 20% frequency
# 25% average risk
# 20% high-risk concentration
# 15% recurrence / loops
# 15% high-risk entry
# 5% progression strength
# ----------------------------------------------------------------------

fault_profile[
    "investigation_priority_score"
] = (

    frequency_factor * 20

    +

    risk_factor * 25

    +

    high_risk_factor * 20

    +

    loop_factor * 15

    +

    entry_factor * 15

    +

    progression_factor * 5

)


# ======================================================================
# 24. FINAL FAULT PROFILE
# ======================================================================

print()
print("FINALISING FAULT PROFILE")
print("-" * 70)


fault_profile = fault_profile.sort_values(
    "investigation_priority_score",
    ascending=False
)


fault_profile = fault_profile.reset_index(
    drop=True
)


# ======================================================================
# 25. DISPLAY TOP INVESTIGATION PRIORITY
# ======================================================================

print()
print("TOP FAULTS BY INVESTIGATION PRIORITY")
print("-" * 70)


display_columns = [
    "diagnostic_code",
    "fault_occurrences",
    "episodes",
    "average_risk_score",
    "high_risk_share_percent",
    "high_risk_episode_count",
    "repeated_loop_count",
    "most_common_next_fault",
    "operational_role",
    "investigation_priority_score"
]


available_display_columns = [
    column
    for column in display_columns
    if column in fault_profile.columns
]


print(
    fault_profile[
        available_display_columns
    ]
    .head(30)
    .to_string(
        index=False
    )
)


# ======================================================================
# 26. TOP HIGH-RISK FAULTS
# ======================================================================

print()
print("TOP HIGH-RISK FAULTS")
print("-" * 70)


high_risk_faults = (
    fault_profile
    .sort_values(
        [
            "average_risk_score",
            "high_risk_share_percent"
        ],
        ascending=[
            False,
            False
        ]
    )
    .head(20)
)


print(
    high_risk_faults[
        [
            "diagnostic_code",
            "fault_occurrences",
            "average_risk_score",
            "high_risk_share_percent",
            "high_risk_episode_count",
            "operational_role"
        ]
    ]
    .to_string(
        index=False
    )
)


# ======================================================================
# 27. TOP RECURRING FAULTS
# ======================================================================

print()
print("TOP RECURRING FAULTS")
print("-" * 70)


recurring_faults = (
    fault_profile
    .sort_values(
        [
            "repeated_loop_count",
            "fault_occurrences"
        ],
        ascending=[
            False,
            False
        ]
    )
    .head(20)
)


print(
    recurring_faults[
        [
            "diagnostic_code",
            "fault_occurrences",
            "episodes",
            "repeated_loop_count",
            "average_risk_score",
            "high_risk_share_percent",
            "most_common_next_fault"
        ]
    ]
    .to_string(
        index=False
    )
)


# ======================================================================
# 28. TOP HIGH-RISK ENTRY FAULTS
# ======================================================================

print()
print("TOP HIGH-RISK ENTRY FAULTS")
print("-" * 70)


entry_faults = (
    fault_profile
    .sort_values(
        "high_risk_episode_count",
        ascending=False
    )
    .head(20)
)


print(
    entry_faults[
        [
            "diagnostic_code",
            "high_risk_episode_count",
            "average_entry_position",
            "fault_occurrences",
            "average_risk_score",
            "most_common_next_fault"
        ]
    ]
    .to_string(
        index=False
    )
)


# ======================================================================
# 29. KEY PROGRESSION RELATIONSHIPS
# ======================================================================

print()
print("MOST IMPORTANT FAULT PROGRESSION RELATIONSHIPS")
print("-" * 70)


progression_display_columns = [
    "diagnostic_code",
    "next_fault_code",
    "transition_count",
    "episodes",
    "average_risk_score",
    "high_risk_share_percent",
    "progression_risk_score"
]


progression_display_columns = [
    column
    for column in progression_display_columns
    if column in progression_work.columns
]


top_progressions = (
    progression_work
    .sort_values(
        "progression_risk_score",
        ascending=False
    )
    .head(30)
)


print(
    top_progressions[
        progression_display_columns
    ]
    .to_string(
        index=False
    )
)


# ======================================================================
# 30. GENERATE INTERPRETATION REPORT
# ======================================================================

print()
print("GENERATING INTERPRETATION REPORT")
print("-" * 70)


report_lines = []


report_lines.append(
    "GFAgie01 FAULT CODE INTERPRETATION REPORT"
)

report_lines.append(
    "=" * 60
)

report_lines.append("")


report_lines.append(
    "DATASET OVERVIEW"
)

report_lines.append(
    f"Unique fault codes analysed: "
    f"{len(fault_profile):,}"
)

report_lines.append(
    f"Sequence records analysed: "
    f"{len(sequence_df):,}"
)

report_lines.append(
    f"Progression relationships analysed: "
    f"{len(progression_df):,}"
)

report_lines.append("")


report_lines.append(
    "TOP INVESTIGATION PRIORITY FAULTS"
)

report_lines.append(
    "-" * 60
)


for _, row in fault_profile.head(15).iterrows():

    code = row["diagnostic_code"]

    occurrences = int(
        row["fault_occurrences"]
    )

    episodes = int(
        row["episodes"]
    )

    risk = row[
        "average_risk_score"
    ]

    high_share = row[
        "high_risk_share_percent"
    ]

    priority = row[
        "investigation_priority_score"
    ]

    role = row[
        "operational_role"
    ]

    next_fault = row.get(
        "most_common_next_fault",
        np.nan
    )

    report_lines.append(
        f"Fault code: {code}"
    )

    report_lines.append(
        f"  Occurrences: {occurrences:,}"
    )

    report_lines.append(
        f"  Episodes: {episodes:,}"
    )

    report_lines.append(
        f"  Average progression risk: {risk:.3f}"
    )

    report_lines.append(
        f"  High-risk share: {high_share:.2f}%"
    )

    report_lines.append(
        f"  Investigation priority: {priority:.3f}"
    )

    report_lines.append(
        f"  Operational role: {role}"
    )

    if pd.notna(next_fault):

        report_lines.append(
            f"  Most common next fault: {next_fault}"
        )

    if (
        "diagnostic_message"
        in fault_profile.columns
    ):

        message = row[
            "diagnostic_message"
        ]

        if pd.notna(message):

            report_lines.append(
                f"  Diagnostic message: {message}"
            )

    if (
        "dominant_signal"
        in fault_profile.columns
    ):

        signal = row[
            "dominant_signal"
        ]

        if pd.notna(signal):

            report_lines.append(
                f"  Dominant signal: {signal}"
            )

    report_lines.append("")


# ======================================================================
# 31. SAVE FAULT PROFILE
# ======================================================================

print()
print("SAVING OUTPUT DATASETS")
print("-" * 70)


profile_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_code_interpretation_profile.csv"
)


fault_profile.to_csv(
    profile_output,
    index=False
)


print(
    f"Fault profile       : {profile_output}"
)


# ======================================================================
# 32. SAVE PRIORITY FAULTS
# ======================================================================

priority_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_investigation_priority.csv"
)


fault_profile[
    available_display_columns
].head(30).to_csv(
    priority_output,
    index=False
)


print(
    f"Priority faults     : {priority_output}"
)


# ======================================================================
# 33. SAVE PROGRESSION SUMMARY
# ======================================================================

progression_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_key_progression_relationships.csv"
)


top_progressions.to_csv(
    progression_output,
    index=False
)


print(
    f"Key progressions    : {progression_output}"
)


# ======================================================================
# 34. SAVE TEXT REPORT
# ======================================================================

report_output = os.path.join(
    ANALYSIS_DIR,
    "GFAgie01_fault_interpretation_report.txt"
)


with open(
    report_output,
    "w",
    encoding="utf-8"
) as report_file:

    report_file.write(
        "\n".join(report_lines)
    )


print(
    f"Interpretation report: {report_output}"
)


# ======================================================================
# 35. FINAL SUMMARY
# ======================================================================

print()
print("=" * 70)
print("FAULT CODE INTERPRETATION ANALYSIS SUMMARY")
print("=" * 70)


print(
    f"Unique fault codes       : "
    f"{len(fault_profile):,}"
)

print(
    f"Fault records analysed   : "
    f"{len(sequence_df):,}"
)

print(
    f"Progression relationships: "
    f"{len(progression_df):,}"
)

print(
    f"High-risk entry faults   : "
    f"{(fault_profile['high_risk_episode_count'] > 0).sum():,}"
)

print(
    f"Faults with loops        : "
    f"{(fault_profile['repeated_loop_count'] > 0).sum():,}"
)


print()
print("TOP INVESTIGATION PRIORITY")
print("-" * 70)


for _, row in fault_profile.head(10).iterrows():

    print(
        f"{str(row['diagnostic_code']):<12}"
        f" | occurrences={int(row['fault_occurrences']):<5}"
        f" | risk={row['average_risk_score']:.2f}"
        f" | high-risk={row['high_risk_share_percent']:.1f}%"
        f" | priority={row['investigation_priority_score']:.2f}"
        f" | role={row['operational_role']}"
    )


print()
print("=" * 70)
print("GFAgie01 FAULT CODE INTERPRETATION COMPLETE")
print("=" * 70)
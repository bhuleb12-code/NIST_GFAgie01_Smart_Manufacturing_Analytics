import pandas as pd

print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("RAW MACHINE DATA PROFILE")
print("=" * 70)

# ----------------------------------------------------------------------
# 1. FILE
# ----------------------------------------------------------------------

input_file = (
    r"raw\GFAgie01\GFAgie01-20160502-20160503.txt"
)

# ----------------------------------------------------------------------
# 2. LOAD RAW DATA
# ----------------------------------------------------------------------

df = pd.read_csv(
    input_file,
    sep="|",
    header=None,
    names=[
        "timestamp",
        "data_item",
        "value",
        "code",
        "field_5",
        "field_6",
        "message"
    ]
)

# ----------------------------------------------------------------------
# 3. REMOVE EMPTY PLACEHOLDER FIELDS
# ----------------------------------------------------------------------

df = df.drop(columns=["field_5", "field_6"])

# ----------------------------------------------------------------------
# 4. BASIC PROFILE
# ----------------------------------------------------------------------

print("\nDATASET SHAPE")
print("-" * 70)

print(f"Rows    : {len(df):,}")
print(f"Columns : {len(df.columns)}")

print("\nCOLUMN NAMES")
print("-" * 70)

print(df.columns.tolist())

print("\nCOLUMN TYPES")
print("-" * 70)

print(df.dtypes)

# ----------------------------------------------------------------------
# 5. TIMESTAMP
# ----------------------------------------------------------------------

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    utc=True
)

print("\nTIME RANGE")
print("-" * 70)

print(f"Earliest : {df['timestamp'].min()}")
print(f"Latest   : {df['timestamp'].max()}")

# ----------------------------------------------------------------------
# 6. UNIQUE DATA ITEMS
# ----------------------------------------------------------------------

print("\nUNIQUE DATA ITEMS")
print("-" * 70)

print(f"Count : {df['data_item'].nunique()}")

print("\nDATA ITEM FREQUENCY")
print("-" * 70)

print(
    df["data_item"]
    .value_counts()
    .to_string()
)

# ----------------------------------------------------------------------
# 7. MISSING VALUES
# ----------------------------------------------------------------------

print("\nMISSING VALUES")
print("-" * 70)

print(
    df.isna()
    .sum()
    .to_string()
)

# ----------------------------------------------------------------------
# 8. UNAVAILABLE VALUES
# ----------------------------------------------------------------------

print("\nUNAVAILABLE VALUES")
print("-" * 70)

unavailable = (
    df["value"] == "UNAVAILABLE"
).sum()

print(f"Count : {unavailable:,}")

print(
    f"Rate  : {unavailable / len(df) * 100:.2f}%"
)

# ----------------------------------------------------------------------
# 9. FAULT / WARNING EVENTS
# ----------------------------------------------------------------------

print("\nFAULT / WARNING EVENTS")
print("-" * 70)

events = df[
    df["message"].notna()
]

print(
    f"Events with messages : {len(events):,}"
)

if len(events) > 0:

    print("\nEvent severity:")
    print(
        events["value"]
        .value_counts()
        .to_string()
    )

    print("\nEvent codes:")
    print(
        events["code"]
        .value_counts()
        .to_string()
    )

    print("\nEvent messages:")
    print(
        events["message"]
        .value_counts()
        .to_string()
    )

# ----------------------------------------------------------------------
# 10. SAMPLE VALUES BY DATA ITEM
# ----------------------------------------------------------------------

print("\nSAMPLE VALUES BY DATA ITEM")
print("-" * 70)

for item in df["data_item"].drop_duplicates():

    values = (
        df.loc[
            df["data_item"] == item,
            "value"
        ]
        .dropna()
        .drop_duplicates()
        .head(5)
        .tolist()
    )

    print(
        f"{item:20} : {values}"
    )

# ----------------------------------------------------------------------
# 11. FIRST 10 RECORDS
# ----------------------------------------------------------------------

print("\nFIRST 10 RECORDS")
print("-" * 70)

print(
    df.head(10)
    .to_string(index=False)
)

# ----------------------------------------------------------------------
# 12. LAST 10 RECORDS
# ----------------------------------------------------------------------

print("\nLAST 10 RECORDS")
print("-" * 70)

print(
    df.tail(10)
    .to_string(index=False)
)

# ----------------------------------------------------------------------
# 13. COMPLETE
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("PROFILE COMPLETE")
print("=" * 70)
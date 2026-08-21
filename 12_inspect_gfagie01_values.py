from pathlib import Path
from collections import defaultdict


PROJECT_ROOT = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = PROJECT_ROOT / "raw" / "GFAgie01"


TARGET_SIGNALS = {
    "execution",
    "mode",
    "system",
    "logic",
    "motion",
    "cnc_temp",
    "servo",
    "comms",
    "pneumatic",
    "hydraulic",
    "avail",
    "estop",
    "move",
    "GFAgie01_asset_chg",
    "GFAgie01_asset_rem",
    "CuttingTool",
}


values = defaultdict(set)


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 SIGNAL VALUE INSPECTION")
print("=" * 70)

files = list(RAW_DIR.glob("*.txt"))

print()
print(f"Files found : {len(files):,}")
print()

for file in files:

    with open(
        file,
        "r",
        encoding="utf-8",
        errors="replace"
    ) as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            parts = line.split("|")

            if len(parts) < 3:
                continue

            signal = parts[1].strip()
            value = "|".join(parts[2:]).strip()

            if signal in TARGET_SIGNALS:
                values[signal].add(value)


print()
print("SIGNAL VALUES")
print("-" * 70)

for signal in sorted(values):

    print()
    print(signal)
    print("-" * 70)

    for value in sorted(values[signal]):

        print(value)

print()
print("=" * 70)
print("INSPECTION COMPLETE")
print("=" * 70)
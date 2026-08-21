from pathlib import Path
from collections import Counter


PROJECT_ROOT = Path(
    r"C:\Users\Hp\Desktop\NM\NIST_Smart_Manufacturing_Test_Bed"
)

RAW_DIR = PROJECT_ROOT / "raw" / "GFAgie01"


print("=" * 70)
print("NIST SMART MANUFACTURING TEST BED")
print("GFAgie01 SIGNAL PROFILE")
print("=" * 70)

counter = Counter()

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

            if len(parts) >= 2:

                signal = parts[1].strip()

                counter[signal] += 1


print("SIGNAL FREQUENCY")
print("-" * 70)

for signal, count in counter.most_common():

    print(
        f"{signal:<30} {count:>12,}"
    )

print()
print("=" * 70)
print("INSPECTION COMPLETE")
print("=" * 70)
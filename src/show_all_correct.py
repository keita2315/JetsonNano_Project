import os
import shutil
from pathlib import Path
import pandas as pd

PRED_CSV = "out/predictions.csv"
TEST_DIR = "data/test"
OUT_DIR = "out/all_correct_images"

def main():
    df = pd.read_csv(PRED_CSV)
    ok = df[df["all_correct"] == 1]
    print(f"[ALL CORRECT] {len(ok)}/{len(df)} images")
    if len(ok) == 0:
        return

    print(ok["filename"].to_string(index=False))

    Path(OUT_DIR).mkdir(parents=True, exist_ok=True)
    for fname in ok["filename"]:
        src = os.path.join(TEST_DIR, fname)
        dst = os.path.join(OUT_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    print(f"Copied to: {OUT_DIR}")

if __name__ == "__main__":
    main()
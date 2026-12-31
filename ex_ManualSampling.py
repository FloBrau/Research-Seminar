import pandas as pd
from pathlib import Path

# path for google collab change when not in drive
ROOT = Path("/content/drive/MyDrive/ai_project")

# switch depending on samples being ai = 1 or non ai = 0
aiv = 1
n_engi = 80
n_gen = 20
ys = range(2015, 2026)

def load_articles(folder):

    frames = []

    for y in ys:

        file_path = ROOT / folder / str(y) / "articles_hao.parquet"

        if not file_path.exists():
            print(f"Warning: Missing file: {file_path}")
            continue

        df = pd.read_parquet(file_path)
        df = df[df["ai_hao"] == aiv].copy()
        df["sample_source"] = folder
        frames.append(df)

    if not frames:
        raise ValueError(f"No data found in folder: {folder}") # check path if happens cause shouldnt

    return pd.concat(frames, ignore_index=True)

engineering = load_articles("data")
general = load_articles("data_general")

sample_engineering = engineering.sample(
    n=n_engi)

sample_general = general.sample(
    n=n_gen)

sample = pd.concat(
    [sample_engineering, sample_general], ignore_index=True)

sample = sample.sample(frac=1).reset_index(drop=True)

sample["manual_label"] = pd.NA

# for google collab in drive, just change to google sheets in file
output_file = ROOT / f"test.xlsx"

sample.to_excel(output_file, index=False, sheet_name="Test_Sample")
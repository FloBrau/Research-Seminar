import pandas as pd
from pathlib import Path

# change between 0 and 1 depending on non-AI or AI articles
aiv = 1
n_engi = 80
n_gen = 20
ys = range(2015, 2026)

def load_articles(folder):

    frames = []

    for y in ys:
        file_path = folder / str(y) / "articles_hao.parquet"
        df = pd.read_parquet(file_path)
        df = df[df["ai_hao"] == aiv].copy()
        df["sample_source"] = folder
        frames.append(df)

    return pd.concat(frames, ignore_index=True)

engineering = load_articles("03_DataEngineering")
general = load_articles("03_DataAll")

sample_engineering = engineering.sample(
    n=n_engi)

sample_general = general.sample(
    n=n_gen)

sample = pd.concat(
    [sample_engineering, sample_general], ignore_index=True)

sample = sample.sample(frac=1).reset_index(drop=True)

sample["manual_label"] = pd.NA

output_file = f"manual_tests/test.xlsx"

sample.to_excel(output_file, index=False, sheet_name="Test_Sample")
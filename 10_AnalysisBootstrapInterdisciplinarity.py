import pandas as pd
import numpy as np

data = pd.read_parquet("09_AnalysisEngineering.parquet",
                       columns = ["id", "year", "I", "ai_hao"])

N = {}
for year in range(2015, 2026):
    df = pd.read_csv(f"03_DataEngineering/{year}/count.csv", sep = ";")
    N[year] = df["N"].sum()

def estimate (df):

    deltas = []
    weights = []
    for year in range(2015, 2026):
        df_y = df[df["year"] == year]
        df_y_ai = df_y[df_y["ai_hao"] == 1]
        df_y_non_ai = df_y[df_y["ai_hao"] == 0] 
        n_y = len(df_y)
        n_ai = len(df_y_ai)
        I_ai = df_y_ai["I"].mean()
        I_non_ai = df_y_non_ai["I"].mean()
        deltas.append(I_ai - I_non_ai)
        weights.append(n_ai / n_y * N[year])

    pooled = np.average(deltas, weights = weights)
    return deltas + [pooled]

estimator = estimate(data)

B = 2000
boot = []
for bo in range(B):
    sample = data.groupby("year").sample(frac = 1, replace = True, random_state = 1 + bo)
    boot.append(estimate(sample))

boot = pd.DataFrame(boot, columns = list(range(2015, 2026)) + ["pooled"])
results = pd.DataFrame({"delta": estimator, "ci_lower": boot.quantile(0.025).values,
                        "ci_upper": boot.quantile(0.975).values}, 
                        index = list(range(2015, 2026)) + ["pooled"])
results.to_csv("10_ResultsInterdisciplinarity.csv", sep = ";")
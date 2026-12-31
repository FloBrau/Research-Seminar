import pandas as pd
import numpy as np
from math import comb

data = pd.read_parquet("09_AnalysisEngineering.parquet",
                       columns = ["id", "year", "referenced_works", "ai_hao"])

N = {}
for year in range(2015, 2026):
    df = pd.read_csv(f"03_DataEngineering/{year}/count.csv", sep = ";")
    N[year] = df["N"].sum()

def gamma(df):

    k = df["id"].value_counts()
    uniq = df.drop_duplicates("id")
    count_refs = {}
    C = 0
    pairs_within = 0
    pairs_work = 0
    pairs_self = 0

    for row in uniq.itertuples():
        ka = int(k[row.id])
        refs = row.referenced_works
        ra = len(refs)
        C += ka * ra
        pairs_within += comb(ka * ra, 2)
        pairs_self += ra * comb(ka, 2)

        for ref in refs:
            if ref in count_refs:
                count_refs[ref] += ka
            else:
                count_refs[ref] = ka

    for cw in count_refs.values():
        pairs_work += comb(cw, 2)

    return (pairs_work - pairs_self) / (comb(C, 2) - pairs_within)

def estimate (df):

    deltas = []
    weights = []
    for year in range(2015, 2026):
        df_y = df[df["year"] == year]
        df_y_ai = df_y[df_y["ai_hao"] == 1]
        df_y_non_ai = df_y[df_y["ai_hao"] == 0] 
        n_y = len(df_y)
        n_ai = len(df_y_ai)
        g_ai = gamma(df_y_ai)
        g_non_ai = gamma(df_y_non_ai)
        deltas.append(g_ai - g_non_ai)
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
results.to_csv("10_ResultsConcentration.csv", sep = ";")
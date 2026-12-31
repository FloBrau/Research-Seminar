import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

articles = pd.concat([pd.read_parquet(f"03_DataAll/{year}/articles.parquet")
                      for year in range(2015, 2026)])
ref_asjc = pd.read_parquet("05_CitationsASJCAll.parquet")

ref_to_codes = {}
for line in ref_asjc.itertuples():
    ref_id = line.ref_id
    if ref_id in ref_to_codes:
        ref_to_codes[ref_id].append(line.asjc_code)
    else:
        ref_to_codes[ref_id] = [line.asjc_code]

rows = []
for article in articles.itertuples():
    counts = {}
    for ref in article.referenced_works:
        if ref in ref_to_codes:
            for code in ref_to_codes[ref]:
                if code in counts:
                    counts[code] += 1
                else:
                    counts[code] = 1   

    for code, value in counts.items():    
        rows.append((article.id, code, value))

art_cat = pd.pivot_table(pd.DataFrame(rows, columns = ["article_id", "asjc_code", "n"]),
                         index = "asjc_code", columns = "article_id", values = "n",
                         fill_value = 0)
cos_sim = cosine_similarity(art_cat)   

cos_sim = pd.DataFrame(cos_sim, index = art_cat.index, columns = art_cat.index)
cos_sim.to_csv("07_SimilarityMatrix.csv", sep = ";")
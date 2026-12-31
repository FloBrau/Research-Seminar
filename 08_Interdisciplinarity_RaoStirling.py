import pandas as pd

articles = pd.concat([pd.read_parquet(f"03_DataEngineering/{year}/articles.parquet")
                      for year in range(2015, 2026)])
ref_asjc = pd.read_parquet("05_CitationsASJCEngineering.parquet")
similarity = pd.read_csv("07_SimilarityMatrix.csv", sep = ";", index_col = "asjc_code")
similarity.index = similarity.index.astype(str)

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
 
    if counts:
        n_all = sum(counts.values())
        p = {}
        for code, value in counts.items():  
            p[code] = value / n_all

        I_temp = 0
        for code_i, p_i in p.items():
            for code_j, p_j in p.items():    
                I_temp += p_i*p_j*similarity.at[code_i, code_j]

        rows.append((article.id, len(counts), 1 - I_temp))    

results = pd.DataFrame(rows, columns = ["id", "n_cat", "I"])          
results.to_parquet("08_InterdisciplinarityEngineering.parquet", index = False)
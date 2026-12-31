import requests
import pandas as pd
import math
import os

PATH = "02_MappingEngineering.csv"
KEY = "API_KEY_HERE"


SAMPLESIZE = 15000

#Function taken from Hao et al. (2026), with a small modification, MIT License, Copyright (c) 2025 FIB LAB, Tsinghua University
#(https://github.com/tsinghua-fib-lab/AI-Impacts-Science),code/ClassifyWork_Abstract_Raw.py (line 37-48)
def restore_abstract(indexed_abstract):
    total_length = max(max(indices) for indices in indexed_abstract.values()) + 1
    restored_abstract = [''] * total_length

    for word, positions in indexed_abstract.items():
        for position in positions:
            restored_abstract[position] = word

    return ' '.join(word for word in restored_abstract if word)      


map = pd.read_csv(PATH, sep = ";")
source_ids = sorted(map["openalex_id"].unique()) #duplicates

groups = [source_ids[window:window + 100] for window in range(0, len(source_ids), 100)]

for year in range(2015, 2026):
    os.makedirs(f"03_DataEngineering/{year}", exist_ok = True)
    count = []
    for group in groups:
        requ = requests.get("https://api.openalex.org/works", 
                            params = {"filter": "primary_location.source.id:" + "|".join(group) + 
                                      f",publication_year:{year},type:article,has_abstract:true,language:en,referenced_works_count:>0",
                                      "per_page": 1,
                                      "select": "id",
                                      "api_key": KEY},
                            timeout = 60)
        requ.raise_for_status() 
        count.append(requ.json()["meta"]["count"])

    alloc_df = pd.DataFrame({"N": count, "year": year}, index = range(len(groups)))
    alloc_df.index.name = "group"
    alloc_df["exact"] = SAMPLESIZE * alloc_df["N"] / alloc_df["N"].sum()
    alloc_df["k"] = alloc_df["exact"].astype(int)   #floored
    alloc_df["rest"] = alloc_df["exact"] - alloc_df["k"]
    missing = round(alloc_df["rest"].sum())
    alloc_df.loc[alloc_df["rest"].nlargest(missing).index, "k"] += 1

    alloc_df[["year", "N", "k"]].to_csv(f"03_DataEngineering/{year}/count.csv", sep = ";")

    works = []
    for num, group in enumerate(groups):
        k = int(alloc_df.loc[num, "k"])
        if k == 0:
            continue

        for page in range(1, math.ceil(k/200) + 1):
            requ = requests.get("https://api.openalex.org/works", 
                                params = {"filter": "primary_location.source.id:" + "|".join(group) + 
                                          f",publication_year:{year},type:article,has_abstract:true,language:en,referenced_works_count:>0",
                                          "per_page": 200,
                                          "select": "id,doi,publication_year,display_name,primary_location,"
                                                    "abstract_inverted_index,referenced_works,language,type",
                                          "api_key": KEY,
                                          "seed": 37,
                                          "sample": k,
                                          "page": page},
                                timeout = 60)
            requ.raise_for_status() 

            for art in requ.json()["results"]:
                art["group"] = num
                works.append(art)

    rows = []
    for article in works:
        source = article["primary_location"]["source"]
        refs = [ref.rsplit("/", 1)[-1] for ref in article["referenced_works"]]

        rows.append({"id": article["id"].rsplit("/", 1)[-1],
                     "doi": article.get("doi"),
                     "year": article["publication_year"],
                     "source_id": source["id"].rsplit("/", 1)[-1],
                     "journal": source.get("display_name"),
                     "group": article["group"],
                     "language": article.get("language"),
                     "type": article.get("type"),
                     "title": article.get("display_name"),
                     "abstract": restore_abstract(article["abstract_inverted_index"]),
                     "referenced_works": refs,
                     "n_refs": len(refs)})
        
    articles = pd.DataFrame(rows)
    articles.to_parquet(f"03_DataEngineering/{year}/articles.parquet", index = False)        
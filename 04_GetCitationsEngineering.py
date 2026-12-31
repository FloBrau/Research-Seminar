import requests
import time
import os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor


KEY = "API_KEY_HERE"
BATCHSIZE = 100

def fetching (num, batch):
    path = f"04_CitedRawEngineering/batch_{num:05d}.parquet"
    if os.path.exists(path):
        return

    ref_rows = []
    while True:
        requ = requests.get("https://api.openalex.org/works",
                            params = {"filter": "ids.openalex:" + "|".join(batch),
                                      "per_page": 200,
                                      "select": "id,primary_topic,primary_location",
                                      "api_key": KEY},
                            timeout = 60)       
        if requ.status_code == 429:
            time.sleep(int(requ.headers.get("Retry-After", 1)))
            continue
        break
    requ.raise_for_status()

    found_ids = set()
    for work in requ.json()["results"]:
        ref_id = work["id"].rsplit("/", 1)[-1]
        subfield = (work.get("primary_topic") or {}).get("subfield") or {}
        source = (work.get("primary_location") or {}).get("source") or {}
        ref_rows.append({"ref_id": ref_id,
                          "found": True,
                          "subfield_id": (subfield.get("id") or "").rsplit("/", 1)[-1],
                          "source_id": (source.get("id") or "").rsplit("/", 1)[-1]})
        found_ids.add(ref_id) 

    for ref_id in batch:  
        if ref_id not in found_ids:
            ref_rows.append({"ref_id": ref_id, "found": False, "subfield_id": "", "source_id": ""})     

    pd.DataFrame(ref_rows).to_parquet(path, index = False)


articles = pd.concat([pd.read_parquet(f"03_DataEngineering/{year}/articles.parquet") for year in range(2015, 2026)])
unique_refs = sorted({ref for refs in articles["referenced_works"] for ref in refs})
all_batches = [unique_refs[window:window + BATCHSIZE] for window in range(0, len(unique_refs), BATCHSIZE)]                

os.makedirs("04_CitedRawEngineering", exist_ok = True)
with ThreadPoolExecutor(max_workers = 8) as pool:
    for _ in pool.map(fetching, range(len(all_batches)), all_batches):
        pass

cited = pd.concat([pd.read_parquet(f"04_CitedRawEngineering/batch_{num:05d}.parquet") for num in range(len(all_batches))])
cited.to_parquet("04_CitedWorksEngineering.parquet", index = False)
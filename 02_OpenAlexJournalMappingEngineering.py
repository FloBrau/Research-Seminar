import requests
import pandas as pd

PATH = "01_ScopusJournalsEngineering.csv"
KEY = "API_KEY_HERE"

engineering_journals = pd.read_csv(PATH, sep = ";", dtype = {"issn": "str", "eissn": "str"})

rows = []
for row in engineering_journals.itertuples():
    if pd.notna(row.issn):
        issn = row.issn[:4] + "-" + row.issn[4:] 
        rows.append((row.sourcerecord_id, issn, "issn"))
    if pd.notna(row.eissn): 
        eissn = row.eissn[:4] + "-" + row.eissn[4:] 
        rows.append((row.sourcerecord_id, eissn, "eissn"))

e_issn_long = pd.DataFrame(rows, columns = ["sourcerecord_id", "nr", "type"])
numnr = e_issn_long["nr"] 

BATCHSIZE = 100

source_rows = []
for window in range(0, len(numnr), BATCHSIZE):
    batch = numnr[window:window + BATCHSIZE] 

    requ = requests.get("https://api.openalex.org/sources", 
                        params = {"filter": "issn:" + "|".join(batch),
                                  "per_page": 200,
                                  "select": "id,display_name,issn,type,works_count",
                                  "api_key": KEY,}, 
                        timeout = 60)
    requ.raise_for_status() 

    for source in requ.json()["results"]:
        source_id = source["id"].rsplit("/", 1)[-1]

        for nr in source["issn"]:
            if nr in set(batch):
                source_rows.append((nr, source_id, source["display_name"],
                                    source["type"], source["works_count"]))

sources_found = pd.DataFrame(source_rows, columns = ["nr", "openalex_id", "openalex_titel",
                                                     "openalex_typ", "openalex_works"])

map = e_issn_long.merge(sources_found[["nr", "openalex_id"]], on = "nr")
map = map[["sourcerecord_id", "openalex_id"]].drop_duplicates() 

map.to_csv("02_MappingEngineering.csv", sep = ";", index = False)
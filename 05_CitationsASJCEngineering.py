import pandas as pd

cited = pd.read_parquet("04_CitedWorksEngineering.parquet")
mapping = pd.read_csv("02_MappingAll.csv", sep = ";")
journals = pd.read_csv("01_ScopusJournalsAll.csv", sep = ";", dtype = {"issn": str, "eissn": str})

oa_asjc = mapping.merge(journals[["sourcerecord_id", "asjc"]], on = "sourcerecord_id")
oa_asjc = oa_asjc[["openalex_id", "asjc"]]

ref_asjc = cited[["ref_id", "source_id"]].merge(oa_asjc, left_on = "source_id", right_on = "openalex_id")

rows = []
for row in ref_asjc.itertuples():
    if pd.isna(row.asjc):
        continue
    for code in row.asjc.split(";"):
        rows.append((row.ref_id, code.strip()))
ref_asjc = pd.DataFrame(rows, columns = ["ref_id", "asjc_code"]).drop_duplicates()

ref_asjc.to_parquet("05_CitationsASJCEngineering.parquet", index = False)
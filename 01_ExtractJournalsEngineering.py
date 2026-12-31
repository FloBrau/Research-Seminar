import pandas as pd 

PATH = "ext_list_Sep_2026.xlsx"

scopus_df_raw = pd.read_excel(PATH, sheet_name = "Scopus Sources Sep. 2026")

asjc_categories = scopus_df_raw["All Science Journal Classification Codes (ASJC)"]
codes = asjc_categories.fillna("").str.split(";")

mask_boolean = pd.Series(False, index = codes.index) 

for num, entry in codes.items():
    for item in entry:
        if item.strip().startswith("22"):       #22 is engineering
            mask_boolean[num] = True
            break

engineering_raw = scopus_df_raw[mask_boolean]
engineering = engineering_raw[(engineering_raw["Source Type"] == "Journal") & 
                              (engineering_raw["ISSN"].notna() | 
                               engineering_raw ["EISSN"].notna())] 

cols = {"Sourcerecord ID": "sourcerecord_id",
        "Source Title": "titel",
        "ISSN": "issn",
        "EISSN": "eissn",
        "Coverage": "coverage",
        "All Science Journal Classification Codes (ASJC)": "asjc",}

engineering_journals = engineering[list(cols)].rename(columns = cols)
engineering_journals.to_csv("01_ScopusJournalsEngineering.csv", sep = ";", index = False,
                             encoding = "utf-8-sig")
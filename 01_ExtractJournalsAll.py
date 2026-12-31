import pandas as pd

PATH = "ext_list_Sep_2026.xlsx"

scopus_df_raw = pd.read_excel(PATH, sheet_name = "Scopus Sources Sep. 2026")

journals = scopus_df_raw[(scopus_df_raw["Source Type"] == "Journal") &
                         (scopus_df_raw["ISSN"].notna() |
                          scopus_df_raw["EISSN"].notna())]

cols = {"Sourcerecord ID": "sourcerecord_id",
        "Source Title": "titel",
        "ISSN": "issn",
        "EISSN": "eissn",
        "Coverage": "coverage",
        "All Science Journal Classification Codes (ASJC)": "asjc",}

scopus_journals = journals[list(cols)].rename(columns = cols)
scopus_journals.to_csv("01_ScopusJournalsAll.csv", sep = ";", index = False, encoding = "utf-8-sig")
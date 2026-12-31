import pandas as pd

articles = pd.concat([pd.read_parquet(f"03_DataEngineering/{year}/articles_hao.parquet")
                      for year in range(2015, 2026)])
engineering_I = pd.read_parquet("08_InterdisciplinarityEngineering.parquet")

articles = articles[articles["id"].isin(engineering_I["id"])] #drop without references
articles = articles.dropna(subset = ["ai_hao"]) #3 articles that could not be classified

data = articles.merge(engineering_I[["id", "n_cat", "I"]], on = "id")
data.to_parquet("09_AnalysisEngineering.parquet", index = False)
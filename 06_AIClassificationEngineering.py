import os
import re

import numpy as np
import pandas as pd
import torch
from tqdm import tqdm
from transformers import BertForSequenceClassification, BertTokenizer

import warnings
warnings.filterwarnings('ignore')

INPUT = [f"03_DataEngineering/{year}/articles.parquet" for year in range(2015, 2026)]
# model path is suggested, please view the original source https://github.com/tsinghua-fib-lab/AI-Impacts-Science for it
# models necessary from hao (huggingface.co/haohao11/AI4Sci_Classifier) need to be in MODEL_PATH
# under folders finetune_title, finetune_abstract, finetune_title_extend1, finetune_abstract_extend1
MODEL_PATH = "/content/model_hao"
BATCH_TITLE = 512
BATCH_ABSTRACT = 64

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def find_model_root(base):
    for root, dirs, _ in os.walk(base):
        if 'finetune_title' in dirs:
            return root
    raise SystemExit(f"directory finetune_title in {base} not found")


model_path = find_model_root(MODEL_PATH)


def find_epoch_dir(model_folder, model_index):
    base = os.path.join(model_path, model_folder)
    cands = sorted(r for r, _, files in os.walk(base) if 'config.json' in files)
    exact = [r for r in cands if re.search(rf'(?<!\d){model_index}(?!\d)', os.path.relpath(r, base))]
    if len(exact) == 1:
        return exact[0]
    if len(cands) == 1:
        return cands[0]

def classify(model_folder, model_index, ids, texts, max_length, batch_size):
    path = find_epoch_dir(model_folder, model_index)
    print(f"Model {model_folder}/epoch{model_index} <- {path}")
    model = BertForSequenceClassification.from_pretrained(path)
    tokenizer = BertTokenizer.from_pretrained(path)
    model.to(device)
    model.eval()

    ClassifyWork = dict()
    text_batch = list()
    id_batch = list()

    for id, text in tqdm(zip(ids, texts), total=len(ids), desc=f"{model_folder}/epoch{model_index}"):
        text_batch.append(text.lower())
        id_batch.append(id)

        if len(text_batch) == batch_size:
            with torch.no_grad():
                tokenized = tokenizer(text_batch, max_length=max_length, truncation=True, padding=True, return_tensors="pt")
                tokenized = tokenized.to(device)
                output = model(**tokenized)[0].cpu().tolist()

            for j in range(batch_size):
                ClassifyWork[id_batch[j]] = output[j]

            text_batch = list()
            id_batch = list()

    if text_batch:
        with torch.no_grad():
            tokenized = tokenizer(text_batch, max_length=max_length, truncation=True, padding=True, return_tensors="pt")
            tokenized = tokenized.to(device)
            output = model(**tokenized)[0].cpu().tolist()

        for j in range(len(output)):
            ClassifyWork[id_batch[j]] = output[j]

    return ClassifyWork

def union(ClassifyWork_Title_Raw, ClassifyWork_Abstract_Raw, ClassifyWork_Title_Extend1, ClassifyWork_Abstract_Extend1):
    ClassifyWork_Raw = dict()
    for paper_id, title_value in ClassifyWork_Title_Raw.items():
        title_value_exp = np.exp(title_value)

        abstract_value = np.array(ClassifyWork_Abstract_Raw[paper_id])
        abstract_value_exp = np.exp(abstract_value)

        judge_value = 0.5 * (title_value_exp / np.sum(title_value_exp) + abstract_value_exp / np.sum(abstract_value_exp))
        ClassifyWork_Raw[paper_id] = judge_value[1]

    ClassifyWork_Extend1 = dict()
    for paper_id, title_value in ClassifyWork_Title_Extend1.items():
        title_value_exp = np.exp(title_value)

        abstract_value = np.array(ClassifyWork_Abstract_Extend1[paper_id])
        abstract_value_exp = np.exp(abstract_value)

        judge_value = 0.5 * (title_value_exp / np.sum(title_value_exp) + abstract_value_exp / np.sum(abstract_value_exp))
        ClassifyWork_Extend1[paper_id] = judge_value[1]

    ClassifyWork_UnionValue = dict()
    ClassifyWork_Union = dict()
    for paper_id, value in ClassifyWork_Raw.items():
        value_extend1 = ClassifyWork_Extend1[paper_id]

        judge_value = 0.5 * (value + value_extend1)
        ClassifyWork_UnionValue[paper_id] = judge_value
        ClassifyWork_Union[paper_id] = int(judge_value > 0.5)

    return ClassifyWork_UnionValue, ClassifyWork_Union

for path in INPUT:
    out = path.replace(".parquet", "_hao.parquet")
    if os.path.exists(out):
        print(f"{out} already existing")
        continue

    articles = pd.read_parquet(path)
    missing = (articles["title"].fillna("").str.strip() == "") | (articles["abstract"].fillna("").str.strip() == "")
    ids = articles["id"].tolist()
    titles = articles["title"].fillna("").tolist()
    abstracts = articles["abstract"].fillna("").tolist()
    print(f"\n{path}: {len(ids)} articles, computing on {device}")
    print(f"  no titel or abstract: {int(missing.sum())} (missing title: "
          f"{int((articles['title'].fillna('').str.strip() == '').sum())}, missing abstract: "
          f"{int((articles['abstract'].fillna('').str.strip() == '').sum())})")

    ClassifyWork_Title_Raw = classify('finetune_title', 20, ids, titles, 32, BATCH_TITLE)
    ClassifyWork_Abstract_Raw = classify('finetune_abstract', 20, ids, abstracts, 256, BATCH_ABSTRACT)
    ClassifyWork_Title_Extend1 = classify('finetune_title_extend1', 13, ids, titles, 32, BATCH_TITLE)
    ClassifyWork_Abstract_Extend1 = classify('finetune_abstract_extend1', 13, ids, abstracts, 256, BATCH_ABSTRACT)

    ClassifyWork_UnionValue, ClassifyWork_Union = union(ClassifyWork_Title_Raw, ClassifyWork_Abstract_Raw,
                                                        ClassifyWork_Title_Extend1, ClassifyWork_Abstract_Extend1)

    articles["p_ai"] = articles["id"].map(ClassifyWork_UnionValue)
    articles["ai_hao"] = articles["id"].map(ClassifyWork_Union)
    articles.loc[missing, ["p_ai", "ai_hao"]] = np.nan
    articles.to_parquet(out, index=False)

    n_valid = int(articles["ai_hao"].notna().sum())
    print(f"saved: {out} | AI classified according to Hao: {int(articles['ai_hao'].sum())} of {n_valid} classified "
          f"({articles['ai_hao'].mean():.1%}), {int(missing.sum())} non classified (Titel/Abstract missing)")

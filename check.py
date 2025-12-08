# semantic version
import pandas as pd
import re
from sentence_transformers import SentenceTransformer, util

INPUT = 'raport_calitate_etichete.csv'
OUTPUT = 'raport_calitate_etichete.csv'

STOP_WORDS = {'inc', 'ltd', 'company', 'corporation', 'limited', 'the', 'and', 'of', 'for'}

def curata_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return " ".join([w for w in text.split() if w not in STOP_WORDS])

if __name__ == "__main__":
    df = pd.read_csv(INPUT)

    # Umplem golurile
    cols = ['description', 'business_tags', 'niche', 'category']
    for col in cols:
        if col not in df.columns: df[col] = ""
        df[col] = df[col].fillna("")

    model = SentenceTransformer('all-MiniLM-L6-v2')

    match_scores = []
    verdicts = []
    explanations = []
    for index, row in df.iterrows():
        label = str(row['insurance_label'])
        text_companie = f"{row['niche']} {row['category']} {row['business_tags']} {row['description']}"

        clean_label = curata_text(label)
        clean_comp = curata_text(text_companie)

        emb_label = model.encode(clean_label, convert_to_tensor=True)
        emb_comp = model.encode(clean_comp, convert_to_tensor=True)

        sim_score = util.cos_sim(emb_label, emb_comp).item()

        # check if the keywords appear in the niche or category
        label_words = set(clean_label.split())

        niche_cat_text = curata_text(f"{row['niche']} {row['category']}")
        niche_cat_words = set(niche_cat_text.split())

        intersectie = label_words.intersection(niche_cat_words)
        has_strong_match = len(intersectie) > 0

        # compute the score (a 70% score is a perfect fit in the cosine similarity)
        base_percent = max(0, min((sim_score - 0.1) / 0.6, 1)) * 100

        # bonus if the word exactly appears in the company
        if has_strong_match:
            final_percent = min(base_percent + 20, 99)
        else:
            final_percent = base_percent

        # Verdict
        if final_percent > 85: verdict = "EXCELENT FIT"
        elif final_percent > 60: verdict = "ACCEPTABLE FIT"
        else: verdict = "BAD FIT"

        match_scores.append(int(final_percent))
        verdicts.append(verdict)

    df['Validation_Score'] = match_scores
    df['Validation_Verdict'] = verdicts

    df.sort_values(by='Validation_Score', ascending=True, inplace=True)

    df.to_csv(OUTPUT, index=False)
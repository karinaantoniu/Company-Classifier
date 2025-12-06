# semantic version
import pandas as pd
import re
from sentence_transformers import SentenceTransformer, util


FISIER_INPUT = 'similar.csv'
FISIER_OUTPUT = 'verifica_similar.csv'
COLOANA_ETICHETA = 'Predicted_Label'

STOP_WORDS = {'inc', 'ltd', 'company', 'corporation', 'limited', 'the', 'and', 'of', 'for'}

def curata_text(text):
    if not isinstance(text, str): return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return " ".join([w for w in text.split() if w not in STOP_WORDS])

def main():
    df = pd.read_csv(FISIER_INPUT)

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
        label = str(row[COLOANA_ETICHETA])
        text_companie = f"{row['niche']} {row['category']} {row['business_tags']} {row['description']}"

        clean_label = curata_text(label)
        clean_comp = curata_text(text_companie)

        emb_label = model.encode(clean_label, convert_to_tensor=True)
        emb_comp = model.encode(clean_comp, convert_to_tensor=True)

        sim_score = util.cos_sim(emb_label, emb_comp).item()

        # --- B. SCOR LEXICAL (Precizie) ---
        # Verificăm dacă cuvintele cheie din etichetă apar în Nișa/Categoria companiei
        # Asta confirmă că nu e o halucinație
        label_words = set(clean_label.split())

        # Verificăm prezența în Nișă/Categorie (Zone de încredere maximă)
        niche_cat_text = curata_text(f"{row['niche']} {row['category']}")
        niche_cat_words = set(niche_cat_text.split())

        intersectie = label_words.intersection(niche_cat_words)
        has_strong_match = len(intersectie) > 0

        # --- C. CALCUL PROCENTAJ FINAL ---
        # Baza este scorul semantic (ex: 0.6 -> 60%)
        # Normalizăm: un scor de 0.6 e de obicei "foarte bun", deci îl scalăm
        # Formula: (Score - 0.1) / 0.6 -> Astfel 0.7 devine 100%
        base_percent = max(0, min((sim_score - 0.1) / 0.6, 1)) * 100

        # Aplicăm BONUS dacă avem confirmare lexicală
        if has_strong_match:
            final_percent = min(base_percent + 20, 99) # Bonus 20%
            motiv = f"Cuvinte comune găsite: {list(intersectie)}"
        else:
            final_percent = base_percent
            motiv = "Doar similaritate semantică (fără cuvinte comune în Nișă)"

        # Verdict
        if final_percent > 85: verdict = "EXCELENT"
        elif final_percent > 60: verdict = "ACCEPTABIL"
        else: verdict = "SUSPECT"

        match_scores.append(int(final_percent))
        verdicts.append(verdict)
        explanations.append(motiv)

    # Salvăm rezultatele
    df['Validation_Score'] = match_scores
    df['Validation_Verdict'] = verdicts
    df['Validation_Reason'] = explanations

    # Sortăm ca să vezi problemele primele (cele cu scor mic)
    df.sort_values(by='Validation_Score', ascending=True, inplace=True)

    df.to_csv(FISIER_OUTPUT, index=False)

if __name__ == "__main__":
    main()


# Ce face codul, pe scurt?
# Codul este un verificator de calitate pentru etichete (labels).
# El ia companiile tale + etichetele asignate și verifică dacă eticheta chiar se potrivește cu descrierea companiei, folosind:
# Similaritate semantică (AI embeddings) – cât de mult înseamnă eticheta același lucru ca și descrierea firmei.
# Verificare lexicală (cu text curățat) – dacă sunt cuvinte comune din etichetă și din categoria/nișa firmei.
# Scor final combinat + verdict – EXCELENT / ACCEPTABIL / SUSPECT.
# La final, îți generează un CSV cu scoruri și verdict pentru fiecare rând.
# 🧩 Explicarea logicii, ca un întreg
# Codul poate fi înțeles ca un pipeline în 4 etape:
# 1. Pregătirea datelor
# Încarcă CSV-ul cu companii și etichete.
# Verifică dacă există coloana cu eticheta.
# Umple câmpurile goale ca să nu apară erori.
# Normalizează textul (lowercase, fără simboluri, fără cuvinte inutile).
# ➡️ Scop: să creeze un „teren curat” pentru comparare.
# 2. Construirea celor două bucăți logice ce urmează să fie comparate
# Pentru fiecare companie, codul creează două texte:
# (A) Textul etichetei
# Ex: „Digital Marketing Services”.
# (B) Profilul semantic al companiei
# Combină:
# niche
# category
# business_tags
# description
# ➡️ Scop: să aibă două „fraze reprezentative” pe care le va compara AI-ul.
# 3. Calculul scorurilor
# Acesta e nucleul algoritmului. Folosește 2 metode:
# (1) Similaritate semantică cu SentenceTransformer
# AI convertește textele în vectori (embeddings).
# Apoi măsoară cât de apropiate sunt ca sens (cosine similarity).
# ➡️ Dă un scor brut între 0 și 1.
# (2) Verificare lexicală (match direct)
# Verifică dacă cuvintele din etichetă apar în:
# niche
# category
# Exemplu:
# Label: “Construction Services”
# Category: “Construction Engineering”
# ➡️ Are match → bonus
# Scopul: să evite halucinații semantice (unde AI ar zice vag că sunt similare, dar textul real nu se potrivește).
# 4. Formula finală + verdict
# Codul transformă scorul semantic într-un procent:
# Normalizează scorul: (sim - 0.1) / 0.6
# Adaugă bonus dacă există match lexical (20%)
# Limitează la 99%
# După care dă un verdict:
# >85% → EXCELENT
# >60% → ACCEPTABIL
# altfel → SUSPECT
# ➡️ Asta îți spune automat când o etichetă e greșită sau dubioasă.
# 5. Exportul unui raport
# Creează un CSV cu:
# scorul final
# verdict
# motiv (explicația)
# Și îl sortează ca să vezi primele rândurile problematice.
# 🧠 Concluzie generală
# Codul este un validator semi-automat de etichete, o combinație de:
# AI semantic → înțelege sensul etichetei
# Verificare lexicală → confirmă exactitatea
# Reguli empirice → produce un scor final
# Raport generat automat → descoperi rapid erorile
# Este o soluție elegantă pentru a curăța și verifica etichetele generate automat.
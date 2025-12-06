import pandas as pd
import re
import torch
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

#inputFile = 'ml_insurance_challenge.csv'
inputFile = 'testing.csv'
labelsFile = 'insurance_taxonomy.csv'
outputFile = 'similar.csv'


STOP_WORDS = {
	'limited', 'inc', 'corporation', 'ltd', 'group', 'company', 'firm',
	'headquartered', 'based', 'located', 'founded', 'the', 'and', 'of'
}

def clean(text):

	if not isinstance(text, str):
		return ""

	text = text.lower()
	text = re.sub(r'[^\w\s]', ' ', text) # remove punctuation

	# Remove stop words
	words = []
	for w in text.split():
		if w not in STOP_WORDS:
			words.append(w)

	return " ".join(words)


def get_label_embeddings(model, labels):
	listOfLabels = labels['label'].dropna().unique().tolist()
	labelsEmbeddings = model.encode(listOfLabels, convert_to_tensor=True)
	return listOfLabels, labelsEmbeddings


def proccessRow(row, model, listOfLabels, labelsEmbeddings):
	description = clean(row['description'])


	metadata = str(row['category']) + " " + str(row['sector']) + " " + str(row['niche']) + " " + str(row['business_tags'])
	metadata = clean(metadata)

	# if description is missing, use metadata instead
	if description == "":
		emb_search = model.encode(metadata, convert_to_tensor=True)
	else:
		emb_search = model.encode(description, convert_to_tensor=True)

	emb_search_np = emb_search.cpu().numpy()
	labelsEmbeddings_np = labelsEmbeddings.cpu().numpy()

	descriptionScores = cosine_similarity(emb_search_np.reshape(1, -1), labelsEmbeddings_np)[0]

	# top 10 matches
	top10Description = torch.topk(torch.tensor(descriptionScores), k=10)
	idxbest10 = top10Description.indices
	valbest10 = top10Description.values

	embeddings10 = labelsEmbeddings[idxbest10]

	metaEmbeds = model.encode(metadata, convert_to_tensor=True)
	metaEmbeds_np = metaEmbeds.cpu().numpy()
	embeddings10_np = embeddings10.cpu().numpy()
	metaScores = cosine_similarity(metaEmbeds_np.reshape(1, -1), embeddings10_np)[0]


	finalists = []
	for i in range(len(idxbest10)):
		idx_real = idxbest10[i].item()
		label_text = listOfLabels[idx_real]

		descriptionItem = valbest10[i].item()  # How well it matches description
		metaItem = metaScores[i].item()       # How well it matches metadata

		# Compute a final score giving more weight to metadata
		scor_final = (descriptionItem * 0.3) + (metaItem * 0.7)
		confidence = int(scor_final * 100)

		finalists.append({'label': label_text, 'confidence': confidence})

	for i in range(len(finalists)):
		max_idx = i
		for j in range(i + 1, len(finalists)):
			if finalists[j]['confidence'] > finalists[max_idx]['confidence']:
				max_idx = j
		finalists[i], finalists[max_idx] = finalists[max_idx], finalists[i]

	best = finalists[0]

	return pd.Series([best['label']])


if __name__ == "__main__":

	comps = pd.read_csv(inputFile)
	labels = pd.read_csv(labelsFile)

	# Load the model
	model = SentenceTransformer('all-MiniLM-L6-v2')
	comps = comps.fillna("")

	listOfLabels, labelsEmbeddings = get_label_embeddings(model, labels)

	cols = ['Predicted_Label']
	for index, row in comps.iterrows():
		result = proccessRow(row, model, listOfLabels, labelsEmbeddings)
		comps.at[index, cols[0]] = result[0]

	comps.to_csv(outputFile, index=False)

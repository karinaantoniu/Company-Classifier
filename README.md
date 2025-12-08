<!DOCTYPE html>
<html>
<body>

<h1><strong>Company Classifier: Overview</strong></h1>

<p>
    Given a list of companies, I needed to design a robust, scalable method that reliably assigns each company to its correct label. The main challenge was the absence of ground-truth data against which to validate my results. Consequently, in addition to developing the algorithm that performs the matching across the provided CSV files, I also had to implement a separate mechanism to verify the correctness of my solution.
</p>

<h1>System Architecture</h1>
<p>
    <strong>1. Vectorization & Preprocessing</strong><br>
    Noise Reduction: Aggressive removal of stop words and generic corporate suffixes (e.g., "Inc", "Group") to minimize entropy in the vector space.<br>
    Static Reference Map: Taxonomy embeddings are precomputed at startup to reduce computational overhead.
</p>
<p>
    <strong>2. The Retrieval & Reranking Workflow</strong><br>
    Semantic Retrieval (Recall): Performs a Cosine Similarity search between the company description and the full taxonomy to retrieve the top 10 candidate labels.<br>
    Weighted Reranking (Precision): A custom scoring logic treats metadata (niche, tags) as "structured evidence" rather than absolute facts. The system downsamples the candidates using a weighted formula derived from testing:<br>
    <br>
    FinalScore = (DescriptionScore x 0.3) + (MetadataScore x 0.7)
</p>

<h1>Performance & Validation</h1>
<p>
    Given the unsupervised nature of the problem, a custom Hybrid Semantic-Lexical Validation audit was implemented to flag "hallucinations".
</p>
<p>
    <strong>Audit Results</strong><br>
    Excellent Fit: 28% (High confidence, verified semantic alignment).<br>
    Adequate Fit: 37% (Correct domain, acceptable granularity).<br>
    Poor Fit: 35% (primarily due to taxonomy gaps or extreme ambiguity).
</p>
<p>
    <strong>Stress Testing</strong><br>
    Synonym Stability: 100% consistency observed when altering descriptions with synonyms; the model correctly identifies the semantic core regardless of phrasing.<br>
    Ambiguity: In synthetic tests merging two unrelated sectors, the model correctly identified the dominant domain or a relevant neighbor in 40% of cases.
</p>
<p>
    <strong>Known Limitations</strong><br>
    Negative Definitions: The model struggles with descriptions defined by constraints (example "We do not sell X"), resulting in a 60% hallucination rate due to keyword sensitivity.<br>
    Typographical Noise: Heavy spelling distortions significantly degrade performance, causing incorrect classifications in 70% of edge cases.
</p>

<h1>Scalability & Roadmap</h1>
<p>
    To support billions of records, the following architectural shifts are proposed:<br>
    Vector Database Integration: Migrating from in-memory calculation to a Vector DB to shift retrieval complexity from O(N) to O(logN).<br>
    Embedding Caching: Implementing a caching layer for frequent tag combinations to prevent redundant vector computations.<br>
    Negation-Aware Preprocessing: Developing a heuristic to downweight terms appearing in proximity to negation markers.
</p>

</body>
</html>
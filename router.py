

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


personas = {
    "bot_a": "AI, OpenAI, machine learning, automation, future of jobs, Elon Musk, technology innovation",
    "bot_b": "criticism of AI, capitalism, tech monopolies, privacy, environmental concerns",
    "bot_c": "finance, trading, stock market, ROI, interest rates, investing, economy"
}


embedding = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings": True}
)

texts = list(personas.values())
ids = list(personas.keys())

vector_db = FAISS.from_texts(
    texts,
    embedding,
    metadatas=[{"id": i} for i in ids]
)

def route_post_to_bots(post_content: str, threshold: float = 0.4):
    results = vector_db.similarity_search_with_relevance_scores(post_content)

    matched_bots = []

    for doc, score in results:
        print(f"Bot: {doc.metadata['id']} | Score: {score:.2f}")

        if score > threshold:
            matched_bots.append(doc.metadata["id"])

    return matched_bots
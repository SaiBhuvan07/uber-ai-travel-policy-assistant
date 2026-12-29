
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CHUNKS_FILE = BASE_DIR / "data" / "processed" / "policy_chunks.json"
VECTOR_DIR = BASE_DIR / "data" / "vector_store"

INDEX_FILE = VECTOR_DIR / "policy.index"
METADATA_FILE = VECTOR_DIR / "metadata.json"

# Embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class PolicyVectorStore:

    def __init__(self):
        print("Loading embedding model...")

        self.model = SentenceTransformer(MODEL_NAME)
        self.index = None
        self.metadata = []

    def load_chunks(self):
        """Load processed policy chunks."""

        if not CHUNKS_FILE.exists():
            raise FileNotFoundError(
                "Policy chunks not found. Run ingestion.py first."
            )

        with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
            chunks = json.load(file)

        if not chunks:
            raise ValueError("No policy chunks available.")

        return chunks

    def build_vector_store(self):
        """Generate embeddings and build FAISS index."""

        chunks = self.load_chunks()

        texts = [chunk["content"] for chunk in chunks]

        print(f"\nGenerating embeddings for {len(texts)} chunks...")

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        dimension = embeddings.shape[1]

        # Inner product on normalized vectors = cosine similarity
        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        self.metadata = chunks

        VECTOR_DIR.mkdir(parents=True, exist_ok=True)

        # Save FAISS index
        faiss.write_index(self.index, str(INDEX_FILE))

        # Save corresponding chunks and metadata
        with open(METADATA_FILE, "w", encoding="utf-8") as file:
            json.dump(
                self.metadata,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nVECTOR STORE CREATED")
        print("-" * 45)
        print(f"Total vectors: {self.index.ntotal}")
        print(f"Vector dimensions: {dimension}")
        print(f"Index saved: {INDEX_FILE}")
        print(f"Metadata saved: {METADATA_FILE}")

    def load_vector_store(self):
        """Load an existing FAISS index and metadata."""

        if not INDEX_FILE.exists() or not METADATA_FILE.exists():
            raise FileNotFoundError(
                "Vector store not found. Build it first."
            )

        self.index = faiss.read_index(str(INDEX_FILE))

        with open(METADATA_FILE, "r", encoding="utf-8") as file:
            self.metadata = json.load(file)

        if self.index.ntotal != len(self.metadata):
            raise ValueError("Vector index and metadata are inconsistent.")

        print("Vector store loaded successfully.")

    def search_policy(self, query, top_k=3):
        """Retrieve the most relevant policy chunks."""

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if self.index is None:
            raise ValueError("Load or build the vector store first.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(query_embedding, k)

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            result = self.metadata[index].copy()

            result["similarity_score"] = float(score)

            results.append(result)

        return results


def main():

    vector_store = PolicyVectorStore()

    # Build vector database
    vector_store.build_vector_store()

    # Test semantic search
    print("\nSEMANTIC SEARCH TEST")
    print("=" * 55)

    query = "Can I use a cab for an airport trip late at night?"

    results = vector_store.search_policy(
        query=query,
        top_k=3
    )

    print(f"\nQuery: {query}\n")

    for rank, result in enumerate(results, start=1):

        print(f"Rank: {rank}")
        print(f"Source: {result['metadata']['source']}")
        print(f"Score: {result['similarity_score']:.4f}")
        print(f"Content: {result['content']}")
        print("-" * 55)


if __name__ == "__main__":
    main()

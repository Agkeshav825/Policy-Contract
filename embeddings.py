from functools import lru_cache
from sentence_transformers import SentenceTransformer
@lru_cache(maxsize=1)
def model():
    return SentenceTransformer("BAAI/bge-small-en-v1.5")  # local, reads 512 tokens
def embed(texts):
    return model().encode(texts,normalize_embeddings=True).astype("float32")

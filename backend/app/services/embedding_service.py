"""Embedding service for vector representations of text."""

from sentence_transformers import SentenceTransformer
from typing import List, Optional
import numpy as np
from functools import lru_cache

from app.core.config import settings


class EmbeddingService:
    """Service for generating text embeddings."""

    _instance: Optional["EmbeddingService"] = None
    _model: Optional[SentenceTransformer] = None

    def __new__(cls) -> "EmbeddingService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._model is None:
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        if not text or not text.strip():
            return [0.0] * settings.VECTOR_DIMENSION
        embedding = self._model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []
        # Filter empty texts and track indices
        valid_texts = []
        indices = []
        for i, text in enumerate(texts):
            if text and text.strip():
                valid_texts.append(text)
                indices.append(i)

        if not valid_texts:
            return [[0.0] * settings.VECTOR_DIMENSION] * len(texts)

        embeddings = self._model.encode(valid_texts, normalize_embeddings=True)

        # Map back to original indices
        result = [[0.0] * settings.VECTOR_DIMENSION] * len(texts)
        for idx, emb in zip(indices, embeddings):
            result[idx] = emb.tolist()

        return result

    def compute_similarity(
        self, embedding1: List[float], embedding2: List[float]
    ) -> float:
        """Compute cosine similarity between two embeddings."""
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        if np.linalg.norm(vec1) == 0 or np.linalg.norm(vec2) == 0:
            return 0.0
        return float(np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))

    def create_business_profile_text(
        self,
        company_name: str,
        description: Optional[str],
        capabilities: Optional[str],
        nic_description: Optional[str],
        certifications: Optional[List[str]],
    ) -> str:
        """Create searchable text from business profile for embedding."""
        parts = [f"Company: {company_name}"]
        if description:
            parts.append(f"Description: {description}")
        if capabilities:
            parts.append(f"Capabilities: {capabilities}")
        if nic_description:
            parts.append(f"Industry: {nic_description}")
        if certifications:
            parts.append(f"Certifications: {', '.join(certifications)}")
        return " | ".join(parts)

    def create_tender_text(
        self,
        title: str,
        description: Optional[str],
        organization: Optional[str],
        category: Optional[str],
        eligibility: Optional[str],
    ) -> str:
        """Create searchable text from tender for embedding."""
        parts = [f"Title: {title}"]
        if organization:
            parts.append(f"Organization: {organization}")
        if description:
            parts.append(f"Description: {description}")
        if category:
            parts.append(f"Category: {category}")
        if eligibility:
            parts.append(f"Eligibility: {eligibility}")
        return " | ".join(parts)


@lru_cache()
def get_embedding_service() -> EmbeddingService:
    """Get singleton instance of embedding service."""
    return EmbeddingService()

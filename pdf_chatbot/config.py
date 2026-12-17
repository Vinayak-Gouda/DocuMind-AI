import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    ollama_host: str
    embedding_model: str
    generation_model: str
    ollama_num_gpu: int | None
    chroma_path: Path
    upload_path: Path
    collection_name: str
    chunk_size: int
    chunk_overlap: int
    retrieval_top_k: int
    max_cosine_distance: float

    @classmethod
    def from_env(cls) -> "Settings":
        settings = cls(
            ollama_host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            embedding_model=os.getenv(
                "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"
            ),
            generation_model=os.getenv(
                "OLLAMA_GENERATION_MODEL", "llama3.2:3b"
            ),
            ollama_num_gpu=(
                int(os.environ["OLLAMA_NUM_GPU"])
                if "OLLAMA_NUM_GPU" in os.environ
                else None
            ),
            chroma_path=Path(os.getenv("CHROMA_PATH", "data/chroma")),
            upload_path=Path(os.getenv("UPLOAD_PATH", "data/uploads")),
            collection_name=os.getenv("CHROMA_COLLECTION", "pdf_documents"),
            chunk_size=int(os.getenv("CHUNK_SIZE", "1000")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
            retrieval_top_k=int(os.getenv("RETRIEVAL_TOP_K", "5")),
            max_cosine_distance=float(
                os.getenv("MAX_COSINE_DISTANCE", "0.57")
            ),
        )
        settings.validate()
        return settings

    def validate(self) -> None:
        if self.chunk_size <= 0:
            raise ValueError("CHUNK_SIZE must be greater than zero.")
        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError(
                "CHUNK_OVERLAP must be zero or greater and smaller than CHUNK_SIZE."
            )
        if self.retrieval_top_k <= 0:
            raise ValueError("RETRIEVAL_TOP_K must be greater than zero.")
        if self.ollama_num_gpu is not None and self.ollama_num_gpu < 0:
            raise ValueError("OLLAMA_NUM_GPU must be zero or greater.")
        if not 0 <= self.max_cosine_distance <= 2:
            raise ValueError("MAX_COSINE_DISTANCE must be between 0 and 2.")

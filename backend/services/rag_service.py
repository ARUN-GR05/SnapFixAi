from functools import lru_cache
import io
import json
import faiss
import numpy as np
from pypdf import PdfReader
from config import BASE_DIR, config
from services.llm_client import embedding_model

INDEX_DIR = BASE_DIR / "data" / "faiss_index"


def _chunks(text: str, size: int = 1000, overlap: int = 150):
    for start in range(0, len(text), size - overlap):
        yield text[start:start + size]


@lru_cache(maxsize=2)
def _load_index_cached(index_path: str, index_mtime_ns: int, meta_mtime_ns: int):
    del index_mtime_ns, meta_mtime_ns  # included in cache key to auto-reload after upload
    index = faiss.read_index(index_path)
    meta = json.loads((INDEX_DIR / "meta.json").read_text(encoding="utf-8"))
    return index, meta


@lru_cache(maxsize=128)
def _embed_query_cached(base_url: str, api_key: str, model_name: str, query: str) -> tuple[float, ...]:
    del base_url, api_key, model_name
    return tuple(embedding_model().embed_query(query))


def ingest_pdf(data: bytes, source: str) -> int:
    docs = [{"source": source, "page": n, "text": c}
            for n, page in enumerate(PdfReader(io.BytesIO(data)).pages, 1)
            for c in _chunks(page.extract_text() or "") if c.strip()]
    if not docs:
        return 0
    vectors = np.array(embedding_model().embed_documents([d["text"] for d in docs]), dtype="float32")
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    index_file, meta_file = INDEX_DIR / "index.faiss", INDEX_DIR / "meta.json"
    if index_file.exists():
        index = faiss.read_index(str(index_file))
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    else:
        index, meta = faiss.IndexFlatL2(vectors.shape[1]), []
    index.add(vectors)
    faiss.write_index(index, str(index_file))
    meta_file.write_text(json.dumps(meta + docs), encoding="utf-8")
    _load_index_cached.cache_clear()
    return len(docs)


def retrieve(query: str, k: int = 4) -> list[dict]:
    index_file = INDEX_DIR / "index.faiss"
    meta_file = INDEX_DIR / "meta.json"
    if not config.llm_enabled or not index_file.exists() or not meta_file.exists():
        return []
    index, meta = _load_index_cached(
        str(index_file), index_file.stat().st_mtime_ns, meta_file.stat().st_mtime_ns
    )
    vec_tuple = _embed_query_cached(
        config.OPENAI_BASE_URL, config.OPENAI_API_KEY, config.EMBEDDING_MODEL, " ".join(query.lower().split())
    )
    vector = np.array([vec_tuple], dtype="float32")
    _, ids = index.search(vector, min(k, index.ntotal))
    return [meta[i] for i in ids[0] if i >= 0]

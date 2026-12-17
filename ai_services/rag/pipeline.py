"""
LangChain + ChromaDB RAG Pipeline for Agricultural Knowledge Retrieval.

Pipeline:
1. Extract text from uploaded PDF (via pypdf) or TXT/MD documents.
2. Split into overlapping chunks with LangChain RecursiveCharacterTextSplitter.
3. Generate embeddings and store chunks in persistent ChromaDB collection.
4. Retrieve top semantically similar chunks with document title & page metadata.
5. Pass retrieved context to the LLM (when configured) to generate grounded, cited answers.
"""
from pathlib import Path
from django.conf import settings

from ai_services.llm.assistant import generate_assistant_reply, get_llm_status

COLLECTION_NAME = "agrismart_knowledge"


def _get_embedding_function():
    from chromadb.utils import embedding_functions
    from sklearn.feature_extraction.text import HashingVectorizer
    from sklearn.preprocessing import normalize

    emb_provider = settings.AI_CONFIG.get("EMBEDDING_PROVIDER", "local_dense")
    openai_key = settings.AI_CONFIG.get("OPENAI_API_KEY", "").strip()

    if emb_provider == "openai" and openai_key:
        return emb_provider, embedding_functions.OpenAIEmbeddingFunction(
            api_key=openai_key,
            model_name=settings.AI_CONFIG.get("EMBEDDING_MODEL", "text-embedding-3-small"),
        )
    if emb_provider == "chromadb_onnx":
        return emb_provider, embedding_functions.DefaultEmbeddingFunction()

    class LocalDenseEmbeddingFunction:
        def __init__(self):
            self.word_vec = HashingVectorizer(
                n_features=256, ngram_range=(1, 2), norm=None, alternate_sign=True
            )
            self.char_vec = HashingVectorizer(
                analyzer="char_wb", n_features=128, ngram_range=(3, 5), norm=None, alternate_sign=True
            )

        def __call__(self, texts):
            import numpy as np

            texts_list = list(texts)
            w_mat = self.word_vec.transform(texts_list).toarray()
            c_mat = self.char_vec.transform(texts_list).toarray()
            combined = np.hstack([w_mat, c_mat]).astype(np.float32)
            normed = normalize(combined, norm="l2")
            return normed.tolist()

    return "local_dense", LocalDenseEmbeddingFunction()


def _get_chroma_collection():
    import chromadb

    persist_dir = Path(settings.AI_CONFIG["CHROMA_PERSIST_DIR"])
    persist_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist_dir))

    provider_tag, ef = _get_embedding_function()
    collection = client.get_or_create_collection(
        name=f"{COLLECTION_NAME}_{provider_tag}",
        metadata={"hnsw:space": "cosine"},
    )
    return collection, ef


def extract_document_segments(file_path: str | Path) -> list[dict]:
    """Extract text segments (with page numbers for PDFs) from .pdf, .txt, or .md files."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    segments = []

    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        for page_num, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                segments.append({"text": text, "page": page_num})
    elif suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if text:
            segments.append({"text": text, "page": 1})
    else:
        raise ValueError("Unsupported document type. Upload PDF, TXT, or MD files.")

    if not segments:
        raise ValueError("No readable text could be extracted from this document.")
    return segments


def ingest_document_to_chroma(file_path: str | Path, doc_id: int, title: str) -> int:
    """Chunk, embed, and store a document in ChromaDB. Returns number of chunks indexed."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    segments = extract_document_segments(file_path)
    splitter = RecursiveCharacterTextSplitter(chunk_size=750, chunk_overlap=120)

    ids = []
    documents = []
    metadatas = []
    chunk_counter = 0

    for seg in segments:
        chunks = splitter.split_text(seg["text"])
        for chunk in chunks:
            ids.append(f"doc_{doc_id}_chunk_{chunk_counter}")
            documents.append(chunk)
            metadatas.append(
                {
                    "doc_id": str(doc_id),
                    "title": title,
                    "page": seg["page"],
                    "chunk_index": chunk_counter,
                }
            )
            chunk_counter += 1

    if not documents:
        raise ValueError("Document produced zero indexable text chunks.")

    collection, ef = _get_chroma_collection()
    embeddings = ef(documents)
    collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
    return len(documents)


def delete_document_from_chroma(doc_id: int) -> None:
    collection, _ = _get_chroma_collection()
    collection.delete(where={"doc_id": str(doc_id)})


def search_knowledge_base(query: str, top_k: int = 4) -> list[dict]:
    """Perform semantic similarity search against ChromaDB and return ranked passages."""
    collection, ef = _get_chroma_collection()
    total_chunks = collection.count()
    if total_chunks == 0:
        return []

    n = min(top_k, total_chunks)
    query_vec = ef([query])
    res = collection.query(
        query_embeddings=query_vec,
        n_results=n,
        include=["documents", "metadatas", "distances"],
    )

    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]

    matches = []
    for text, meta, dist in zip(docs, metas, dists):
        similarity = round(max(0.0, 1.0 - float(dist)) * 100.0, 1)
        matches.append(
            {
                "doc_id": meta.get("doc_id"),
                "title": meta.get("title", "Untitled Document"),
                "page": meta.get("page", 1),
                "chunk_index": meta.get("chunk_index", 0),
                "similarity_pct": similarity,
                "content": text,
            }
        )
    return matches


def query_rag_assistant(
    question: str,
    language: str = "en",
    farm_context: str = "",
    history: list[dict] | None = None,
    top_k: int = 4,
) -> dict:
    """Retrieve matching agricultural documents from ChromaDB and synthesize a grounded LLM answer."""
    sources = search_knowledge_base(question, top_k=top_k)

    if sources:
        formatted_context = "\n\n".join(
            f"[Source: {s['title']} | Page {s['page']} | Similarity {s['similarity_pct']}%]\n{s['content']}"
            for s in sources
        )
    else:
        formatted_context = "No matching passages were found in the uploaded agricultural knowledge base."

    llm_status = get_llm_status()
    if not llm_status["configured"]:
        return {
            "llm_configured": False,
            "provider": llm_status["provider"],
            "model": llm_status["model"],
            "answer": None,
            "sources": sources,
            "detail": (
                f"Semantic search retrieved {len(sources)} passage(s) from ChromaDB, "
                f"but {llm_status['required_env']} is not configured in backend .env to generate a synthesized answer."
            ),
        }

    llm_result = generate_assistant_reply(
        question=question,
        language=language,
        farm_context=farm_context,
        history=history,
        rag_context=formatted_context,
    )
    return {
        "llm_configured": True,
        "provider": llm_result["provider"],
        "model": llm_result["model"],
        "answer": llm_result["answer"],
        "sources": sources,
        "has_sourced_context": len(sources) > 0,
    }

"""
shared/utils/rag_engine.py
EU FinTech RAG Engine — supports OpenAI, Anthropic, Ollama.
"""
import os, json, hashlib, logging
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

@dataclass
class RAGConfig:
    llm_provider: str = "openai"
    model: str = "gpt-4o"
    embedding_provider: str = "openai"
    embedding_model: str = "text-embedding-3-small"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k: int = 5
    temperature: float = 0.1
    max_tokens: int = 2000
    ollama_url: str = "http://localhost:11434"
    persist_directory: str = "./chroma_db"

@dataclass
class RAGResult:
    answer: str
    sources: List[Dict]
    query: str
    model_used: str
    chunks_retrieved: int

class DocumentChunker:
    def __init__(self, chunk_size=1000, overlap=200):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text, metadata):
        chunks, start, cid = [], 0, 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk = text[start:end]
            if end < len(text):
                lp = chunk.rfind(". ")
                if lp > self.chunk_size * 0.5:
                    chunk = chunk[:lp+1]; end = start + lp + 1
            chunks.append({"text": chunk.strip(), "metadata": {**metadata, "chunk_id": cid}})
            cid += 1; start = end - self.overlap
        return chunks

class DocumentLoader:
    SUPPORTED = {".txt", ".md", ".pdf", ".json"}

    def load_directory(self, directory):
        docs, path = [], Path(directory)
        if not path.exists():
            logger.warning(f"Directory {directory} not found"); return docs
        for fp in path.rglob("*"):
            if fp.suffix.lower() in self.SUPPORTED:
                doc = None
                if fp.suffix.lower() in {".txt", ".md"}:
                    doc = self._load_text(fp)
                elif fp.suffix.lower() == ".pdf":
                    doc = self._load_pdf(fp)
                if doc:
                    docs.append(doc); logger.info(f"Loaded: {fp.name}")
        logger.info(f"Total: {len(docs)} documents"); return docs

    def _load_text(self, path):
        try:
            return {"text": path.read_text(encoding="utf-8", errors="replace"),
                    "metadata": {"source": str(path), "filename": path.name}}
        except Exception as e:
            logger.error(f"Error loading {path}: {e}"); return None

    def _load_pdf(self, path):
        try:
            import pypdf
            parts = []
            with open(path, "rb") as f:
                reader = pypdf.PdfReader(f)
                for i, pg in enumerate(reader.pages):
                    t = pg.extract_text()
                    if t: parts.append(f"[Page {i+1}]\n{t}")
            return {"text": "\n\n".join(parts), "metadata": {"source": str(path), "filename": path.name}}
        except ImportError:
            logger.warning("Install pypdf: pip install pypdf"); return None

class EmbeddingProvider:
    def __init__(self, provider="openai", model="text-embedding-3-small"):
        self.provider = provider; self.model = model; self._local = None

    def embed(self, texts):
        if self.provider == "openai":
            import openai
            c = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            out = []
            for i in range(0, len(texts), 100):
                r = c.embeddings.create(model=self.model, input=texts[i:i+100])
                out.extend([x.embedding for x in r.data])
            return out
        else:
            from sentence_transformers import SentenceTransformer
            if not self._local:
                logger.info("Loading local embedding model...")
                self._local = SentenceTransformer("all-MiniLM-L6-v2")
            return self._local.encode(texts, show_progress_bar=len(texts)>10).tolist()

class VectorStore:
    def __init__(self, persist_directory="./chroma_db", collection_name="docs"):
        self.persist_dir = persist_directory; self.col_name = collection_name; self._col = None

    def _coll(self):
        if not self._col:
            import chromadb
            c = chromadb.PersistentClient(path=self.persist_dir)
            self._col = c.get_or_create_collection(self.col_name, metadata={"hnsw:space": "cosine"})
        return self._col

    def add(self, chunks, embeddings):
        ids = [f"c_{hashlib.md5(c['text'].encode()).hexdigest()[:12]}" for c in chunks]
        coll = self._coll()
        for i in range(0, len(ids), 100):
            coll.add(ids=ids[i:i+100], documents=[c["text"] for c in chunks[i:i+100]],
                     embeddings=embeddings[i:i+100], metadatas=[c["metadata"] for c in chunks[i:i+100]])
        logger.info(f"Stored {len(ids)} chunks")

    def query(self, qemb, k=5):
        coll = self._coll()
        r = coll.query(query_embeddings=[qemb], n_results=min(k, max(coll.count(), 1)))
        return [{"text": r["documents"][0][i], "metadata": r["metadatas"][0][i]}
                for i in range(len(r["documents"][0]))]

    def count(self):
        return self._coll().count()

class LLMProvider:
    def __init__(self, provider, model, temperature=0.1, max_tokens=2000, ollama_url="http://localhost:11434"):
        self.p = provider; self.m = model; self.t = temperature
        self.mt = max_tokens; self.url = ollama_url

    def generate(self, sys_p, user_p):
        if self.p == "openai":
            import openai
            c = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            r = c.chat.completions.create(model=self.m,
                messages=[{"role":"system","content":sys_p},{"role":"user","content":user_p}],
                temperature=self.t, max_tokens=self.mt)
            return r.choices[0].message.content
        elif self.p == "anthropic":
            import anthropic
            c = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
            r = c.messages.create(model=self.m, max_tokens=self.mt, system=sys_p,
                messages=[{"role":"user","content":user_p}])
            return r.content[0].text
        elif self.p == "ollama":
            import requests
            r = requests.post(f"{self.url}/api/generate",
                json={"model":self.m,"prompt":f"[INST]{sys_p}\n\n{user_p}[/INST]","stream":False,
                      "options":{"temperature":self.t,"num_predict":self.mt}}, timeout=120)
            r.raise_for_status(); return r.json()["response"]

class RAGEngine:
    def __init__(self, config=None, **kw):
        self.config = config or RAGConfig(**{k:v for k,v in kw.items()
                                             if k in RAGConfig.__dataclass_fields__})
        c = self.config
        self.loader = DocumentLoader()
        self.chunker = DocumentChunker(c.chunk_size, c.chunk_overlap)
        self.embedder = EmbeddingProvider(c.embedding_provider, c.embedding_model)
        self.store = VectorStore(c.persist_directory)
        self.llm = LLMProvider(c.llm_provider, c.model, c.temperature, c.max_tokens, c.ollama_url)

    def load_documents(self, directory, force=False):
        if self.store.count() > 0 and not force:
            logger.info(f"Store has {self.store.count()} chunks. Use force=True to reindex."); return
        docs = self.loader.load_directory(directory)
        if not docs: logger.warning("No documents found!"); return
        chunks = [ch for d in docs for ch in self.chunker.chunk_text(d["text"], d["metadata"])]
        embs = self.embedder.embed([c["text"] for c in chunks])
        self.store.add(chunks, embs); logger.info("✅ Indexing complete!")

    def query(self, question, system=""):
        qemb = self.embedder.embed([question])[0]
        chunks = self.store.query(qemb, self.config.top_k)
        if not chunks:
            return RAGResult("No relevant documents found.", [], question, self.config.model, 0)
        ctx = "\n\n---\n\n".join(
            f"[Source {i+1} — {c['metadata'].get('filename','?')}]\n{c['text']}"
            for i, c in enumerate(chunks))
        sys_p = system or "You are an EU financial compliance expert. Answer using only the provided context. Always cite sources."
        usr_p = f"Context:\n{ctx}\n\nQuestion: {question}\n\nAnswer with citations:"
        ans = self.llm.generate(sys_p, usr_p)
        return RAGResult(ans, [{"filename": c["metadata"].get("filename", "?")} for c in chunks],
                         question, self.config.model, len(chunks))

    def interactive_session(self, system=""):
        print(f"\n🏦 EU FinTech RAG | {self.config.llm_provider}/{self.config.model} | {self.store.count()} chunks\nType 'quit' to exit\n")
        while True:
            try:
                q = input("Question: ").strip()
                if q.lower() in {"quit","exit","q"}: break
                if not q: continue
                r = self.query(q, system)
                print(f"\n📋 {r.answer}\n📚 Sources: {', '.join(set(s['filename'] for s in r.sources))}\n" + "-"*60 + "\n")
            except KeyboardInterrupt: break

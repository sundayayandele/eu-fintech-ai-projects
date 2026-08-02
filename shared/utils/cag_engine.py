"""shared/utils/cag_engine.py — CAG (Cache-Augmented Generation) engine."""
import os, json, logging
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CAGConfig:
    llm_provider: str = "openai"
    model: str = "gpt-4o"
    temperature: float = 0.1
    max_tokens: int = 4000
    max_context_chars: int = 200000
    ollama_url: str = "http://localhost:11434"
    cache_file: str = ".cag_cache.json"

@dataclass
class CAGResult:
    answer: str
    query: str
    model_used: str
    total_context_chars: int
    documents_loaded: int

class CAGEngine:
    def __init__(self, config=None, **kw):
        self.config = config or CAGConfig(**{k:v for k,v in kw.items() if k in CAGConfig.__dataclass_fields__})
        self._context = ""; self._documents = []; self._loaded = False

    def load_documents(self, directory, force_reload=False):
        cache = Path(self.config.cache_file)
        if cache.exists() and not force_reload:
            try:
                c = json.loads(cache.read_text())
                self._context = c["context"]; self._documents = c["documents"]; self._loaded = True
                logger.info(f"✅ Loaded from cache: {len(self._documents)} docs, {len(self._context):,} chars"); return
            except: pass
        path = Path(directory)
        if not path.exists(): raise FileNotFoundError(f"Directory not found: {directory}")
        docs = []
        for fp in sorted(path.rglob("*")):
            if fp.suffix.lower() in {".txt",".md"}:
                try:
                    docs.append({"filename": fp.name, "text": fp.read_text(encoding="utf-8", errors="replace")})
                    logger.info(f"Loaded: {fp.name}")
                except Exception as e: logger.error(f"Error: {e}")
        if not docs: logger.warning("No documents found!"); return
        parts = ["# DOCUMENT LIBRARY\n"]; total = 0
        for d in docs:
            content = f"\n{'='*60}\n## {d['filename']}\n{'='*60}\n{d['text']}\n"
            if total + len(content) > self.config.max_context_chars: break
            parts.append(content); total += len(content)
        self._context = "\n".join(parts); self._documents = docs; self._loaded = True
        cache.write_text(json.dumps({"context": self._context, "documents": docs}))
        logger.info(f"✅ Loaded {len(docs)} documents ({total:,} chars)")

    def query(self, question, system=""):
        if not self._loaded: raise RuntimeError("Call load_documents() first")
        sys_p = system or "You are an EU financial expert. Answer based only on the provided documents."
        usr_p = f"{self._context}\n\n{'='*60}\nQUESTION: {question}\n\nAnswer with document references:"
        ans = self._call_llm(sys_p, usr_p)
        return CAGResult(ans, question, self.config.model, len(self._context), len(self._documents))

    def _call_llm(self, s, u):
        if self.config.llm_provider == "openai":
            import openai; c = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            r = c.chat.completions.create(model=self.config.model, messages=[{"role":"system","content":s},{"role":"user","content":u}], temperature=self.config.temperature, max_tokens=self.config.max_tokens)
            return r.choices[0].message.content
        elif self.config.llm_provider == "anthropic":
            import anthropic; c = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
            r = c.messages.create(model=self.config.model, max_tokens=self.config.max_tokens, system=s, messages=[{"role":"user","content":u}])
            return r.content[0].text
        elif self.config.llm_provider == "ollama":
            import requests; r = requests.post(f"{self.config.ollama_url}/api/generate", json={"model":self.config.model,"prompt":f"[INST]{s}\n\n{u}[/INST]","stream":False,"options":{"temperature":self.config.temperature,"num_predict":self.config.max_tokens}}, timeout=180)
            r.raise_for_status(); return r.json()["response"]

    def interactive_session(self, system=""):
        print(f"\n🏦 CAG Assistant | {self.config.llm_provider}/{self.config.model} | {len(self._documents)} docs\nType 'quit' to exit\n")
        while True:
            try:
                q = input("Question: ").strip()
                if q.lower() in {"quit","exit","q"}: break
                if not q: continue
                r = self.query(q, system); print(f"\n📋 {r.answer}\n" + "-"*60 + "\n")
            except KeyboardInterrupt: break

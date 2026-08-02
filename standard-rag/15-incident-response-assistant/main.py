"""
Standard RAG: DORA Incident Response Assistant
Regulation: DORA
Usage: python main.py --query "Question" --llm openai
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.rag_engine import RAGEngine, RAGConfig

SYSTEM = """You are a DORA incident response coordinator. Classify incidents as MAJOR/NON-MAJOR (Art.18). Generate reporting timeline (Initial: 4h, Intermediate: 72h, Final: 1 month). Draft notification fields for competent authority."""
DATA_DIR = "./data/sample_docs"

def main():
    parser = argparse.ArgumentParser(description="DORA Incident Response Assistant")
    parser.add_argument("--query", "-q")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--reindex", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()
    defaults = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    cfg = RAGConfig(llm_provider=args.llm, model=args.model or defaults[args.llm],
                    embedding_provider="openai" if args.llm=="openai" else "local",
                    persist_directory="./chroma_15_incid")
    engine = RAGEngine(cfg)
    engine.load_documents(DATA_DIR, force=args.reindex)
    if args.interactive:
        engine.interactive_session(SYSTEM)
    elif args.query:
        r = engine.query(args.query, SYSTEM)
        print(f"\n{r.answer}")
        print(f"\nSources: {', '.join(set(s['filename'] for s in r.sources))}")
    else:
        r = engine.query("Core banking system down 5 hours, all customers affected. What are our DORA obligations?", SYSTEM)
        print(r.answer)
        print("\nRun --help to see all options")

if __name__ == "__main__":
    main()

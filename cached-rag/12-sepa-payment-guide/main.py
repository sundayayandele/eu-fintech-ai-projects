"""
Cached RAG: SEPA Payment Guide
Regulation: SEPA EPC Rulebooks
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.cag_engine import CAGEngine, CAGConfig

SYSTEM = """You are a SEPA operations expert. Answer about: SCT (D+1), SCT Inst (10 seconds, EUR 100k), SDD Core (D-5), SDD B2B (D-3), return codes, mandate requirements, settlement windows."""
DATA_DIR = "./data/sample_docs"

def main():
    parser = argparse.ArgumentParser(description="SEPA Payment Guide")
    parser.add_argument("--query", "-q")
    parser.add_argument("--summarize", action="store_true")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()
    defaults = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    cfg = CAGConfig(llm_provider=args.llm, model=args.model or defaults[args.llm])
    engine = CAGEngine(cfg)
    engine.load_documents(DATA_DIR)
    if args.summarize:
        r = engine.query("Generate a structured executive summary of all loaded documents.", SYSTEM)
        print(r.answer)
    elif args.query:
        r = engine.query(args.query, SYSTEM)
        print(r.answer)
    elif args.interactive:
        engine.interactive_session(SYSTEM)
    else:
        r = engine.query("What are the key highlights from the loaded documents?", SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

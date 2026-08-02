"""
Graph RAG Project 02: EU Regulatory Relationship Graph
=======================================================
Maps the interconnections between EU financial regulations as a knowledge graph.
Allows traversal like: DORA → references → GDPR → implements → EU AI Act

WHY GRAPH: EU regulations are deeply cross-referenced. When a new regulation
arrives, you need to understand its full ripple effect across your compliance
framework. Graph traversal reveals multi-regulation dependencies instantly.

Run: python main.py --query "Which regulations does DORA reference?"
     python main.py --impact "EU AI Act"   # Impact analysis of one regulation
     python main.py --overlap "DORA" "GDPR" # Find overlapping obligations
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are an EU financial regulatory mapping expert.
You analyse how EU regulations interconnect and overlap.
When answering, always cite: specific articles, compliance deadlines, and
which entities are affected by each regulation and cross-reference."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "DORA", "type": "Regulation", "ref": "EU 2022/2554", "effective": "2025-01-17", "scope": "All financial entities"},
            {"name": "EU AI Act", "type": "Regulation", "ref": "EU 2024/1689", "effective": "2025-02-01+", "scope": "AI system providers/deployers"},
            {"name": "GDPR", "type": "Regulation", "ref": "EU 2016/679", "effective": "2018-05-25", "scope": "All data processors"},
            {"name": "MiFID II", "type": "Directive", "ref": "2014/65/EU", "effective": "2018-01-03"},
            {"name": "PSD2", "type": "Directive", "ref": "2015/2366", "effective": "2019-09-14"},
            {"name": "AMLD6", "type": "Directive", "ref": "EU 2018/1673", "effective": "2020-12-03"},
            {"name": "CSRD", "type": "Directive", "ref": "2022/2464", "effective": "2024-01-05"},
            {"name": "CRR III", "type": "Regulation", "ref": "EU 2024/1623", "effective": "2025-01-01"},
            {"name": "NIS2", "type": "Directive", "ref": "EU 2022/2555", "effective": "2024-10-17"},
            {"name": "EMIR", "type": "Regulation", "ref": "EU 648/2012", "effective": "2012+"},
            {"name": "SFDR", "type": "Regulation", "ref": "EU 2019/2088", "effective": "2021-03-10"},
            {"name": "EBA GL ICT Risk", "type": "Guideline", "ref": "EBA/GL/2019/04", "status": "Superseded by DORA"},
            {"name": "TIBER-EU", "type": "Framework", "ref": "ECB 2018", "scope": "TLPT testing"},
            {"name": "Digital Omnibus", "type": "Proposal", "ref": "COM/2025/837", "status": "Draft 2025"},
        ],
        "relationships": [
            {"source": "DORA", "target": "GDPR", "type": "REFERENCES", "detail": "Art.9 data breach reporting aligns with GDPR Art.33"},
            {"source": "DORA", "target": "NIS2", "type": "LEX_SPECIALIS", "detail": "DORA supersedes NIS2 for in-scope financial entities"},
            {"source": "DORA", "target": "EBA GL ICT Risk", "type": "SUPERSEDES"},
            {"source": "DORA", "target": "TIBER-EU", "type": "REFERENCES", "detail": "Art.26 TLPT must follow TIBER-EU framework"},
            {"source": "EU AI Act", "target": "DORA", "type": "COMPLEMENTS", "detail": "AI systems in ICT functions subject to both"},
            {"source": "EU AI Act", "target": "GDPR", "type": "COMPLEMENTS", "detail": "Art.10 data governance aligns with GDPR"},
            {"source": "EU AI Act", "target": "MiFID II", "type": "COMPLEMENTS", "detail": "Credit scoring AI subject to both"},
            {"source": "AMLD6", "target": "GDPR", "type": "REFERENCES", "detail": "Data retention for AML must balance GDPR rights"},
            {"source": "PSD2", "target": "GDPR", "type": "REFERENCES", "detail": "SCA and open banking data subject to GDPR"},
            {"source": "CSRD", "target": "SFDR", "type": "REFERENCES", "detail": "CSRD disclosures feed SFDR fund reporting"},
            {"source": "CRR III", "target": "EMIR", "type": "REFERENCES", "detail": "Derivatives clearing aligns RWA and EMIR margin"},
            {"source": "Digital Omnibus", "target": "DORA", "type": "AMENDS", "detail": "Proposed single incident reporting point"},
            {"source": "Digital Omnibus", "target": "GDPR", "type": "AMENDS", "detail": "Aligns breach thresholds"},
            {"source": "Digital Omnibus", "target": "EU AI Act", "type": "AMENDS", "detail": "Extends high-risk AI deadlines"},
            {"source": "MiFID II", "target": "EMIR", "type": "REFERENCES", "detail": "Derivative transaction reporting"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/regulatory_graph.json")
    return data

def main():
    parser = argparse.ArgumentParser(description="EU Regulatory Relationship Graph")
    parser.add_argument("--query", "-q")
    parser.add_argument("--impact", metavar="REGULATION", help="Impact analysis of one regulation")
    parser.add_argument("--overlap", nargs=2, metavar=("REG_A","REG_B"), help="Find overlap between two regulations")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()

    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=3)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/regulatory_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)

    if args.impact:
        r = engine.query(f"What is the full regulatory impact of {args.impact}? Which other regulations does it reference, supersede, or interact with? What are the compliance obligations created?",
                         start_entity=args.impact, system_context=SYSTEM)
        print(f"\n📋 Impact Analysis — {args.impact}:\n{r.answer}")
    elif args.overlap:
        r = engine.find_connection(args.overlap[0], args.overlap[1])
        print(f"\n🔗 Overlap — {args.overlap[0]} ↔ {args.overlap[1]}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM)
        print(f"\n📋 Answer:\n{r.answer}")
    elif args.interactive:
        engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Which EU regulations have the most cross-references and what does that mean for compliance teams?", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

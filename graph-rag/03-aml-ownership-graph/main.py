"""
Graph RAG Project 03: AML Beneficial Ownership Graph
======================================================
Graph RAG for tracing beneficial ownership chains and detecting AML patterns.
Traverses corporate ownership structures to find Ultimate Beneficial Owners (UBOs)
and identify connections to sanctioned entities or PEPs.

AMLD6/AMLA requirement: Identify UBOs with ≥25% ownership through any chain.
Shell company layering creates chains that standard RAG cannot navigate —
Graph RAG traverses OWNS/CONTROLS edges across multiple hops.

Run: python main.py --trace "Shell Corp Alpha"   # Trace UBO chain
     python main.py --sanctions-check "Company X" # Check sanctions links
     python main.py --pep-check "Person Name"     # PEP network check
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are an AML investigation specialist tracing beneficial ownership.
Graph RAG reveals corporate ownership chains that standard RAG cannot follow.

EU AML Requirements:
- AMLD5/6: Identify UBO with ≥25% ownership/voting rights/control
- AMLA Regulation: New central AML authority from 2025 with direct supervision
- Register of Beneficial Owners: EU-wide interconnected registers
- Enhanced Due Diligence: Required for all PEPs and high-risk jurisdictions

When analyzing ownership:
1. Traverse ALL ownership chains regardless of jurisdiction
2. Flag any PEP connections (direct or within 2 hops)
3. Flag offshore/high-risk jurisdictions
4. Flag circular ownership (indicates possible fraud)
5. Calculate EFFECTIVE ownership percentage through chains
6. Recommend CDD level: Standard/Enhanced/Refused"""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "EuroTech SA", "type": "Company", "country": "DE", "registered": True},
            {"name": "Alpha Holdings Ltd", "type": "Company", "country": "Malta", "shell": True},
            {"name": "Beta Investments BVI", "type": "Company", "country": "BVI", "shell": True, "high_risk": True},
            {"name": "Gamma Trust", "type": "Trust", "country": "Cayman", "high_risk": True},
            {"name": "Mr. Viktor Petrov", "type": "Person", "nationality": "RU", "pep": True, "pep_type": "Former minister"},
            {"name": "Ms. Ingrid Larsson", "type": "Person", "nationality": "SE", "pep": False},
            {"name": "Sanctioned Entity LLC", "type": "Company", "country": "RU", "sanctioned": True, "sanction_list": "EU/OFAC"},
            {"name": "Nordic Pension Fund", "type": "Fund", "country": "SE", "regulated": True},
            {"name": "Account DE123456", "type": "Account", "bank": "OurBank SA", "currency": "EUR"},
            {"name": "Account BVI789", "type": "Account", "bank": "Offshore Bank", "currency": "USD", "high_risk": True},
        ],
        "relationships": [
            {"source": "EuroTech SA", "target": "Alpha Holdings Ltd", "type": "OWNED_BY", "share_pct": 60},
            {"source": "Alpha Holdings Ltd", "target": "Beta Investments BVI", "type": "OWNED_BY", "share_pct": 75},
            {"source": "Beta Investments BVI", "target": "Gamma Trust", "type": "OWNED_BY", "share_pct": 100},
            {"source": "Gamma Trust", "target": "Mr. Viktor Petrov", "type": "CONTROLLED_BY", "role": "Settlor/Beneficiary"},
            {"source": "Mr. Viktor Petrov", "target": "Sanctioned Entity LLC", "type": "CONNECTED_TO", "detail": "Former board member"},
            {"source": "Beta Investments BVI", "target": "Account BVI789", "type": "HAS_ACCOUNT"},
            {"source": "EuroTech SA", "target": "Account DE123456", "type": "HAS_ACCOUNT"},
            {"source": "Account DE123456", "target": "Account BVI789", "type": "TRANSACTS_WITH", "freq": "Monthly", "avg_eur_mn": 0.8},
            {"source": "Nordic Pension Fund", "target": "EuroTech SA", "type": "OWNS", "share_pct": 15},
            {"source": "Ms. Ingrid Larsson", "target": "Nordic Pension Fund", "type": "CONTROLS", "role": "CEO"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/aml_ownership_graph.json")
    return data

def main():
    parser = argparse.ArgumentParser(description="AML Beneficial Ownership Graph")
    parser.add_argument("--trace", "-t", metavar="ENTITY", help="Trace UBO chain from entity")
    parser.add_argument("--sanctions-check", "-s", metavar="ENTITY")
    parser.add_argument("--query", "-q")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()

    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=5)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/aml_ownership_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)

    if args.trace:
        r = engine.query(
            f"Trace the full beneficial ownership chain from {args.trace}. "
            "Who is the Ultimate Beneficial Owner? Are there PEPs, sanctioned entities, "
            "or high-risk jurisdictions in the chain? Calculate effective ownership percentages. "
            "Recommend CDD level required under AMLD6.",
            start_entity=args.trace, max_hops=5, system_context=SYSTEM)
        print(f"\n🔍 UBO Chain — {args.trace}:\n{r.answer}")
        if r.risk_score: print(f"⚠️ Risk Score: {r.risk_score:.2f}")
    elif args.sanctions_check:
        r = engine.query(
            f"Check if {args.sanctions_check} has any direct or indirect connections "
            "to sanctioned entities. Traverse all relationships up to 5 hops.",
            start_entity=args.sanctions_check, max_hops=5, system_context=SYSTEM)
        print(f"\n🚨 Sanctions Check — {args.sanctions_check}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM)
        print(f"\n📋 Answer:\n{r.answer}")
    elif args.interactive:
        engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Trace the beneficial ownership of EuroTech SA. Who is the UBO?",
                         start_entity="EuroTech SA", max_hops=5, system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

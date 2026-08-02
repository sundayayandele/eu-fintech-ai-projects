"""
Graph RAG Project 01: Counterparty Risk Knowledge Graph
==========================================================
Models the network of bank-to-bank exposures, counterparty relationships,
and systemic risk using a knowledge graph. Enables multi-hop risk traversal:
"If Bank X defaults, which of our positions are indirectly affected?"

WHY GRAPH RAG HERE?
Standard RAG would find text chunks mentioning "Bank X exposure".
Graph RAG traverses: OurBank → EXPOSED_TO → Bank X → EXPOSED_TO → Bank Y
revealing INDIRECT systemic risk that flat search completely misses.

Regulations: CRR III (EU 2024/1623), Basel IV Large Exposures, SREP,
             EBA GL on internal governance, DORA (operational risk)

Run:
    python main.py --analyze "Bank X"                # Counterparty risk profile
    python main.py --systemic                        # Full systemic risk map
    python main.py --connect "Our Bank" "Lehman-like"# Find connection path
    python main.py --interactive
"""
import os, sys, json, argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a senior counterparty credit risk analyst at an EU bank.
You have access to a knowledge graph of interbank exposures and relationships.

Key regulatory context:
- CRR III Article 395: Large exposure limit = 25% of Tier 1 capital
- CRR III Article 403: Connected clients must be treated as single exposure
- Basel IV: Counterparty Credit Risk (CCR) capital charges for derivatives
- SREP: ECB/EBA supervisory review evaluates counterparty concentration

When analyzing counterparty risk:
1. Identify DIRECT exposures (first hop)
2. Identify INDIRECT exposures through connected entities (2nd-3rd hop)
3. Flag any large exposure limit breaches (>25% Tier 1 capital)
4. Calculate total group exposure (connected clients rule)
5. Assess correlation risk (same sector/geography clusters)
6. Note any DORA ICT third-party concentration from same counterparties"""


def build_sample_graph(engine):
    """Build a sample EU interbank counterparty risk graph."""
    data = {
        "entities": [
            {"name": "OurBank SA", "type": "Bank", "country": "DE",
             "tier1_capital_eur_bn": 8.5, "total_assets_eur_bn": 142},
            {"name": "BNP Alpha", "type": "Bank", "country": "FR",
             "rating": "A+", "total_assets_eur_bn": 680},
            {"name": "Deutsche Kredit", "type": "Bank", "country": "DE",
             "rating": "A", "total_assets_eur_bn": 280},
            {"name": "Nordea Finance", "type": "Bank", "country": "FI",
             "rating": "AA-", "total_assets_eur_bn": 520},
            {"name": "ItalBank SpA", "type": "Bank", "country": "IT",
             "rating": "BBB", "total_assets_eur_bn": 420, "high_risk": True},
            {"name": "Shell Holdings BVI", "type": "Company", "country": "BVI",
             "jurisdiction": "Offshore", "high_risk": True},
            {"name": "CCP EuroClear", "type": "CentralCounterparty", "country": "BE",
             "systemic": True},
            {"name": "US Investment Corp", "type": "Bank", "country": "US",
             "rating": "AA", "total_assets_eur_bn": 2400},
            {"name": "Real Estate Fund X", "type": "Fund", "country": "LU",
             "sector": "Real Estate"},
            {"name": "AutoCorp GmbH", "type": "Company", "country": "DE",
             "sector": "Automotive", "high_risk": True},
        ],
        "relationships": [
            # OurBank direct exposures
            {"source": "OurBank SA", "target": "BNP Alpha",
             "type": "HAS_EXPOSURE", "product": "Repo", "amount_eur_mn": 450,
             "maturity": "3M", "collateral": "EU Govies"},
            {"source": "OurBank SA", "target": "Deutsche Kredit",
             "type": "HAS_EXPOSURE", "product": "Interbank Loan", "amount_eur_mn": 820,
             "maturity": "1Y", "secured": False},
            {"source": "OurBank SA", "target": "CCP EuroClear",
             "type": "HAS_EXPOSURE", "product": "Derivatives Margin", "amount_eur_mn": 340},
            {"source": "OurBank SA", "target": "ItalBank SpA",
             "type": "HAS_EXPOSURE", "product": "Bond Holdings", "amount_eur_mn": 195,
             "large_exposure_flag": True},
            {"source": "OurBank SA", "target": "Real Estate Fund X",
             "type": "HAS_EXPOSURE", "product": "Fund Units", "amount_eur_mn": 280},
            # Second-hop exposures (OurBank indirect via counterparties)
            {"source": "BNP Alpha", "target": "ItalBank SpA",
             "type": "HAS_EXPOSURE", "product": "Interbank", "amount_eur_bn": 1.2},
            {"source": "BNP Alpha", "target": "US Investment Corp",
             "type": "HAS_EXPOSURE", "product": "Derivatives", "amount_eur_bn": 4.5},
            {"source": "Deutsche Kredit", "target": "AutoCorp GmbH",
             "type": "HAS_EXPOSURE", "product": "Syndicated Loan", "amount_eur_mn": 650},
            {"source": "ItalBank SpA", "target": "Shell Holdings BVI",
             "type": "HAS_EXPOSURE", "product": "Loan", "amount_eur_mn": 180},
            # Ownership/control
            {"source": "Shell Holdings BVI", "target": "Real Estate Fund X",
             "type": "OWNS", "share_pct": 45, "undisclosed": True},
            {"source": "US Investment Corp", "target": "Deutsche Kredit",
             "type": "OWNS", "share_pct": 12, "voting_rights": "Significant"},
        ]
    }
    engine.build_graph_from_dict(data)
    # Save for later runs
    engine.graph.save_to_json("./graph_output/counterparty_graph.json")
    return data


def main():
    parser = argparse.ArgumentParser(description="Counterparty Risk Knowledge Graph")
    parser.add_argument("--analyze", "-a", metavar="ENTITY", help="Analyze counterparty risk for entity")
    parser.add_argument("--systemic", "-s", action="store_true", help="Run systemic risk analysis")
    parser.add_argument("--connect", nargs=2, metavar=("A","B"), help="Find path between two entities")
    parser.add_argument("--hops", type=int, default=3, help="Max hops for traversal (default: 3)")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model", help="Model name")
    args = parser.parse_args()

    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm],
                             max_hops=args.hops)
    engine = GraphRAGEngine(config)

    # Load graph (from file if exists, otherwise build sample)
    graph_file = "./graph_output/counterparty_graph.json"
    if Path(graph_file).exists():
        engine.build_graph_from_json(graph_file)
    else:
        print("Building sample counterparty risk graph...")
        build_sample_graph(engine)

    print(f"\n🕸️  Counterparty Risk Graph | {engine.graph.stats()}")

    if args.analyze:
        print(f"\n🔍 Analyzing counterparty risk for: {args.analyze}")
        result = engine.query(
            f"Provide a complete counterparty risk analysis for {args.analyze}: "
            f"direct exposures, indirect exposures through connected entities, "
            f"regulatory limit breaches, and systemic risk contributions.",
            start_entity=args.analyze,
            max_hops=args.hops,
            system_context=SYSTEM
        )
        print(f"\n📊 Risk Analysis:\n{result.answer}")
        print(f"\n📍 Entities in scope ({len(result.entities_found)}): {', '.join(result.entities_found[:10])}")
        if result.risk_score:
            print(f"⚠️  Risk Score: {result.risk_score:.2f}")

    elif args.systemic:
        print("\n🌐 Running systemic risk analysis across full graph...")
        centrality = engine.graph.compute_centrality()
        print("\n📊 Top systemically important entities (by connectivity):")
        for name, score in list(centrality.items())[:8]:
            print(f"  {name}: {score:.4f}")
        result = engine.query(
            "Identify the top systemic risks in this interbank network: "
            "Which entities are most interconnected? What are the concentration risks? "
            "Are there any large exposure limit violations under CRR III Article 395? "
            "What happens if the most central entity defaults?",
            system_context=SYSTEM
        )
        print(f"\n📋 Systemic Risk Report:\n{result.answer}")

    elif args.connect:
        a, b = args.connect
        print(f"\n🔗 Finding connection path: {a} → {b}")
        result = engine.find_connection(a, b)
        print(f"\n📋 Analysis:\n{result.answer}")
        if result.relationship_path:
            print(f"\n📍 Path ({result.hops_traversed} hops):")
            for step in result.relationship_path:
                print(f"  {step['from']} --[{step['relationship']}]--> {step['to']}")

    elif args.interactive:
        print("\nGraph RAG Interactive Mode:")
        print("  query: OurBank SA | What are our total indirect exposures to Italian banks?")
        print("  connect: OurBank SA | Shell Holdings BVI")
        print("  risk  — Show all risk-flagged entities\n")
        engine.interactive_session(SYSTEM)

    else:
        # Default demo
        print("\n💡 Running demo query: Counterparty risk from ItalBank SpA exposure\n")
        result = engine.query(
            "What is our total direct and indirect exposure to Italian banking sector risk? "
            "Traverse the graph to find all second-order connections and flag any CRR III breaches.",
            start_entity="ItalBank SpA",
            system_context=SYSTEM
        )
        print(result.answer)
        print("\nRun with --help to see all options.")


if __name__ == "__main__":
    main()

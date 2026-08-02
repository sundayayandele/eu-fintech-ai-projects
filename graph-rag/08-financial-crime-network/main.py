"""
Graph RAG Project 08: Financial Crime Transaction Network
==========================================================
Graph RAG for detecting money laundering patterns in transaction networks.
Models accounts, transactions, entities as a graph and detects structural
patterns: smurfing, layering (circular flows), integration (shell companies).

AML pattern detection is INHERENTLY a graph problem — suspicious signals
appear only when transactions are CONNECTED across accounts, entities,
jurisdictions, time windows, and shared identifiers.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a financial intelligence analyst detecting money laundering.
Use graph traversal to identify: smurfing (splitting), layering (circular flows),
integration (legitimate business fronts), and sanctions evasion networks.

FATF Typologies to detect:
1. SMURFING: Many small transactions just below €10k reporting threshold
2. LAYERING: Circular fund flows through multiple jurisdictions  
3. INTEGRATION: Cash-intensive businesses as fronts
4. TRADE-BASED LAUNDERING: Over/under-invoicing in trade finance
5. PROFESSIONAL ENABLERS: Lawyers, accountants facilitating the above

Flag: SAR (Suspicious Activity Report) required? Which FATF indicators triggered?"""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "Account DE-7890", "type": "Account", "bank": "OurBank SA",
             "holder": "RestaurantCo GmbH", "currency": "EUR", "flagged": True},
            {"name": "Account MT-2345", "type": "Account", "bank": "Malta Bank",
             "holder": "Alpha Trading Ltd", "jurisdiction": "Malta", "high_risk": True},
            {"name": "Account BVI-5678", "type": "Account", "bank": "Offshore Bank",
             "holder": "Beta Holdings", "jurisdiction": "BVI", "high_risk": True},
            {"name": "Account DE-1111", "type": "Account", "bank": "OurBank SA",
             "holder": "Mr Dmitri Kozlov", "pep": False},
            {"name": "RestaurantCo GmbH", "type": "Company", "sector": "Hospitality",
             "country": "DE", "cash_intensive": True},
            {"name": "Alpha Trading Ltd", "type": "Company", "shell": True, "country": "MT", "high_risk": True},
            {"name": "Beta Holdings", "type": "Company", "shell": True, "country": "BVI", "high_risk": True},
            {"name": "Structuring Alert", "type": "Alert", "alert_type": "Smurfing",
             "threshold_eur": 10000, "flagged": True},
        ],
        "relationships": [
            {"source": "Account DE-7890", "target": "Account MT-2345", "type": "SENT_FUNDS",
             "amount_eur": 9800, "date": "2025-01", "just_below_threshold": True},
            {"source": "Account DE-7890", "target": "Account MT-2345", "type": "SENT_FUNDS",
             "amount_eur": 9750, "date": "2025-01", "just_below_threshold": True},
            {"source": "Account MT-2345", "target": "Account BVI-5678", "type": "SENT_FUNDS",
             "amount_eur": 19000, "date": "2025-01", "layering": True},
            {"source": "Account BVI-5678", "target": "Account DE-1111", "type": "SENT_FUNDS",
             "amount_eur": 18500, "date": "2025-02", "integration": True},
            {"source": "RestaurantCo GmbH", "target": "Account DE-7890", "type": "CONTROLS"},
            {"source": "Alpha Trading Ltd", "target": "Account MT-2345", "type": "CONTROLS"},
            {"source": "Beta Holdings", "target": "Account BVI-5678", "type": "CONTROLS"},
            {"source": "Account DE-7890", "target": "Structuring Alert", "type": "TRIGGERED"},
            {"source": "RestaurantCo GmbH", "target": "Beta Holdings", "type": "CONNECTED_TO",
             "detail": "Common director Mr Kozlov"},
            {"source": "Account BVI-5678", "target": "Account MT-2345", "type": "SENT_FUNDS",
             "amount_eur": 5000, "date": "2025-03", "circular_flow": True},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/crime_network_graph.json")

def main():
    parser = argparse.ArgumentParser(description="Financial Crime Network Graph")
    parser.add_argument("--investigate", "-n", metavar="ACCOUNT_OR_ENTITY")
    parser.add_argument("--pattern", "-p", choices=["smurfing","layering","circular"])
    parser.add_argument("--query", "-q"); parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"]); parser.add_argument("--model")
    args = parser.parse_args()
    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=5)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/crime_network_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)
    if args.investigate:
        r = engine.query(f"Investigate {args.investigate} for money laundering indicators. Trace all fund flows, identify FATF typologies present, flag SAR requirement, and provide investigation narrative.", start_entity=args.investigate, max_hops=5, system_context=SYSTEM)
        print(f"\n🚨 Investigation — {args.investigate}:\n{r.answer}")
        if r.risk_score: print(f"⚠️ Risk Score: {r.risk_score:.2f}")
    elif args.pattern:
        r = engine.query(f"Identify all {args.pattern} patterns in the transaction network. Provide evidence from the graph.", system_context=SYSTEM)
        print(f"\n🔍 Pattern Analysis — {args.pattern}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive: engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Identify all suspicious transaction patterns. Which accounts should receive SARs?", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

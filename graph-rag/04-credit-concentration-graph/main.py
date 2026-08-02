"""
Graph RAG Project 04: Credit Portfolio Concentration Graph
============================================================
Maps credit exposures across sectors, geographies, and obligor groups
to identify hidden concentration risks. Implements CRR III large exposure
monitoring and IFRS 9 staging assessments using graph traversal.

WHY GRAPH: Credit risk is NETWORKED. A single sector shock (e.g., automotive)
ripples through supplier chains, collateral values, and guarantor networks.
Graph RAG reveals these second-order credit concentration risks.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a credit risk officer analyzing portfolio concentration under CRR III.
Use graph traversal to identify connected obligors (treated as single exposure per CRR Art.4).
Apply IFRS 9 ECL staging and Basel IV output floor considerations.
Flag any exposures approaching the 25% Tier 1 large exposure limit."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "OurBank Portfolio", "type": "Portfolio", "total_exposure_eur_bn": 28.5},
            {"name": "AutoMaker AG", "type": "Obligor", "sector": "Automotive", "country": "DE",
             "exposure_eur_mn": 450, "ifrs9_stage": 2, "pd_1y_pct": 3.2, "rating": "BB+"},
            {"name": "AutoParts GmbH", "type": "Obligor", "sector": "Automotive", "country": "DE",
             "exposure_eur_mn": 180, "ifrs9_stage": 1, "pd_1y_pct": 1.1},
            {"name": "EV Battery Co", "type": "Obligor", "sector": "Technology", "country": "PL",
             "exposure_eur_mn": 95, "ifrs9_stage": 1},
            {"name": "PropCo Italia Srl", "type": "Obligor", "sector": "Real Estate", "country": "IT",
             "exposure_eur_mn": 320, "ifrs9_stage": 2, "collateral_type": "Commercial Property"},
            {"name": "Hotel Group Spain SA", "type": "Obligor", "sector": "Hospitality", "country": "ES",
             "exposure_eur_mn": 210, "ifrs9_stage": 2},
            {"name": "Sovereign Italy", "type": "Sovereign", "country": "IT",
             "exposure_eur_bn": 2.4, "rating": "BBB"},
            {"name": "Automotive Sector", "type": "Sector", "name": "Automotive Sector",
             "total_eu_exposure_pct_gdp": 4.2},
            {"name": "Real Estate Collateral Pool", "type": "CollateralPool",
             "total_value_eur_bn": 1.8, "ltv_avg_pct": 68},
        ],
        "relationships": [
            {"source": "OurBank Portfolio", "target": "AutoMaker AG", "type": "HAS_EXPOSURE", "amount_eur_mn": 450},
            {"source": "OurBank Portfolio", "target": "PropCo Italia Srl", "type": "HAS_EXPOSURE", "amount_eur_mn": 320},
            {"source": "OurBank Portfolio", "target": "Hotel Group Spain SA", "type": "HAS_EXPOSURE", "amount_eur_mn": 210},
            {"source": "OurBank Portfolio", "target": "Sovereign Italy", "type": "HAS_EXPOSURE", "amount_eur_bn": 2.4},
            {"source": "AutoMaker AG", "target": "AutoParts GmbH", "type": "IS_CONNECTED_OBLIGOR",
             "detail": "AutoMaker owns 52% of AutoParts — same group CRR Art.4"},
            {"source": "AutoMaker AG", "target": "EV Battery Co", "type": "KEY_SUPPLIER",
             "dependency_pct": 65},
            {"source": "AutoParts GmbH", "target": "Automotive Sector", "type": "BELONGS_TO"},
            {"source": "AutoMaker AG", "target": "Automotive Sector", "type": "BELONGS_TO"},
            {"source": "PropCo Italia Srl", "target": "Real Estate Collateral Pool", "type": "SECURED_BY"},
            {"source": "PropCo Italia Srl", "target": "Sovereign Italy", "type": "CORRELATED_WITH",
             "detail": "Italian RE prices correlated with sovereign risk"},
            {"source": "Hotel Group Spain SA", "target": "Real Estate Collateral Pool", "type": "SECURED_BY"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/credit_concentration_graph.json")

def main():
    parser = argparse.ArgumentParser(description="Credit Concentration Risk Graph")
    parser.add_argument("--sector", "-s", help="Analyze concentration in a sector")
    parser.add_argument("--obligor", "-o", help="Full exposure analysis for obligor")
    parser.add_argument("--query", "-q")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()

    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=3)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/credit_concentration_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)

    if args.obligor:
        r = engine.query(
            f"Provide complete credit risk analysis for {args.obligor}: "
            "connected obligors (CRR Art.4 group), total group exposure, "
            "IFRS 9 staging, collateral quality, and CRR III large exposure limit status.",
            start_entity=args.obligor, system_context=SYSTEM)
        print(f"\n📊 Credit Analysis — {args.obligor}:\n{r.answer}")
    elif args.sector:
        r = engine.query(
            f"Analyze credit concentration risk in the {args.sector} sector: "
            "all connected obligors, total exposure, correlation with other sectors/sovereigns.",
            start_entity=args.sector, system_context=SYSTEM)
        print(f"\n📊 Sector Concentration — {args.sector}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive:
        engine.interactive_session(SYSTEM)
    else:
        r = engine.query("What are the top 3 credit concentration risks in the portfolio? "
                         "Include connected obligor groups and CRR III breach analysis.", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

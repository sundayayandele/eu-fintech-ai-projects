"""
Graph RAG Project 06: MiFID II Instrument & Issuer Knowledge Graph
===================================================================
Financial instruments, issuers, markets, and ratings as a knowledge graph.
Enables queries like: "Show all bonds issued by EU banks rated below BBB
that we hold in our trading book" — impossible with standard text RAG.

Regulations: MiFID II (transaction reporting, product governance),
             MAR (market abuse), SFDR (sustainable finance disclosure).
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a MiFID II instrument compliance specialist.
Map financial instruments to their issuers, markets, ratings, and regulatory classifications.
Apply: MiFID II Annex I (financial instruments in scope), SFDR (Article 6/8/9 fund classification),
MAR Article 7 (inside information), ISIN/LEI identification requirements."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "BNP Paribas 5Y Bond", "type": "Instrument", "isin": "FR0014001X45",
             "instrument_type": "Bond", "maturity": "2029", "coupon_pct": 3.75},
            {"name": "BNP Paribas", "type": "Issuer", "country": "FR", "rating_sp": "A+",
             "lei": "R0MUWSFPU8MPRO8K5P83"},
            {"name": "Euronext Paris", "type": "Market", "country": "FR", "mic": "XPAR"},
            {"name": "S&P Global Ratings", "type": "RatingAgency"},
            {"name": "Green Bond EU Taxonomy Fund", "type": "Fund", "sfdr_article": 9,
             "country": "LU", "domicile": "Luxembourg"},
            {"name": "AutoMaker AG 3Y Note", "type": "Instrument", "isin": "DE000A1X2345",
             "instrument_type": "Bond", "sector": "Automotive", "high_risk": True},
            {"name": "DAX 40 Index Future", "type": "Instrument", "instrument_type": "Derivative",
             "underlying": "DAX40", "venue": "Eurex"},
            {"name": "Eurex", "type": "Market", "country": "DE", "mic": "XEUR", "ccp_cleared": True},
            {"name": "EuroCCP", "type": "CentralCounterparty", "country": "NL"},
        ],
        "relationships": [
            {"source": "BNP Paribas 5Y Bond", "target": "BNP Paribas", "type": "ISSUED_BY"},
            {"source": "BNP Paribas 5Y Bond", "target": "Euronext Paris", "type": "TRADED_ON"},
            {"source": "BNP Paribas", "target": "S&P Global Ratings", "type": "RATED_BY", "rating": "A+"},
            {"source": "Green Bond EU Taxonomy Fund", "target": "BNP Paribas 5Y Bond", "type": "HOLDS"},
            {"source": "DAX 40 Index Future", "target": "Eurex", "type": "TRADED_ON"},
            {"source": "DAX 40 Index Future", "target": "EuroCCP", "type": "CLEARED_BY"},
            {"source": "AutoMaker AG 3Y Note", "target": "Euronext Paris", "type": "TRADED_ON"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/instrument_graph.json")

def main():
    parser = argparse.ArgumentParser(description="MiFID II Instrument Knowledge Graph")
    parser.add_argument("--query", "-q"); parser.add_argument("--instrument", "-n")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()
    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=3)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/instrument_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)
    if args.instrument:
        r = engine.query(f"Full MiFID II analysis for instrument {args.instrument}: issuer details, market traded, rating, MiFID II classification, SFDR sustainability classification.", start_entity=args.instrument, system_context=SYSTEM)
        print(f"\n📊 Instrument Analysis:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive: engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Which instruments in our portfolio are issued by sub-investment-grade issuers and what are the MiFID II product governance implications?", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

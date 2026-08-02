"""
Graph RAG Project 10: Loan Portfolio Collateral Network Graph
=============================================================
Maps borrowers, loans, collateral assets, guarantors, and co-borrowers
as a knowledge graph. Enables complex queries like:
"Show all loans connected to the same collateral pool — what is the total
exposure at risk if that collateral value drops 20%?"

EBA LOM Guidelines, IFRS 9 impairment, CRR III credit risk mitigation (CRM)
all require understanding COLLATERAL NETWORKS that standard RAG cannot model.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a credit portfolio manager analysing loan-collateral networks.
Apply EBA Guidelines on Loan Origination and Monitoring (EBA/GL/2020/06),
IFRS 9 ECL staging criteria, and CRR III credit risk mitigation (CRM) rules.
When analysing collateral: check LTV ratios, revaluation requirements,
legal enforceability, and concentration of the same collateral across multiple loans."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "Müller GmbH Loan", "type": "Loan", "amount_eur_mn": 4.5,
             "ifrs9_stage": 2, "origination": "2022-03", "maturity": "2027-03"},
            {"name": "Schmidt AG Loan", "type": "Loan", "amount_eur_mn": 2.8,
             "ifrs9_stage": 1},
            {"name": "Müller GmbH", "type": "Borrower", "sector": "Manufacturing",
             "country": "DE", "revenue_eur_mn": 28},
            {"name": "Schmidt AG", "type": "Borrower", "sector": "Manufacturing",
             "country": "DE"},
            {"name": "Industrial Property Frankfurt", "type": "Collateral",
             "type_detail": "Commercial Real Estate", "value_eur_mn": 6.2,
             "ltv_pct": 72, "last_valuation": "2024-06"},
            {"name": "Schmidt AG Guarantee", "type": "Guarantee",
             "guarantor": "Schmidt AG", "amount_eur_mn": 2.8},
            {"name": "Müller GmbH Director Guarantee", "type": "PersonalGuarantee",
             "guarantor": "Hans Müller", "amount_eur_mn": 1.0},
            {"name": "Hans Müller", "type": "Person", "role": "Director/Guarantor"},
        ],
        "relationships": [
            {"source": "Müller GmbH", "target": "Müller GmbH Loan", "type": "IS_BORROWER_OF"},
            {"source": "Schmidt AG", "target": "Schmidt AG Loan", "type": "IS_BORROWER_OF"},
            {"source": "Müller GmbH Loan", "target": "Industrial Property Frankfurt", "type": "SECURED_BY", "ltv_at_orig_pct": 65},
            {"source": "Schmidt AG Loan", "target": "Industrial Property Frankfurt", "type": "SECURED_BY", "rank": "Second charge"},
            {"source": "Schmidt AG Loan", "target": "Schmidt AG Guarantee", "type": "SUPPORTED_BY"},
            {"source": "Müller GmbH Loan", "target": "Müller GmbH Director Guarantee", "type": "SUPPORTED_BY"},
            {"source": "Hans Müller", "target": "Müller GmbH Director Guarantee", "type": "PROVIDED_BY"},
            {"source": "Müller GmbH", "target": "Schmidt AG", "type": "KEY_CUSTOMER_OF",
             "revenue_dependency_pct": 35},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/loan_collateral_graph.json")

def main():
    parser = argparse.ArgumentParser(description="Loan Collateral Network Graph")
    parser.add_argument("--collateral", "-c", metavar="ASSET", help="Analyse collateral exposure")
    parser.add_argument("--borrower", "-b", metavar="BORROWER")
    parser.add_argument("--query", "-q"); parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"]); parser.add_argument("--model")
    args = parser.parse_args()
    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=3)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/loan_collateral_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)
    if args.collateral:
        r = engine.query(f"What is the total exposure secured by {args.collateral}? Who are the borrowers? What is the combined LTV? What happens if value drops 20%? Which loans would move to IFRS 9 Stage 2/3?", start_entity=args.collateral, system_context=SYSTEM)
        print(f"\n📊 Collateral Analysis — {args.collateral}:\n{r.answer}")
    elif args.borrower:
        r = engine.query(f"Full credit profile for {args.borrower}: all loans, collateral pledged, guarantees given/received, connected borrowers, IFRS 9 staging.", start_entity=args.borrower, system_context=SYSTEM)
        print(f"\n📊 Borrower Analysis — {args.borrower}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive: engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Identify all collateral concentration risks: which assets secure multiple loans? What are the combined LTVs and CRR III CRM eligibility?", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

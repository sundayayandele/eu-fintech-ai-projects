"""
Graph RAG Project 09: Banking Group Legal Entity Structure Graph
================================================================
Maps the legal entity structure of a banking group for regulatory reporting,
resolution planning (BRRD), and CRR III prudential consolidation.

Answers: "Which legal entities must be included in our CRR III consolidated
return?" — a complex question requiring multi-hop traversal of SUBSIDIARY_OF,
REGULATED_BY, and OWNERSHIP relationships.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a regulatory reporting expert for a banking group.
Navigate the legal entity structure to determine: CRR III consolidation scope,
BRRD resolution group, MiFID II licensing requirements, and DORA entity scope.
Always reference: CRR Article 6 (individual basis), Article 11 (consolidation),
BRRD Article 5 (resolution planning), CRD Article 21b (intermediate holding company)."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "Group TopCo SA", "type": "HoldingCompany", "country": "LU", "listed": True},
            {"name": "Bank Subsidiary DE", "type": "CreditInstitution", "country": "DE", "regulator": "BaFin/ECB"},
            {"name": "Bank Subsidiary FR", "type": "CreditInstitution", "country": "FR", "regulator": "ACPR/ECB"},
            {"name": "Investment Firm UK", "type": "InvestmentFirm", "country": "GB", "regulator": "FCA"},
            {"name": "Asset Manager LU", "type": "AIFM", "country": "LU", "regulator": "CSSF"},
            {"name": "Insurance Co IE", "type": "InsuranceUndertaking", "country": "IE", "regulator": "CBI"},
            {"name": "FinTech Entity PL", "type": "PaymentInstitution", "country": "PL", "regulator": "KNF"},
            {"name": "SPV Securitisation", "type": "SPV", "country": "IE", "off_balance_sheet": True},
            {"name": "ECB SSM", "type": "Regulator", "scope": "Significant Institutions"},
            {"name": "SRB", "type": "ResolutionAuthority", "scope": "Banking Union"},
        ],
        "relationships": [
            {"source": "Group TopCo SA", "target": "Bank Subsidiary DE", "type": "IS_PARENT_OF", "ownership_pct": 100},
            {"source": "Group TopCo SA", "target": "Bank Subsidiary FR", "type": "IS_PARENT_OF", "ownership_pct": 100},
            {"source": "Group TopCo SA", "target": "Investment Firm UK", "type": "IS_PARENT_OF", "ownership_pct": 75},
            {"source": "Group TopCo SA", "target": "Asset Manager LU", "type": "IS_PARENT_OF", "ownership_pct": 100},
            {"source": "Bank Subsidiary DE", "target": "Insurance Co IE", "type": "IS_PARENT_OF", "ownership_pct": 60},
            {"source": "Bank Subsidiary DE", "target": "FinTech Entity PL", "type": "IS_PARENT_OF", "ownership_pct": 100},
            {"source": "Bank Subsidiary DE", "target": "SPV Securitisation", "type": "SPONSOR_OF"},
            {"source": "Bank Subsidiary DE", "target": "ECB SSM", "type": "REGULATED_BY"},
            {"source": "Bank Subsidiary FR", "target": "ECB SSM", "type": "REGULATED_BY"},
            {"source": "Bank Subsidiary DE", "target": "SRB", "type": "IN_RESOLUTION_SCOPE"},
            {"source": "Bank Subsidiary FR", "target": "SRB", "type": "IN_RESOLUTION_SCOPE"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/group_structure_graph.json")

def main():
    parser = argparse.ArgumentParser(description="Banking Group Structure Graph")
    parser.add_argument("--consolidation", action="store_true", help="CRR III consolidation scope")
    parser.add_argument("--entity", "-e", help="Analysis for specific legal entity")
    parser.add_argument("--query", "-q"); parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"]); parser.add_argument("--model")
    args = parser.parse_args()
    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=4)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/group_structure_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)
    if args.consolidation:
        r = engine.query("Which entities must be included in the CRR III prudential consolidation? Which are exempt? What is the BRRD resolution group scope?", start_entity="Group TopCo SA", system_context=SYSTEM)
        print(f"\n📊 CRR III Consolidation Scope:\n{r.answer}")
    elif args.entity:
        r = engine.query(f"What are the regulatory obligations for {args.entity}: which regulators, prudential consolidation status, DORA scope, resolution authority?", start_entity=args.entity, system_context=SYSTEM)
        print(f"\n📋 Entity Analysis — {args.entity}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive: engine.interactive_session(SYSTEM)
    else:
        r = engine.query("Map the full banking group structure and identify all entities in ECB SSM supervision scope.", start_entity="Group TopCo SA", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

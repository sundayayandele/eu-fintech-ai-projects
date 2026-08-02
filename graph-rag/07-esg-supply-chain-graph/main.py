"""
Graph RAG Project 07: ESG Corporate Supply Chain Graph
=======================================================
Maps corporate sustainability relationships: parent/subsidiary/supplier
chains for CSRD Scope 3 emissions reporting and EU Taxonomy alignment.
Graph traversal reveals indirect emissions and ESG risks hidden in supply chains.

CSRD double materiality + SFDR PAI indicators require supply chain traversal
to assess both financial materiality and impact materiality of ESG factors.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a CSRD/ESG reporting specialist for EU financial institutions.
Navigate the corporate supply chain graph to identify Scope 3 emissions,
EU Taxonomy alignment, SFDR Principal Adverse Impact (PAI) indicators,
and double materiality assessment requirements.

Key frameworks: CSRD/ESRS (mandatory from 2025), EU Taxonomy Regulation,
SFDR Level 2 (18 mandatory PAI indicators), EBA Pillar 3 ESG disclosure."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "OurBank SA", "type": "FinancialInstitution", "scope1_tco2e": 1200, "scope2_tco2e": 8400},
            {"name": "AutoMaker AG", "type": "Corporate", "sector": "Automotive",
             "scope1_tco2e": 450000, "eu_taxonomy_aligned_pct": 28, "csrd_required": True},
            {"name": "Steel Supplier GmbH", "type": "Supplier", "sector": "Metals",
             "scope1_tco2e": 890000, "fossil_fuel_exposure": True},
            {"name": "Battery Minerals Corp", "type": "Supplier", "sector": "Mining",
             "country": "Zambia", "environmental_controversy": True, "high_risk": True},
            {"name": "Green Energy SA", "type": "Corporate", "sector": "Renewables",
             "eu_taxonomy_aligned_pct": 95, "green_bond_issuer": True},
            {"name": "EU Taxonomy Green Activity", "type": "TaxonomyCategory",
             "criteria": "Substantial contribution to climate change mitigation"},
        ],
        "relationships": [
            {"source": "OurBank SA", "target": "AutoMaker AG", "type": "FINANCED_COMPANY",
             "exposure_eur_mn": 450, "waci_contribution": "High"},
            {"source": "OurBank SA", "target": "Green Energy SA", "type": "FINANCED_COMPANY",
             "exposure_eur_mn": 180, "green_bond": True},
            {"source": "AutoMaker AG", "target": "Steel Supplier GmbH", "type": "SUPPLIES_FROM",
             "spend_eur_mn_pa": 2400, "scope3_category": "Category 1 - Purchased goods"},
            {"source": "Steel Supplier GmbH", "target": "Battery Minerals Corp", "type": "SUPPLIES_FROM",
             "scope3_category": "Category 1"},
            {"source": "Green Energy SA", "target": "EU Taxonomy Green Activity", "type": "ALIGNED_WITH",
             "dnsh_compliant": True},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/esg_graph.json")

def main():
    parser = argparse.ArgumentParser(description="ESG Supply Chain Graph")
    parser.add_argument("--scope3", metavar="COMPANY", help="Trace Scope 3 emissions")
    parser.add_argument("--taxonomy", metavar="COMPANY", help="EU Taxonomy alignment check")
    parser.add_argument("--query", "-q"); parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"]); parser.add_argument("--model")
    args = parser.parse_args()
    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=4)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/esg_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)
    if args.scope3:
        r = engine.query(f"Trace all Scope 3 emissions linked to {args.scope3} through the supply chain. Calculate financed emissions per PCAF methodology. Flag any PAI indicators triggered.", start_entity=args.scope3, system_context=SYSTEM)
        print(f"\n🌱 Scope 3 Analysis — {args.scope3}:\n{r.answer}")
    elif args.taxonomy:
        r = engine.query(f"Assess EU Taxonomy alignment for {args.taxonomy}: which activities qualify, DNSH compliance, minimum social safeguards.", start_entity=args.taxonomy, system_context=SYSTEM)
        print(f"\n🌿 EU Taxonomy — {args.taxonomy}:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive: engine.interactive_session(SYSTEM)
    else:
        r = engine.query("What are the top ESG/climate risks in our financed portfolio? Map supply chain exposure to fossil fuels and calculate financed emissions.", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

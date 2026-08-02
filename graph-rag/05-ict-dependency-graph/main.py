"""
Graph RAG Project 05: DORA ICT Third-Party Dependency Graph
=============================================================
Maps ICT vendor relationships, sub-contractor chains, and technology
dependencies for DORA compliance. Identifies concentration risk and
single points of failure in the ICT supply chain.

DORA Articles 28-33 require: register of ICT providers, concentration
risk assessment, exit strategy documentation. Graph traversal reveals
hidden sub-contractor dependencies that violate DORA Article 30 provisions.
"""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

SYSTEM = """You are a DORA ICT risk specialist analysing third-party provider dependencies.
DORA Articles 28-33 require mapping all ICT vendors, identifying critical providers,
assessing concentration risk, and ensuring contractual compliance.

A provider is CRITICAL if its unavailability would impair critical functions.
CONCENTRATION RISK exists if >40% of critical functions depend on one provider.
Flag any sub-contractor chains that go undisclosed (DORA Art.30 violation).
Note which providers are designated CTPPs (Critical Third-Party Providers) by ESAs."""

def build_graph(engine):
    data = {
        "entities": [
            {"name": "OurBank SA", "type": "FinancialEntity", "dora_scope": True},
            {"name": "AWS Europe", "type": "ICTProvider", "service": "Cloud Infrastructure",
             "critical": True, "ctpp_candidate": True, "country": "IE"},
            {"name": "Microsoft Azure", "type": "ICTProvider", "service": "Cloud & SaaS",
             "critical": True, "ctpp_candidate": True},
            {"name": "Temenos Core Banking", "type": "ICTProvider", "service": "Core Banking System",
             "critical": True},
            {"name": "SWIFT", "type": "ICTProvider", "service": "Payment Messaging",
             "critical": True, "ctpp": True},
            {"name": "Equinix Data Centre", "type": "ICTProvider", "service": "Colocation",
             "critical": True},
            {"name": "IBM Security", "type": "ICTProvider", "service": "Cybersecurity SOC"},
            {"name": "Subcontractor Telecom SA", "type": "SubContractor", "service": "Network",
             "undisclosed": True, "high_risk": True},
            {"name": "CloudFlare CDN", "type": "ICTProvider", "service": "CDN & DDoS protection"},
            {"name": "SAP Finance", "type": "ICTProvider", "service": "Finance ERP", "critical": True},
            {"name": "Core Banking Function", "type": "CriticalFunction", "rto_hours": 2},
            {"name": "Payment Processing", "type": "CriticalFunction", "rto_hours": 1},
        ],
        "relationships": [
            {"source": "OurBank SA", "target": "AWS Europe", "type": "USES_ICT_SERVICE",
             "contract": "Yes", "exit_strategy": "Incomplete", "critical": True, "spend_eur_mn_pa": 4.2},
            {"source": "OurBank SA", "target": "Microsoft Azure", "type": "USES_ICT_SERVICE",
             "contract": "Yes", "critical": True, "spend_eur_mn_pa": 2.8},
            {"source": "OurBank SA", "target": "Temenos Core Banking", "type": "USES_ICT_SERVICE",
             "critical": True, "single_point_of_failure": True, "spend_eur_mn_pa": 1.5},
            {"source": "OurBank SA", "target": "SWIFT", "type": "USES_ICT_SERVICE",
             "critical": True, "contract": "Yes"},
            {"source": "OurBank SA", "target": "Equinix Data Centre", "type": "USES_ICT_SERVICE",
             "critical": True, "concentration_risk": True},
            {"source": "OurBank SA", "target": "IBM Security", "type": "USES_ICT_SERVICE"},
            {"source": "OurBank SA", "target": "SAP Finance", "type": "USES_ICT_SERVICE", "critical": True},
            {"source": "AWS Europe", "target": "Subcontractor Telecom SA", "type": "SUBCONTRACTS_TO",
             "disclosed_to_bank": False},
            {"source": "Equinix Data Centre", "target": "AWS Europe", "type": "INFRASTRUCTURE_FOR",
             "concentration": True},
            {"source": "AWS Europe", "target": "Core Banking Function", "type": "SUPPORTS"},
            {"source": "Temenos Core Banking", "target": "Core Banking Function", "type": "SUPPORTS"},
            {"source": "SWIFT", "target": "Payment Processing", "type": "SUPPORTS"},
            {"source": "AWS Europe", "target": "Payment Processing", "type": "SUPPORTS"},
        ]
    }
    engine.build_graph_from_dict(data)
    engine.graph.save_to_json("./graph_output/ict_dependency_graph.json")

def main():
    parser = argparse.ArgumentParser(description="DORA ICT Dependency Graph")
    parser.add_argument("--provider", "-p", help="Analyse specific ICT provider dependency")
    parser.add_argument("--concentration", "-c", action="store_true", help="Concentration risk analysis")
    parser.add_argument("--register", "-r", action="store_true", help="Generate DORA Art.28 provider register")
    parser.add_argument("--query", "-q")
    parser.add_argument("--interactive", "-i", action="store_true")
    parser.add_argument("--llm", default="openai", choices=["openai","anthropic","ollama"])
    parser.add_argument("--model")
    args = parser.parse_args()

    models = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=args.llm, model=args.model or models[args.llm], max_hops=4)
    engine = GraphRAGEngine(config)
    gf = "./graph_output/ict_dependency_graph.json"
    if Path(gf).exists(): engine.build_graph_from_json(gf)
    else: build_graph(engine)

    if args.provider:
        r = engine.query(
            f"Analyse our dependency on {args.provider}: critical functions supported, "
            "sub-contractors (disclosed and undisclosed), concentration risk, "
            "DORA Article 30 contractual compliance gaps, exit strategy completeness.",
            start_entity=args.provider, system_context=SYSTEM)
        print(f"\n📊 ICT Dependency — {args.provider}:\n{r.answer}")
    elif args.concentration:
        r = engine.query(
            "Identify ICT provider concentration risks: which providers support multiple critical functions? "
            "Any single points of failure? Which sub-contractor chains were undisclosed (DORA Art.30 breach)?",
            system_context=SYSTEM)
        print(f"\n⚠️ Concentration Risk Analysis:\n{r.answer}")
    elif args.register:
        r = engine.query(
            "Generate a DORA Article 28 ICT Third-Party Register summary: "
            "list all providers, their criticality, services, sub-contractors, "
            "and contract compliance status.",
            system_context=SYSTEM)
        print(f"\n📋 DORA Art.28 ICT Register:\n{r.answer}")
    elif args.query:
        r = engine.query(args.query, system_context=SYSTEM); print(f"\n{r.answer}")
    elif args.interactive:
        engine.interactive_session(SYSTEM)
    else:
        r = engine.query("What are the top DORA ICT concentration risks and undisclosed sub-contractor chains?", system_context=SYSTEM)
        print(r.answer)

if __name__ == "__main__":
    main()

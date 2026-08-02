"""
shared/utils/graph_rag_engine.py
=================================
Graph RAG Engine for EU Financial Institutions.

WHAT IS GRAPH RAG?
------------------
Standard RAG retrieves isolated text chunks by vector similarity.
Graph RAG models your domain as a KNOWLEDGE GRAPH of entities (nodes)
and relationships (edges), then traverses that graph to retrieve
CONNECTED context — revealing hidden links standard RAG misses.

Example (Standard RAG):
  Q: "Is Customer A connected to any sanctioned entities?"
  A: Searches for similar text → may miss indirect connections

Example (Graph RAG):
  Q: "Is Customer A connected to any sanctioned entities?"
  A: Traverses graph:
     Customer A → OWNS → Shell Co X → CONTROLLED_BY → Person Z → ON_SANCTION_LIST ✓

ARCHITECTURE:
  Documents/Data
       ↓ Entity Extraction (LLM or rules-based)
  Knowledge Graph (NetworkX / Neo4j)
       ↓ Graph Traversal + Vector Search
  Enriched Context
       ↓ LLM Generation
  Answer with relationship path

BACKENDS:
  - NetworkX (built-in, pure Python): best for beginners, no extra DB
  - Neo4j (optional, production): enterprise-grade graph DB

USAGE:
    from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

    # Build graph from data
    engine = GraphRAGEngine(GraphRAGConfig(llm_provider="openai"))
    engine.build_graph_from_json("./data/sample_data/entities.json")

    # Query with graph traversal
    result = engine.query(
        question="How is Customer A connected to sanctioned entities?",
        start_entity="Customer A",
        max_hops=3
    )
    print(result.answer)
    print(result.relationship_path)  # Shows the traversal path!
"""

import os
import json
import logging
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


# ============================================================
# CONFIGURATION
# ============================================================

@dataclass
class GraphRAGConfig:
    """Configuration for the Graph RAG engine."""
    # LLM settings
    llm_provider: str = "openai"         # "openai" | "anthropic" | "ollama"
    model: str = "gpt-4o"
    temperature: float = 0.1
    max_tokens: int = 3000
    ollama_url: str = "http://localhost:11434"

    # Graph settings
    graph_backend: str = "networkx"      # "networkx" | "neo4j"
    max_hops: int = 3                    # Max graph traversal depth
    max_context_nodes: int = 20         # Max nodes to include in context

    # Neo4j settings (only if graph_backend == "neo4j")
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"

    # Embedding for hybrid search
    embedding_provider: str = "openai"
    embedding_model: str = "text-embedding-3-small"

    # Storage
    graph_file: str = "./graph_output/knowledge_graph.json"


# ============================================================
# RESULT DATACLASS
# ============================================================

@dataclass
class GraphRAGResult:
    """Result from a Graph RAG query."""
    answer: str
    query: str
    model_used: str
    # Graph-specific fields (the key advantage over standard RAG):
    entities_found: List[str] = field(default_factory=list)
    relationship_path: List[Dict] = field(default_factory=list)
    subgraph_context: str = ""
    hops_traversed: int = 0
    total_nodes_in_graph: int = 0
    risk_score: Optional[float] = None


# ============================================================
# KNOWLEDGE GRAPH (NetworkX Backend)
# ============================================================

class FinancialKnowledgeGraph:
    """
    NetworkX-based knowledge graph for financial entities.

    Node types: Bank, Company, Person, Account, Regulation,
                RiskFactor, Instrument, Jurisdiction, ICTProvider
    Edge types: OWNS, CONTROLS, HAS_ACCOUNT, TRANSACTS_WITH,
                REGULATED_BY, CONNECTED_TO, EXPOSED_TO,
                PROVIDES_SERVICE_TO, SANCTIONED, IS_PEP
    """

    def __init__(self):
        try:
            import networkx as nx
            self.G = nx.MultiDiGraph()  # Directed multigraph (multiple edges between nodes)
            self.nx = nx
        except ImportError:
            raise ImportError("NetworkX required: pip install networkx")
        self._node_registry: Dict[str, Dict] = {}  # entity_name -> attributes

    # ---- Graph Building ----

    def add_entity(self, name: str, entity_type: str, **attributes) -> str:
        """Add a node (entity) to the graph."""
        node_id = self._normalize_id(name)
        self.G.add_node(node_id, name=name, type=entity_type, **attributes)
        self._node_registry[name.lower()] = {"id": node_id, "type": entity_type, **attributes}
        return node_id

    def add_relationship(self, source: str, target: str, relationship: str, **attributes):
        """Add an edge (relationship) between two entities."""
        src_id = self._normalize_id(source)
        tgt_id = self._normalize_id(target)
        # Auto-add nodes if they don't exist
        if src_id not in self.G:
            self.G.add_node(src_id, name=source, type="Unknown")
        if tgt_id not in self.G:
            self.G.add_node(tgt_id, name=target, type="Unknown")
        self.G.add_edge(src_id, tgt_id, relationship=relationship, **attributes)
        logger.debug(f"Edge: {source} --[{relationship}]--> {target}")

    def _normalize_id(self, name: str) -> str:
        """Create a safe node ID from entity name."""
        return name.strip().lower().replace(" ", "_").replace("-", "_")

    def load_from_json(self, filepath: str):
        """
        Load graph from a JSON file.

        Expected format:
        {
          "entities": [
            {"name": "Acme Bank", "type": "Bank", "country": "DE", "assets_eur_bn": 150},
            {"name": "Shell Corp X", "type": "Company", "jurisdiction": "BVI", "risk": "High"}
          ],
          "relationships": [
            {"source": "Acme Bank", "target": "Shell Corp X", "type": "HAS_EXPOSURE",
             "amount_eur_mn": 45, "collateral": "None"},
            {"source": "Shell Corp X", "target": "Person Z", "type": "OWNED_BY", "share_pct": 100}
          ]
        }
        """
        path = Path(filepath)
        if not path.exists():
            logger.error(f"Graph data file not found: {filepath}")
            return

        data = json.loads(path.read_text(encoding="utf-8"))

        # Load entities
        for entity in data.get("entities", []):
            name = entity.pop("name")
            etype = entity.pop("type", "Unknown")
            self.add_entity(name, etype, **entity)

        # Load relationships
        for rel in data.get("relationships", []):
            src = rel["source"]
            tgt = rel["target"]
            rtype = rel.get("type", "CONNECTED_TO")
            attrs = {k: v for k, v in rel.items() if k not in {"source","target","type"}}
            self.add_relationship(src, tgt, rtype, **attrs)

        logger.info(f"✅ Graph loaded: {self.G.number_of_nodes()} nodes, "
                    f"{self.G.number_of_edges()} edges from {filepath}")

    def load_from_dict(self, data: Dict):
        """Load graph directly from a Python dictionary."""
        for entity in data.get("entities", []):
            name = entity.get("name", "Unknown")
            etype = entity.get("type", "Unknown")
            attrs = {k: v for k, v in entity.items() if k not in {"name","type"}}
            self.add_entity(name, etype, **attrs)
        for rel in data.get("relationships", []):
            attrs = {k: v for k, v in rel.items() if k not in {"source","target","type"}}
            self.add_relationship(rel["source"], rel["target"], rel.get("type","CONNECTED_TO"), **attrs)
        logger.info(f"Graph built: {self.G.number_of_nodes()} nodes, {self.G.number_of_edges()} edges")

    def save_to_json(self, filepath: str):
        """Save graph to JSON file."""
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        entities = [{"name": d["name"], "type": d.get("type","?"), **{k:v for k,v in d.items() if k not in {"name","type"}}}
                    for n, d in self.G.nodes(data=True)]
        relationships = [{"source": self.G.nodes[u].get("name",u), "target": self.G.nodes[v].get("name",v),
                         "type": d.get("relationship","CONNECTED_TO"), **{k:vv for k,vv in d.items() if k != "relationship"}}
                        for u,v,d in self.G.edges(data=True)]
        Path(filepath).write_text(json.dumps({"entities": entities, "relationships": relationships}, indent=2))
        logger.info(f"Graph saved to {filepath}")

    # ---- Graph Traversal (the magic of Graph RAG) ----

    def find_entity(self, name: str) -> Optional[str]:
        """Find a node by name (case-insensitive partial match)."""
        name_lower = name.lower()
        # Exact match first
        node_id = self._normalize_id(name)
        if node_id in self.G:
            return node_id
        # Partial match
        for nid, data in self.G.nodes(data=True):
            if name_lower in data.get("name", "").lower():
                return nid
        return None

    def traverse_from_entity(self, entity_name: str, max_hops: int = 3,
                              filter_types: Optional[List[str]] = None) -> List[Dict]:
        """
        Traverse the graph from a starting entity and return all connected nodes
        within max_hops. This is the CORE of Graph RAG retrieval.

        Returns list of dicts with: node info + relationship path + hop count
        """
        start_id = self.find_entity(entity_name)
        if not start_id:
            logger.warning(f"Entity '{entity_name}' not found in graph")
            return []

        visited: Set[str] = {start_id}
        results = []
        queue = [(start_id, [], 0)]  # (node_id, path_so_far, hop_count)

        while queue:
            current, path, hops = queue.pop(0)
            if hops > max_hops:
                continue

            node_data = dict(self.G.nodes[current])

            # Apply type filter if specified
            if filter_types and node_data.get("type") not in filter_types:
                if hops > 0:  # Still traverse through, just don't add to results
                    pass
                else:
                    pass

            results.append({
                "node_id": current,
                "name": node_data.get("name", current),
                "type": node_data.get("type", "Unknown"),
                "attributes": node_data,
                "path": path,
                "hops": hops,
                "risk_flags": [k for k, v in node_data.items()
                               if k.lower() in {"sanctioned","pep","high_risk","alert"} and v]
            })

            # Traverse outgoing edges
            for neighbor in self.G.successors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    edges = self.G[current][neighbor]
                    for eid, edge_data in edges.items():
                        rel = edge_data.get("relationship", "CONNECTED_TO")
                        new_path = path + [{"from": node_data.get("name",current),
                                            "relationship": rel,
                                            "to": self.G.nodes[neighbor].get("name",neighbor),
                                            "attributes": {k:v for k,v in edge_data.items() if k!="relationship"}}]
                        queue.append((neighbor, new_path, hops + 1))
                        break  # One path per neighbor

            # Also traverse incoming edges (bidirectional context)
            if hops < max_hops:
                for pred in self.G.predecessors(current):
                    if pred not in visited:
                        visited.add(pred)
                        edges = self.G[pred][current]
                        for eid, edge_data in edges.items():
                            rel = edge_data.get("relationship", "CONNECTED_TO")
                            new_path = path + [{"from": self.G.nodes[pred].get("name",pred),
                                                "relationship": rel,
                                                "to": node_data.get("name",current),
                                                "attributes": {k:v for k,v in edge_data.items() if k!="relationship"}}]
                            queue.append((pred, new_path, hops + 1))
                            break

        return results

    def find_shortest_path(self, source: str, target: str) -> Optional[List]:
        """Find the shortest relationship path between two entities."""
        src_id = self.find_entity(source)
        tgt_id = self.find_entity(target)
        if not src_id or not tgt_id:
            return None
        try:
            path = self.nx.shortest_path(self.G.to_undirected(), src_id, tgt_id)
            path_with_data = []
            for i in range(len(path) - 1):
                u, v = path[i], path[i+1]
                edge_data = dict(list(self.G[u][v].values())[0]) if self.G.has_edge(u,v) else {}
                path_with_data.append({
                    "from": self.G.nodes[u].get("name", u),
                    "relationship": edge_data.get("relationship", "CONNECTED_TO"),
                    "to": self.G.nodes[v].get("name", v),
                    "edge_data": edge_data
                })
            return path_with_data
        except self.nx.NetworkXNoPath:
            return None

    def get_nodes_by_type(self, node_type: str) -> List[Dict]:
        """Get all nodes of a specific type."""
        return [{"id": nid, **data}
                for nid, data in self.G.nodes(data=True)
                if data.get("type") == node_type]

    def get_risk_entities(self) -> List[Dict]:
        """Get all entities flagged as high-risk, sanctioned, or PEP."""
        risk_keys = {"sanctioned", "pep", "high_risk", "alert", "flagged"}
        results = []
        for nid, data in self.G.nodes(data=True):
            risk_flags = [k for k in risk_keys if data.get(k)]
            if risk_flags:
                results.append({"name": data.get("name", nid), "type": data.get("type","?"),
                                 "risk_flags": risk_flags, **data})
        return results

    def compute_centrality(self) -> Dict[str, float]:
        """Compute node centrality scores (higher = more connected = more systemic risk)."""
        try:
            scores = self.nx.degree_centrality(self.G)
            named = {}
            for nid, score in scores.items():
                name = self.G.nodes[nid].get("name", nid)
                named[name] = round(score, 4)
            return dict(sorted(named.items(), key=lambda x: x[1], reverse=True))
        except Exception:
            return {}

    def to_context_string(self, nodes: List[Dict], max_nodes: int = 20) -> str:
        """Convert traversed nodes to a text context string for the LLM."""
        if not nodes:
            return "No connected entities found in the knowledge graph."

        context_parts = [f"KNOWLEDGE GRAPH CONTEXT\n{'='*60}"]
        context_parts.append(f"Graph contains {self.G.number_of_nodes()} entities and "
                              f"{self.G.number_of_edges()} relationships total.\n")
        context_parts.append(f"Retrieved {min(len(nodes), max_nodes)} connected entities:\n")

        for i, node in enumerate(nodes[:max_nodes]):
            attrs = {k: v for k, v in node.get("attributes", {}).items()
                     if k not in {"name","type"} and not k.startswith("_")}
            attr_str = " | ".join(f"{k}: {v}" for k, v in attrs.items()) if attrs else ""

            context_parts.append(
                f"[Entity {i+1}] {node['name']} (Type: {node['type']}) "
                f"[Hops from start: {node['hops']}]{' | ' + attr_str if attr_str else ''}"
            )

            # Show relationship path
            if node.get("path"):
                last_hop = node["path"][-1]
                context_parts.append(
                    f"  → Path: {last_hop['from']} --[{last_hop['relationship']}]--> {last_hop['to']}"
                )

            # Highlight risk flags
            if node.get("risk_flags"):
                context_parts.append(f"  ⚠️ RISK FLAGS: {', '.join(node['risk_flags'])}")

        return "\n".join(context_parts)

    def stats(self) -> Dict:
        """Return graph statistics."""
        try:
            types = {}
            for _, data in self.G.nodes(data=True):
                t = data.get("type", "Unknown")
                types[t] = types.get(t, 0) + 1
            return {
                "nodes": self.G.number_of_nodes(),
                "edges": self.G.number_of_edges(),
                "node_types": types,
                "is_connected": self.nx.is_weakly_connected(self.G) if self.G.number_of_nodes() > 0 else False
            }
        except Exception:
            return {"nodes": self.G.number_of_nodes(), "edges": self.G.number_of_edges()}


# ============================================================
# GRAPH RAG ENGINE (main class)
# ============================================================

class GraphRAGEngine:
    """
    Main Graph RAG Engine.

    Combines:
    1. Knowledge Graph traversal (via NetworkX or Neo4j)
    2. LLM generation (via OpenAI, Anthropic, or Ollama)
    3. Optional vector search for hybrid retrieval

    Usage:
        engine = GraphRAGEngine(GraphRAGConfig(llm_provider="openai"))
        engine.build_graph_from_json("./data/sample_data/graph_data.json")
        result = engine.query(
            question="What is the systemic risk exposure from Counterparty X?",
            start_entity="Counterparty X",
            max_hops=3
        )
        print(result.answer)
        print(result.relationship_path)
    """

    def __init__(self, config: Optional[GraphRAGConfig] = None, **kwargs):
        self.config = config or GraphRAGConfig(**{k: v for k, v in kwargs.items()
                                                   if k in GraphRAGConfig.__dataclass_fields__})
        self.graph = FinancialKnowledgeGraph()

    # ---- Graph Loading ----

    def build_graph_from_json(self, filepath: str):
        """Load graph from a JSON entities/relationships file."""
        self.graph.load_from_json(filepath)
        logger.info(f"Graph stats: {self.graph.stats()}")

    def build_graph_from_dict(self, data: Dict):
        """Build graph from a Python dict."""
        self.graph.load_from_dict(data)

    def build_graph_from_text(self, text: str, entity_types: Optional[List[str]] = None):
        """
        Use LLM to extract entities and relationships from text,
        then build the knowledge graph.

        This implements the Microsoft GraphRAG pattern for automatic
        knowledge graph construction from unstructured documents.
        """
        types_hint = ", ".join(entity_types) if entity_types else \
            "Bank, Company, Person, Account, Regulation, Jurisdiction, RiskFactor"

        system = """You are a knowledge graph extraction expert for financial documents.
Extract all entities and relationships from the provided text and return ONLY valid JSON.
No markdown, no code fences, just raw JSON."""

        prompt = f"""Extract a knowledge graph from this financial text.

Entity types to extract: {types_hint}

Return this exact JSON structure:
{{
  "entities": [
    {{"name": "Entity Name", "type": "EntityType", "key_attribute": "value"}}
  ],
  "relationships": [
    {{"source": "Entity A", "target": "Entity B", "type": "RELATIONSHIP_TYPE", "detail": "optional"}}
  ]
}}

Common relationship types: OWNS, CONTROLS, HAS_EXPOSURE, REGULATED_BY, CONNECTED_TO,
PROVIDES_SERVICE_TO, IS_SUBSIDIARY_OF, TRANSACTS_WITH, SANCTIONED_BY, IS_PEP

TEXT TO ANALYZE:
{text[:8000]}"""

        raw = self._call_llm("You extract knowledge graphs from financial text. Return only JSON.", prompt)

        # Parse the extracted graph
        try:
            # Strip any markdown fences if present
            clean = raw.strip()
            if clean.startswith("```"):
                clean = "\n".join(clean.split("\n")[1:])
            if clean.endswith("```"):
                clean = "\n".join(clean.split("\n")[:-1])
            data = json.loads(clean.strip())
            self.graph.load_from_dict(data)
            logger.info(f"✅ Auto-extracted graph from text: {self.graph.stats()}")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse extracted graph: {e}")
            logger.error(f"Raw output: {raw[:500]}")
            return {}

    # ---- Query ----

    def query(self, question: str, start_entity: Optional[str] = None,
              max_hops: Optional[int] = None, system_context: str = "") -> GraphRAGResult:
        """
        Execute a Graph RAG query.

        1. If start_entity provided: traverse graph from that entity
        2. Build rich context from traversal results
        3. Generate answer using LLM with graph context
        """
        hops = max_hops or self.config.max_hops

        # --- Graph Traversal ---
        traversal_nodes = []
        relationship_path = []

        if start_entity:
            traversal_nodes = self.graph.traverse_from_entity(start_entity, max_hops=hops)
            if traversal_nodes:
                # Collect the most significant relationship paths
                relationship_path = []
                for node in traversal_nodes:
                    if node.get("path"):
                        relationship_path.extend(node["path"])
        else:
            # No start entity — use all risk entities as context
            risk_entities = self.graph.get_risk_entities()
            traversal_nodes = [{"name": e.get("name","?"), "type": e.get("type","?"),
                                 "attributes": e, "path": [], "hops": 0,
                                 "risk_flags": e.get("risk_flags",[])} for e in risk_entities[:self.config.max_context_nodes]]

        # --- Build Context ---
        graph_context = self.graph.to_context_string(traversal_nodes, self.config.max_context_nodes)
        stats = self.graph.stats()

        # Add centrality scores if relevant
        centrality_str = ""
        if "risk" in question.lower() or "systemic" in question.lower():
            centrality = self.graph.compute_centrality()
            top5 = list(centrality.items())[:5]
            centrality_str = "\n\nMost systemically connected entities (by degree centrality):\n"
            centrality_str += "\n".join(f"  {name}: {score}" for name, score in top5)

        # --- Generate Answer ---
        default_system = """You are an expert EU financial risk analyst using Graph RAG.
You have access to a knowledge graph of financial entities and their relationships.
Unlike standard RAG (which retrieves isolated text chunks), Graph RAG provides you with
CONNECTED context — showing how entities relate to each other across multiple hops.

When answering:
1. Explicitly reference the relationship paths shown in the context
2. Highlight any risk flags (sanctions, PEP status, high-risk jurisdictions)
3. Quantify exposure amounts when available
4. Note the 'degrees of separation' between entities
5. Cite which regulation applies to each risk identified
6. Be specific about DIRECT vs INDIRECT connections"""

        sys_prompt = system_context if system_context else default_system

        user_prompt = f"""{graph_context}{centrality_str}

GRAPH STATISTICS:
- Total entities in graph: {stats.get('nodes', 0)}
- Total relationships: {stats.get('edges', 0)}
- Entity types present: {stats.get('node_types', {})}
{f"- Starting entity: {start_entity} (traversed up to {hops} hops)" if start_entity else ""}

QUESTION: {question}

Please provide a comprehensive answer using the graph context above.
Explicitly reference the relationship paths and any risk flags identified."""

        answer = self._call_llm(sys_prompt, user_prompt)

        # Compute a simple risk score based on risk flags found
        risk_flags_total = sum(len(n.get("risk_flags", [])) for n in traversal_nodes)
        risk_score = min(risk_flags_total / max(len(traversal_nodes), 1), 1.0) if traversal_nodes else None

        return GraphRAGResult(
            answer=answer,
            query=question,
            model_used=self.config.model,
            entities_found=[n["name"] for n in traversal_nodes],
            relationship_path=relationship_path[:20],  # Cap for readability
            subgraph_context=graph_context,
            hops_traversed=max((n["hops"] for n in traversal_nodes), default=0),
            total_nodes_in_graph=stats.get("nodes", 0),
            risk_score=risk_score
        )

    def find_connection(self, entity_a: str, entity_b: str) -> GraphRAGResult:
        """Find and explain the shortest path between two entities."""
        path = self.graph.find_shortest_path(entity_a, entity_b)

        if not path:
            context = f"No direct or indirect connection found between {entity_a} and {entity_b} in the graph."
        else:
            path_str = " → ".join(
                f"{p['from']} --[{p['relationship']}]→ {p['to']}" for p in path
            )
            context = f"Connection found ({len(path)} hops):\n{path_str}"

        question = f"Explain the relationship between {entity_a} and {entity_b}"
        answer = self._call_llm(
            "You are a financial compliance investigator explaining entity connections.",
            f"{context}\n\nExplain this connection and its compliance/risk implications:"
        )
        return GraphRAGResult(answer=answer, query=question, model_used=self.config.model,
                               entities_found=[entity_a, entity_b], relationship_path=path or [],
                               hops_traversed=len(path) if path else 0,
                               total_nodes_in_graph=self.graph.stats().get("nodes",0))

    def interactive_session(self, system_context: str = ""):
        """Interactive Graph RAG session."""
        stats = self.graph.stats()
        print(f"\n🕸️  EU FinTech GRAPH RAG — {self.config.llm_provider}/{self.config.model}")
        print(f"   Graph: {stats.get('nodes',0)} entities | {stats.get('edges',0)} relationships")
        print(f"   Entity types: {stats.get('node_types',{})}")
        print(f"\nCommands:")
        print(f"  query: <entity> | <question>  — Query from specific entity")
        print(f"  connect: <entityA> | <entityB> — Find connection between two entities")
        print(f"  risk      — Show all risk-flagged entities")
        print(f"  stats     — Show graph statistics")
        print(f"  quit      — Exit\n")

        while True:
            try:
                raw = input("Graph RAG> ").strip()
                if not raw: continue
                if raw.lower() in {"quit","exit","q"}: break

                if raw.lower().startswith("connect:"):
                    parts = raw[8:].split("|")
                    if len(parts) == 2:
                        result = self.find_connection(parts[0].strip(), parts[1].strip())
                        print(f"\n🔗 Connection:\n{result.answer}")
                        if result.relationship_path:
                            print(f"\n📍 Path: {' → '.join(f'{p[\"from\"]} [{p[\"relationship\"]}] {p[\"to\"]}' for p in result.relationship_path)}")
                elif raw.lower().startswith("query:"):
                    parts = raw[6:].split("|", 1)
                    entity = parts[0].strip() if len(parts) == 2 else None
                    question = (parts[1] if len(parts) == 2 else parts[0]).strip()
                    result = self.query(question, start_entity=entity, system_context=system_context)
                    print(f"\n📋 Answer:\n{result.answer}")
                    if result.risk_score is not None:
                        print(f"⚠️  Risk score: {result.risk_score:.2f}")
                elif raw.lower() == "risk":
                    risks = self.graph.get_risk_entities()
                    print(f"\n⚠️ Risk-flagged entities ({len(risks)}):")
                    for r in risks:
                        print(f"  • {r.get('name','?')} ({r.get('type','?')}): {r.get('risk_flags',[])}")
                elif raw.lower() == "stats":
                    print(f"\n📊 Graph stats: {json.dumps(self.graph.stats(), indent=2)}")
                else:
                    result = self.query(raw, system_context=system_context)
                    print(f"\n📋 Answer:\n{result.answer}")
                print("\n" + "-"*60 + "\n")
            except KeyboardInterrupt:
                break
        print("Session ended.")

    def _call_llm(self, system: str, user: str) -> str:
        """Route to the correct LLM provider."""
        try:
            if self.config.llm_provider == "openai":
                import openai
                c = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
                r = c.chat.completions.create(model=self.config.model,
                    messages=[{"role":"system","content":system},{"role":"user","content":user}],
                    temperature=self.config.temperature, max_tokens=self.config.max_tokens)
                return r.choices[0].message.content
            elif self.config.llm_provider == "anthropic":
                import anthropic
                c = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
                r = c.messages.create(model=self.config.model, max_tokens=self.config.max_tokens,
                    system=system, messages=[{"role":"user","content":user}])
                return r.content[0].text
            elif self.config.llm_provider == "ollama":
                import requests
                r = requests.post(f"{self.config.ollama_url}/api/generate",
                    json={"model":self.config.model,"prompt":f"[INST]{system}\n\n{user}[/INST]",
                          "stream":False,"options":{"temperature":self.config.temperature,
                                                     "num_predict":self.config.max_tokens}}, timeout=180)
                r.raise_for_status(); return r.json()["response"]
        except Exception as e:
            logger.error(f"LLM error: {e}"); raise


# ============================================================
# CONVENIENCE FACTORY
# ============================================================

def create_graph_rag_engine(llm: str = "openai", model: str = None,
                             max_hops: int = 3) -> GraphRAGEngine:
    """Quick factory for creating a Graph RAG engine."""
    defaults = {"openai":"gpt-4o","anthropic":"claude-sonnet-4-20250514","ollama":"mistral"}
    config = GraphRAGConfig(llm_provider=llm, model=model or defaults.get(llm,"gpt-4o"),
                             max_hops=max_hops)
    return GraphRAGEngine(config)

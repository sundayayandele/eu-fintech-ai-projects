# 🕸️ Graph RAG Guide for EU Financial Institutions
## Complete Step-by-Step Guide to Knowledge Graph RAG

---

## Why Graph RAG is a Game-Changer for Finance

Financial risk is inherently **networked**. A suspicious transaction is not suspicious on its own — it becomes suspicious when connected across accounts, entities, beneficial owners, jurisdictions, and time windows.

**Standard RAG** retrieves isolated text chunks based on semantic similarity.  
**Graph RAG** traverses *relationships* between entities — revealing hidden connections that flat search completely misses.

```
Analogy: Standard RAG is like reading one page of a corporate registry.
         Graph RAG is like traversing the entire ownership network in seconds.
```

---

## Graph RAG Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    GRAPH RAG PIPELINE                           │
│                                                                 │
│  Step 1: INGEST                                                 │
│  Data/Documents → LLM Entity Extraction → Knowledge Graph      │
│                                              ↓                  │
│  Step 2: RETRIEVE (graph traversal — KEY DIFFERENCE)           │
│  User Query → Find Start Entity → Traverse Relationships →     │
│              Collect Sub-graph (nodes + edges within N hops)    │
│                                              ↓                  │
│  Step 3: GENERATE                                               │
│  Sub-graph Context + Query → LLM → Answer with Path Evidence   │
└─────────────────────────────────────────────────────────────────┘

Knowledge Graph Structure:
  Nodes (entities): Bank, Person, Company, Account, Regulation...
  Edges (relationships): OWNS, CONTROLS, HAS_EXPOSURE, SANCTIONED...

Example traversal path (AML investigation):
  Account-A --[SENT_FUNDS]--> Account-B [Malta]
    --[CONTROLLED_BY]--> Shell Corp [BVI] ⚠️
      --[OWNED_BY]--> PEP Person ⚠️
        --[CONNECTED_TO]--> Sanctioned Entity 🚨
```

---

## Step-by-Step Setup

### Step 1: Install Dependencies

```bash
# Navigate to a graph-rag project
cd graph-rag/03-aml-ownership-graph

# Install requirements
pip install -r requirements.txt

# Key new packages:
# networkx — knowledge graph (pure Python, no DB needed)
# pyvis — interactive HTML graph visualization
```

### Step 2: Understand the Graph RAG Engine

The `shared/utils/graph_rag_engine.py` engine has three key components:

```python
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

# 1. Initialize
engine = GraphRAGEngine(GraphRAGConfig(
    llm_provider="openai",   # or "anthropic", "ollama"
    model="gpt-4o",
    max_hops=3               # How many relationship hops to traverse
))

# 2. Build the knowledge graph
engine.build_graph_from_json("./data/sample_data/entities.json")
# OR load from dict:
engine.build_graph_from_dict({
    "entities": [...],
    "relationships": [...]
})
# OR auto-extract from text (uses LLM):
engine.build_graph_from_text("Your document text here...")

# 3. Query with graph traversal
result = engine.query(
    question="Is this customer connected to any sanctioned entities?",
    start_entity="Customer Name",  # Start traversal from this node
    max_hops=5                     # How many hops to follow
)

print(result.answer)            # LLM answer with path evidence
print(result.relationship_path) # The actual graph paths found
print(result.entities_found)    # All entities discovered
print(result.risk_score)        # 0.0-1.0 risk score based on flags
```

### Step 3: Define Your Knowledge Graph Data

Create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "Customer ABC",
      "type": "Company",
      "country": "DE",
      "sector": "Import/Export"
    },
    {
      "name": "Shell Corp BVI",
      "type": "Company",
      "country": "BVI",
      "high_risk": true,
      "shell": true
    },
    {
      "name": "Mr. Big Boss",
      "type": "Person",
      "nationality": "RU",
      "pep": true,
      "pep_type": "Former government official"
    }
  ],
  "relationships": [
    {
      "source": "Customer ABC",
      "target": "Shell Corp BVI",
      "type": "OWNED_BY",
      "share_pct": 100
    },
    {
      "source": "Shell Corp BVI",
      "target": "Mr. Big Boss",
      "type": "CONTROLLED_BY",
      "role": "Beneficial Owner"
    }
  ]
}
```

**Node attributes that trigger risk flags (auto-detected):**
- `"sanctioned": true` — Entity is on a sanctions list
- `"pep": true` — Politically Exposed Person
- `"high_risk": true` — High-risk jurisdiction or sector
- `"alert": true` — Active compliance alert
- `"flagged": true` — Flagged for investigation

### Step 4: Run Graph RAG Queries

```bash
# Trace who owns/controls an entity (UBO analysis)
python main.py --trace "Customer ABC"

# Find the shortest connection between two entities
python main.py --connect "Our Bank" "Sanctioned Entity"

# Check for sanctions links
python main.py --sanctions-check "Company Name"

# Interactive session (recommended for investigation)
python main.py --interactive

# Interactive commands:
# query: Customer ABC | Is this customer connected to any high-risk entities?
# connect: CustomerA | Sanctioned Entity LLC
# risk     → show all risk-flagged entities in the graph
# stats    → graph statistics
```

---

## The 10 Graph RAG Projects

### GRAG-01: Counterparty Risk Knowledge Graph

**The Problem:** Your bank has direct exposure to Bank X. But Bank X has massive exposure to Bank Y, which is itself stressed. Standard RAG tells you about Bank X in isolation. Graph RAG reveals the INDIRECT risk.

**Graph structure:**
```
OurBank → EXPOSED_TO → BNP Alpha → EXPOSED_TO → ItalBank → HAS_ACCOUNT → Shell Holdings BVI
                                                                              ↓
                                                                      [CONNECTED TO real estate fund
                                                                       that OurBank also holds!]
```

**Commands:**
```bash
python main.py --analyze "BNP Alpha"    # Full counterparty risk profile
python main.py --systemic               # Systemic risk map of entire network
python main.py --connect "OurBank SA" "Shell Holdings BVI"  # Find hidden link
python main.py --hops 4 --analyze "ItalBank SpA"  # Deeper traversal
```

**Regulatory basis:** CRR III Art.395 (large exposure limit 25% Tier 1), Basel IV CCR

---

### GRAG-02: EU Regulatory Relationship Graph

**The Problem:** When DORA was updated by the Digital Omnibus proposal, which other regulations changed? You need to understand the "regulatory dependency graph" to assess compliance impact.

**Graph structure:**
```
Digital Omnibus → AMENDS → DORA
Digital Omnibus → AMENDS → GDPR
Digital Omnibus → AMENDS → EU AI Act
DORA → LEX_SPECIALIS_OVER → NIS2
DORA → REFERENCES → GDPR (Art.9 aligns with GDPR Art.33)
EU AI Act → COMPLEMENTS → MiFID II (credit scoring AI)
```

**Commands:**
```bash
python main.py --impact "EU AI Act"       # What else is affected?
python main.py --overlap "DORA" "GDPR"   # Find shared obligations
python main.py --query "Which regulations does DORA supersede?"
```

---

### GRAG-03: AML Beneficial Ownership Graph ⭐ Most Important

**The Problem:** A customer presents as a simple German GmbH. Graph RAG traverses 5 ownership hops and discovers a PEP-controlled sanctioned entity is the ultimate beneficial owner.

**Graph traversal:**
```
EuroTech SA (DE)
  → OWNED_BY 60% → Alpha Holdings (Malta)
      → OWNED_BY 75% → Beta Investments (BVI ⚠️)
          → CONTROLLED_BY → Gamma Trust (Cayman ⚠️)
              → CONTROLLED_BY → Viktor Petrov [PEP ⚠️]
                  → CONNECTED_TO → Sanctioned Entity LLC [🚨 SANCTIONED]
```

**Commands:**
```bash
python main.py --trace "EuroTech SA"           # Trace full UBO chain
python main.py --sanctions-check "EuroTech SA"  # Check sanctions links
```

**EU requirement:** AMLD6 Art.18 EDD required for PEPs. AMLA Regulation requires UBO registry cross-referencing.

---

### GRAG-04: Credit Concentration Graph

**The Problem:** You have a loan to AutoMaker AG. But AutoMaker owns AutoParts GmbH (which you also lend to). Under CRR III Art.4, they must be treated as a SINGLE exposure. Graph RAG automatically finds these connected obligor groups.

**Commands:**
```bash
python main.py --obligor "AutoMaker AG"    # Full connected group exposure
python main.py --sector "Automotive"       # Sector concentration
```

---

### GRAG-05: DORA ICT Third-Party Dependency Graph

**The Problem:** You use AWS for cloud infrastructure. AWS subcontracts networking to Telecom SA — but they never told you. Graph RAG finds this undisclosed sub-contractor (DORA Art.30 violation).

**Commands:**
```bash
python main.py --concentration          # Find single points of failure
python main.py --register               # Generate DORA Art.28 register
python main.py --provider "AWS Europe"  # Drill into one provider
```

---

### GRAG-06: MiFID II Instrument Issuer Graph

Map instruments → issuers → markets → rating agencies → funds holding them.

```bash
python main.py --instrument "BNP Paribas 5Y Bond"
```

---

### GRAG-07: ESG Supply Chain Graph

Trace Scope 3 financed emissions through corporate supply chains for CSRD and SFDR PAI indicator reporting.

```bash
python main.py --scope3 "AutoMaker AG"   # Trace supply chain emissions
python main.py --taxonomy "Green Energy SA"  # EU Taxonomy alignment
```

---

### GRAG-08: Financial Crime Transaction Network ⭐ Critical

Detect AML typologies (smurfing, layering, circular flows) as structural graph patterns.

```
Account A → €9,800 → Malta Account → €19,000 → BVI Account → €18,500 → Account B
                ↑_____________________circular flow________|
                         (Layering pattern detected!)
```

```bash
python main.py --investigate "Account DE-7890"  # Full investigation narrative
python main.py --pattern layering               # Detect specific pattern
```

---

### GRAG-09: Banking Group Structure Graph

Map legal entities for CRR III prudential consolidation and BRRD resolution planning.

```bash
python main.py --consolidation    # CRR III consolidation scope
python main.py --entity "Bank Subsidiary DE"  # Per-entity regulatory obligations
```

---

### GRAG-10: Loan Collateral Network

Detect when the same collateral secures multiple loans (concentration risk) and model stress scenarios.

```bash
python main.py --collateral "Industrial Property Frankfurt"  # All loans secured by this asset
python main.py --borrower "Müller GmbH"    # Full borrower credit profile
```

---

## Graph RAG vs Standard RAG — Decision Guide

| Scenario | Use Standard RAG | Use Graph RAG |
|----------|-----------------|---------------|
| "What does DORA say about incident reporting?" | ✅ | |
| "Is this customer connected to sanctioned entities?" | | ✅ |
| "What is our exposure to the automotive sector?" | ✅ | |
| "What is our INDIRECT exposure through counterparty chains?" | | ✅ |
| "What lawful basis applies under GDPR?" | ✅ | |
| "Which of our ICT vendors has undisclosed sub-contractors?" | | ✅ |
| "Summarise this annual report" | ✅ (use CAG) | |
| "What is our total group exposure to connected obligors?" | | ✅ |

**Rule of thumb:** If the answer requires **following chains of connections** between multiple entities, use Graph RAG.

---

## Advanced: Building Graphs from Unstructured Documents

The engine can automatically extract knowledge graphs from text using LLM:

```python
from shared.utils.graph_rag_engine import GraphRAGEngine, GraphRAGConfig

engine = GraphRAGEngine(GraphRAGConfig(llm_provider="openai"))

# Load a regulatory document
text = open("DORA_2022_2554.txt").read()

# Auto-extract entities and relationships using LLM
extracted = engine.build_graph_from_text(
    text=text,
    entity_types=["Regulation", "Obligation", "Entity", "Deadline"]
)

# Now query the extracted graph
result = engine.query("What entities are obliged to report incidents and by when?")
print(result.answer)
print(result.relationship_path)
```

---

## Optional: Neo4j Production Setup

For large-scale production deployments, switch to Neo4j:

```bash
# Start Neo4j
docker run --name neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password neo4j:latest

# Install neo4j driver
pip install neo4j

# Configure in your project
config = GraphRAGConfig(
    graph_backend="neo4j",
    neo4j_uri="bolt://localhost:7687",
    neo4j_user="neo4j",
    neo4j_password="password"
)
```

*Cypher query example for counterparty risk:*
```cypher
MATCH path=(OurBank:Bank {name:"OurBank SA"})
           -[r:HAS_EXPOSURE|IS_CONNECTED*1..3]->
           (exposed:Bank)
WHERE exposed.country = "IT"
RETURN path
```

---

## Troubleshooting Graph RAG

**"Entity 'X' not found in graph"**  
→ Entity names are case-insensitive partial matches. Try `--trace "eurotech"` instead of exact name.

**Graph has no relationships**  
→ Check your JSON format. `relationships` must have `source`, `target`, and `type` keys.

**LLM gives generic answer instead of using graph**  
→ Make sure `start_entity` is set. Without it, the engine uses risk entities as context, not full traversal.

**Graph too sparse — missing connections**  
→ Increase `max_hops` to 4 or 5. Default is 3.

**"Import networkx failed"**  
→ Run: `pip install networkx`

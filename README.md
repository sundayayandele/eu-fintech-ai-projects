# 🏦 EU FinTech AI Projects
## 25 RAG, CAG & Graph RAG Projects for EU Financial Institutions

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![GitHub Actions](https://img.shields.io/badge/25_Workflows-Ready-green.svg)](https://github.com/features/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![EU Regulations](https://img.shields.io/badge/DORA%20%7C%20AI%20Act%20%7C%20MiFID%20II%20%7C%20GDPR%20%7C%20AML-compliant-blue.svg)](#)

> **Complete AI starter kit for EU financial institution compliance teams.**  
> No prior AI experience required. 25 ready-to-run projects across Standard RAG, Cached RAG, and Graph RAG — each mapped to real EU regulatory obligations.

---

## 📖 What's in This Repository

| Paradigm | Projects | When to Use | Key Technology |
|----------|---------|-------------|----------------|
| **Standard RAG** | 13 projects | Large document sets, live compliance queries | ChromaDB + OpenAI/Ollama |
| **Cached RAG (CAG)** | 2 projects | Fixed regulatory texts, annual reports | Direct context loading |
| **Graph RAG** | 10 projects | Entity relationships, networks, multi-hop risk | NetworkX knowledge graphs |
| **Total** | **25 projects** | | **OpenAI / Anthropic / Ollama** |

---

## 🧠 The Three AI Paradigms — Plain English

### 📚 Standard RAG (Retrieval-Augmented Generation)
Think of a smart librarian: you ask a question, they search thousands of documents and write you a clear answer with citations.

**Best for:** "What does DORA Article 18 say about incident reporting?"

```
Documents → Chunks → Embeddings → Vector Search → Relevant Chunks → LLM → Answer
```

### ⚡ CAG (Cache-Augmented Generation)
Pre-load an entire document set into the AI's working memory once, then ask questions instantly.

**Best for:** "Analyse this specific annual report" or "Query our SEPA rulebook"

```
All Documents → Pre-load into Context Window → Ask Questions → Instant Answers
```

### 🕸️ Graph RAG (Knowledge Graph + RAG)
Model your domain as a network of entities and relationships. Traverse connections to find hidden links that flat text search completely misses.

**Best for:** "Is Customer X connected (through any chain) to sanctioned Entity Y?"  
**Standard RAG misses this. Graph RAG traverses the ownership chain across 5 hops.**

```
Documents/Data → Entity Extraction → Knowledge Graph → Graph Traversal → Rich Context → LLM → Answer
                                         ↕ (NetworkX / Neo4j)
                                    Relationship Paths Revealed
```

---

## 📁 Repository Structure

```
eu-fintech-ai-projects/
│
├── 📄 README.md                          ← You are here
├── 📄 QUICKSTART.md                      ← 5-minute setup guide
├── 📄 .env.example                       ← API key template
├── 📄 .gitignore
│
├── 📂 shared/                            ← Shared utilities (used by ALL projects)
│   ├── utils/
│   │   ├── rag_engine.py                 ← Standard RAG engine
│   │   ├── cag_engine.py                 ← CAG engine
│   │   └── graph_rag_engine.py           ← Graph RAG engine + Knowledge Graph builder
│   ├── requirements.txt                  ← Standard RAG dependencies
│   └── requirements-graph-rag.txt        ← Graph RAG dependencies
│
├── 📂 .github/workflows/                 ← 25 GitHub Actions workflows
│   ├── rag-01-dora-compliance-assistant.yml
│   ├── ... (13 RAG workflows)
│   ├── cag-10-financial-report-cag.yml
│   ├── cag-12-sepa-payment-guide.yml
│   ├── graph-rag-01-counterparty-risk-graph.yml
│   └── ... (10 Graph RAG workflows)
│
├── 📂 standard-rag/                      ← 13 Standard RAG Projects
│   ├── 01-dora-compliance-assistant/
│   ├── 02-eu-ai-act-risk-classifier/
│   ├── 03-mifid2-trade-surveillance/
│   ├── 04-aml-transaction-explainer/
│   ├── 05-gdpr-data-audit-assistant/
│   ├── 06-esg-csrd-reporting/
│   ├── 07-customer-support-chatbot/
│   ├── 08-credit-risk-qa/
│   ├── 09-psd2-openbanking-bot/
│   ├── 11-kyc-document-assistant/
│   ├── 13-regulatory-change-monitor/
│   ├── 14-internal-policy-qa/
│   └── 15-incident-response-assistant/
│
├── 📂 cached-rag/                        ← 2 CAG Projects
│   ├── 10-financial-report-cag/
│   └── 12-sepa-payment-guide/
│
└── 📂 graph-rag/                         ← 10 NEW Graph RAG Projects
    ├── 01-counterparty-risk-graph/
    ├── 02-regulatory-relationship-graph/
    ├── 03-aml-ownership-graph/
    ├── 04-credit-concentration-graph/
    ├── 05-ict-dependency-graph/
    ├── 06-instrument-issuer-graph/
    ├── 07-esg-supply-chain-graph/
    ├── 08-financial-crime-network/
    ├── 09-banking-group-structure/
    └── 10-loan-collateral-network/
```

---

## 🇪🇺 EU Regulatory Coverage

| Regulation | Projects Covering It |
|-----------|---------------------|
| **DORA** (EU 2022/2554) | RAG-01, Graph-05, RAG-15 |
| **EU AI Act** (EU 2024/1689) | RAG-02 |
| **MiFID II** | RAG-03, Graph-06 |
| **AML/AMLD6/AMLA** | RAG-04, RAG-11, Graph-03, Graph-08 |
| **GDPR** | RAG-05 |
| **ESG/CSRD/SFDR** | RAG-06, Graph-07 |
| **PSD2/PSD3** | RAG-09 |
| **CRR III/Basel IV** | RAG-08, Graph-04, Graph-09 |
| **IFRS 9** | CAG-10, Graph-10 |
| **SEPA** | CAG-12 |
| **Multi-regulation** | RAG-13, Graph-02 |
| **Counterparty/Systemic** | Graph-01 |

---

## 🚀 Quick Start (5 minutes)

### Option A: Cloud LLM (OpenAI / Claude)

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/eu-fintech-ai-projects.git
cd eu-fintech-ai-projects

# 2. Create virtual environment
python -m venv venv && source venv/bin/activate  # Mac/Linux
# OR: venv\Scripts\activate  (Windows)

# 3. Install dependencies
pip install -r shared/requirements.txt

# 4. Set API key
export OPENAI_API_KEY="sk-..."        # OR
export ANTHROPIC_API_KEY="sk-ant-..."

# 5. Run your first project!
cd standard-rag/01-dora-compliance-assistant
python main.py --query "What are DORA's incident reporting requirements?"
```

### Option B: Self-Hosted (Ollama — Free, Private, GDPR-safe)

```bash
# 1. Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull mistral    # or llama3.1 for better quality

# 2. Run with local LLM
cd standard-rag/01-dora-compliance-assistant
python main.py --query "What are DORA's ICT requirements?" --llm ollama --model mistral

# 3. Graph RAG with local model
cd graph-rag/03-aml-ownership-graph
pip install -r requirements.txt
python main.py --trace "EuroTech SA" --llm ollama --model mistral
```

### Option C: GitHub Actions (Zero local setup)

```
1. Fork this repository on GitHub
2. Go to Settings → Secrets → Actions → New secret
3. Add OPENAI_API_KEY (and/or ANTHROPIC_API_KEY)
4. Go to Actions tab
5. Select any of 25 workflows → Run workflow → Enter your question
6. Download results from Artifacts section
```

---

## 📋 All 25 Projects

### 🔷 Standard RAG (13 projects)

| # | Project | Regulation | Key Feature |
|---|---------|-----------|-------------|
| RAG-01 | **DORA Compliance Assistant** | DORA | Automated compliance audit checklist |
| RAG-02 | **EU AI Act Risk Classifier** | EU AI Act | Classifies AI systems by risk level |
| RAG-03 | **MiFID II Trade Surveillance** | MiFID II/MAR | Transaction reporting rules |
| RAG-04 | **AML Transaction Explainer** | AMLD6/AMLA | Red flag analysis + SAR guidance |
| RAG-05 | **GDPR Data Audit Assistant** | GDPR | Lawful basis, breach notification |
| RAG-06 | **ESG/CSRD Reporting Assistant** | CSRD/SFDR | Double materiality guidance |
| RAG-07 | **Customer Support Chatbot** | PSD2/MiFID | Consumer rights answers |
| RAG-08 | **Credit Risk Q&A System** | CRR III/Basel | Output floor, IFRS 9 staging |
| RAG-09 | **PSD2 Open Banking Bot** | PSD2/PSD3 | SCA requirements & exemptions |
| RAG-11 | **KYC Document Assistant** | AML/KYC | CDD checklists by customer type |
| RAG-13 | **Regulatory Change Monitor** | Multi | Weekly regulatory digests |
| RAG-14 | **Internal Policy Q&A** | Internal | Staff policy queries |
| RAG-15 | **DORA Incident Response** 🚨 | DORA | Live incident classification & timeline |

### 🔶 Cached RAG (2 projects)

| # | Project | Regulation | Key Feature |
|---|---------|-----------|-------------|
| CAG-10 | **Financial Report Analyzer** | IFRS/Pillar3 | Annual report deep analysis |
| CAG-12 | **SEPA Payment Guide** | SEPA | Rulebook Q&A (SCT, SDD, SCT Inst) |

### 🕸️ Graph RAG (10 projects) — NEW

| # | Project | Regulation | Key Graph Feature |
|---|---------|-----------|------------------|
| GRAG-01 | **Counterparty Risk Graph** | CRR III/Basel | Multi-hop interbank exposure traversal |
| GRAG-02 | **Regulatory Relationship Graph** | Multi | Cross-regulation dependency mapping |
| GRAG-03 | **AML Ownership Graph** | AMLD6/AMLA | UBO chain traversal, sanctions links |
| GRAG-04 | **Credit Concentration Graph** | CRR III/IFRS9 | Connected obligor group detection |
| GRAG-05 | **DORA ICT Dependency Graph** | DORA | Sub-contractor chain discovery |
| GRAG-06 | **Instrument Issuer Graph** | MiFID II/SFDR | Issuer-instrument-market network |
| GRAG-07 | **ESG Supply Chain Graph** | CSRD/SFDR | Scope 3 emissions traversal |
| GRAG-08 | **Financial Crime Network** | AMLD6/FATF | Money laundering pattern detection |
| GRAG-09 | **Banking Group Structure** | CRD VI/CRR III | Legal entity consolidation scope |
| GRAG-10 | **Loan Collateral Network** | EBA LOM/IFRS9 | Multi-loan collateral concentration |

---

## 🕸️ Graph RAG Explained — The Key Advantage

### Why Graph RAG for Financial Institutions?

Standard text search answers: *"What does our document say about Bank X?"*  
Graph RAG answers: *"Show me every entity connected to Bank X within 3 relationship hops and quantify the risk at each step."*

This matters because financial risk is **networked**:

```
Example — AML Beneficial Ownership (Project GRAG-03):

Standard RAG would find text mentioning "EuroTech SA" → shows 2 documents.

Graph RAG traverses:
EuroTech SA 
  → OWNED_BY (60%) → Alpha Holdings Ltd [Malta]
      → OWNED_BY (75%) → Beta Investments BVI [BVI ⚠️ high risk]
          → CONTROLLED_BY → Gamma Trust [Cayman ⚠️]
              → CONTROLLED_BY → Mr. Viktor Petrov [PEP ⚠️]
                  → CONNECTED_TO → Sanctioned Entity LLC [SANCTIONED 🚨]

Result: "EuroTech SA has a 5-hop connection to a sanctioned entity through
a PEP-controlled offshore structure — Enhanced Due Diligence required,
consider refusing the relationship under AMLD6 Article 18."
```

### Quick Graph RAG Usage

```bash
cd graph-rag/03-aml-ownership-graph
pip install -r requirements.txt
python main.py --trace "EuroTech SA"
# → Traverses ownership graph, finds PEP + sanctions link 5 hops away
# → Recommends EDD under AMLD6

cd graph-rag/01-counterparty-risk-graph
python main.py --systemic
# → Computes centrality scores across interbank network
# → Identifies systemically important counterparties

cd graph-rag/08-financial-crime-network
python main.py --investigate "Account DE-7890"
# → Traces fund flows through 3 jurisdictions
# → Detects smurfing + circular layering patterns
# → Recommends SAR filing
```

---

## 🔧 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Knowledge Graph | **NetworkX** | Graph traversal (no DB needed, pure Python) |
| Production Graph | **Neo4j** (optional) | Enterprise graph database |
| Vector Store | **ChromaDB** | Document embeddings for standard RAG |
| Local Embeddings | **sentence-transformers** | Free, private, GDPR-safe |
| Cloud Embeddings | **OpenAI text-embedding-3-small** | High accuracy |
| LLM (Cloud) | **GPT-4o / Claude Sonnet** | Best answer quality |
| LLM (Local) | **Ollama + Mistral/Llama3** | Free, private, GDPR-safe |
| CI/CD | **GitHub Actions** | 25 ready workflows |

---

## 🔐 Data Privacy & GDPR

| Data Type | Cloud LLM | Self-Hosted Ollama |
|-----------|-----------|-------------------|
| Public regulations (DORA text) | ✅ Safe | ✅ Safe |
| Anonymised policies | ✅ Safe | ✅ Safe |
| Customer data (PII) | ❌ Never | ✅ Only option |
| Transaction data | ❌ Never | ✅ Only option |
| Internal financial data | ⚠️ Use DPA | ✅ Recommended |

**Rule:** For any data containing personal information or commercially sensitive data, **always use Ollama (self-hosted)** to ensure GDPR compliance. Data never leaves your servers.

---

## 📄 Documentation

| Document | Description |
|---------|-------------|
| [docs/complete-guide.html](docs/complete-guide.html) | Full interactive HTML guide with all projects |
| [docs/graph-rag-guide.md](docs/graph-rag-guide.md) | Deep-dive: Graph RAG concepts and implementation |
| [docs/rag-guide.md](docs/rag-guide.md) | Standard RAG setup and customisation |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide |

---

## 🌐 EU Regulatory Timeline 2025–2026

| Date | Regulation | Action Required |
|------|-----------|----------------|
| Jan 2025 | **DORA** | Full compliance required |
| Jan 2025 | **CRR III** | Basel IV output floor active |
| Feb 2025 | **EU AI Act** | Prohibited AI practices banned |
| Aug 2025 | **EU AI Act** | GPAI model obligations |
| 2025 | **CSRD** | Large banks report 2024 ESG data |
| Aug 2026 | **EU AI Act** | High-risk AI system requirements |
| 2026 | **PSD3** | Expected implementation |
| 2027 | **DORA TLPT** | First threat-led penetration tests |

---

## 🤝 Contributing

1. Fork the repository
2. Add your regulatory documents to `data/sample_docs/`
3. Customise system prompts for your jurisdiction (BaFin, ACPR, DNB, etc.)
4. Submit pull requests with new projects or improved knowledge graphs

---

## ⚖️ Legal Notice

These projects are educational tools. Before production deployment in EU financial institutions:
- Classify each AI system under the EU AI Act
- Conduct DPIA if processing personal data (GDPR Art. 35)
- Include in your DORA ICT risk management framework
- Maintain audit logs for regulatory purposes
- Never rely solely on AI output for compliance decisions

---

*🏦 EU FinTech AI Projects | MIT License | Updated April 2026*  
*Covering: DORA · EU AI Act · MiFID II · GDPR · AML · PSD2 · CSRD · CRR III · Basel IV · SEPA*

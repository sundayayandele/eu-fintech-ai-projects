# 🏛️ Banking Group Legal Entity Structure Graph

**Regulation:** CRR III Art.6-13 (Consolidation) · CRD VI · BRRD (Resolution) · ECB SSM  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps the full legal entity structure of a banking group for regulatory reporting, CRR III prudential consolidation scope determination, BRRD resolution planning, and multi-jurisdiction supervision.

### Why Graph RAG (Not Standard RAG)?

A banking group has dozens of legal entities across multiple EU and non-EU jurisdictions. Graph RAG traverses IS_PARENT_OF and REGULATED_BY relationships to instantly determine which entities are in scope for CRR III, which fall under ECB SSM, and which are in the SRB resolution group.

---

## Step-by-Step Guide

### Prerequisites
- Python 3.10+
- An API key: [OpenAI](https://platform.openai.com/api-keys) or [Anthropic](https://console.anthropic.com) — OR free local [Ollama](https://ollama.ai)

### Step-by-Step Setup

**Step 1: Install**
```bash
pip install -r requirements.txt
```

**Step 2: Map consolidation scope**
```bash
python main.py --consolidation
```

**Step 3: Analyse a specific entity**
```bash
python main.py --entity 'Bank Subsidiary DE'
```

**Step 4: BRRD resolution group**
```bash
python main.py --query 'Which entities are in the SRB resolution scope?'
```


---

## Commands

```bash
python main.py --consolidation  # Determine full CRR III prudential consolidation scope
python main.py --entity "Bank Subsidiary DE"  # Per-entity regulatory obligations and supervisors
python main.py --query "Which entities are in the BRRD resolution group?"  # Resolution planning
python main.py --interactive  # Group structure explorer
```

---

## Sample Queries

- Which legal entities must be included in the CRR III consolidated return?
- Which entities are subject to ECB SSM direct supervision?
- What is the BRRD resolution group scope?
- Which entities are required to file DORA incident reports separately?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "Group TopCo SA",
      "type": "HoldingCompany",
      "country": "LU",
      "listed": true
    },
    {
      "name": "Bank Subsidiary DE",
      "type": "CreditInstitution",
      "country": "DE",
      "regulator": "BaFin/ECB"
    },
    {
      "name": "Bank Subsidiary FR",
      "type": "CreditInstitution",
      "country": "FR",
      "regulator": "ACPR/ECB"
    },
    {
      "name": "ECB SSM",
      "type": "Regulator",
      "scope": "Significant Institutions"
    }
  ],
  "relationships": [
    {
      "source": "Group TopCo SA",
      "target": "Bank Subsidiary DE",
      "type": "IS_PARENT_OF",
      "ownership_pct": 100
    },
    {
      "source": "Bank Subsidiary DE",
      "target": "ECB SSM",
      "type": "REGULATED_BY"
    }
  ]
}
```

### Node Attributes That Trigger Risk Flags (auto-detected)
| Attribute | Meaning |
|-----------|---------|
| `"sanctioned": true` | Entity is on EU/OFAC sanctions list |
| `"pep": true` | Politically Exposed Person |
| `"high_risk": true` | High-risk jurisdiction or sector |
| `"flagged": true` | Under active compliance investigation |

---

## Using with Different LLM Providers

```bash
# OpenAI GPT-4o (cloud, best quality)
python main.py --llm openai --model gpt-4o

# Anthropic Claude (cloud, excellent for analysis)
python main.py --llm anthropic --model claude-sonnet-4-20250514

# Ollama Mistral (local, free, GDPR-safe — recommended for sensitive data)
ollama pull mistral
python main.py --llm ollama --model mistral

# Ollama Llama3.1 (local, better quality, needs 16GB RAM)
ollama pull llama3.1
python main.py --llm ollama --model llama3.1
```

> **GDPR Note:** For any data containing personal information, customer data, or commercially sensitive financial data, always use Ollama (self-hosted). Data never leaves your servers.

---

## GitHub Actions

This project includes a ready-to-use GitHub Actions workflow.  
See `.github/workflows/graph-rag-XX-*.yml`.

**To run in GitHub Actions:**
1. Fork the repository
2. Add `OPENAI_API_KEY` to Settings → Secrets → Actions
3. Go to Actions tab → Select this workflow → Run workflow → Enter your query

---

## Troubleshooting

| Error | Solution |
|-------|---------|
| `Entity 'X' not found` | Names are case-insensitive. Try a shorter partial name. |
| `Import networkx failed` | Run: `pip install networkx` |
| `OpenAI API error` | Check `OPENAI_API_KEY` is set correctly |
| `Ollama connection refused` | Run: `ollama serve` in a separate terminal |
| Graph is empty | Check your JSON follows the entities/relationships format above |

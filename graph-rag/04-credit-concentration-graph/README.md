# 📊 Credit Concentration Risk Graph

**Regulation:** CRR III Art.395 (Large Exposures) · IFRS 9 · Basel IV · EBA Stress Testing  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps credit exposures across sectors, geographies, and connected obligor groups. Automatically identifies CRR III Art.4 connected client groups that must be aggregated as a single large exposure.

### Why Graph RAG (Not Standard RAG)?

AutoMaker AG and AutoParts GmbH look like two separate credits. Graph RAG discovers they are 52% parent-subsidiary connected — requiring aggregation as a single exposure under CRR III. Additionally traces supply-chain correlation risks across sectors.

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

**Step 2: Analyse a specific obligor**
```bash
python main.py --obligor 'AutoMaker AG' --llm openai
```

**Step 3: Sector concentration**
```bash
python main.py --sector 'Automotive'
```

**Step 4: Interactive portfolio explorer**
```bash
python main.py --interactive
```


---

## Commands

```bash
python main.py --obligor "AutoMaker AG"  # Full exposure analysis: connected group, CRR III status, IFRS 9 stage
python main.py --sector "Automotive"  # Sector concentration across all connected entities
python main.py --query "Which obligors breach the 25% Tier 1 large exposure limit?"  # Limit monitoring
python main.py --interactive  # Portfolio concentration explorer
```

---

## Sample Queries

- Which connected obligor groups exceed CRR III large exposure limits?
- What is our total automotive sector exposure including all subsidiaries?
- Which Stage 2 IFRS 9 borrowers have connected party exposures?
- Show all loans correlated with Italian sovereign risk.

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "AutoMaker AG",
      "type": "Obligor",
      "sector": "Automotive",
      "exposure_eur_mn": 450,
      "ifrs9_stage": 2
    },
    {
      "name": "AutoParts GmbH",
      "type": "Obligor",
      "sector": "Automotive",
      "exposure_eur_mn": 180
    },
    {
      "name": "Sovereign Italy",
      "type": "Sovereign",
      "country": "IT",
      "exposure_eur_bn": 2.4,
      "rating": "BBB"
    }
  ],
  "relationships": [
    {
      "source": "AutoMaker AG",
      "target": "AutoParts GmbH",
      "type": "IS_CONNECTED_OBLIGOR",
      "ownership_pct": 52
    },
    {
      "source": "AutoMaker AG",
      "target": "Automotive Sector",
      "type": "BELONGS_TO"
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

# 🌱 ESG Corporate Supply Chain Graph

**Regulation:** CSRD (2022/2464) · SFDR Level 2 · EU Taxonomy · EBA Pillar 3 ESG  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps financed companies, their subsidiaries, and supplier networks to quantify Scope 3 financed emissions and identify supply chain ESG risks for CSRD and SFDR reporting.

### Why Graph RAG (Not Standard RAG)?

Scope 3 emissions travel through supply chains. A bank lending to AutoMaker AG is indirectly financing AutoMaker's steel supplier's coal-based smelting operations. Graph traversal reveals this 3-hop financed emissions exposure that standard reporting misses.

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

**Step 2: Trace supply chain emissions**
```bash
python main.py --scope3 'AutoMaker AG'
```

**Step 3: Check EU Taxonomy alignment**
```bash
python main.py --taxonomy 'Green Energy SA'
```

**Step 4: Full portfolio ESG analysis**
```bash
python main.py --query 'Portfolio climate risk summary'
```


---

## Commands

```bash
python main.py --scope3 "AutoMaker AG"  # Trace Scope 3 emissions through the supply chain
python main.py --taxonomy "Green Energy SA"  # EU Taxonomy alignment and DNSH assessment
python main.py --query "What are our highest financed emissions?"  # Portfolio climate risk
python main.py --interactive  # ESG portfolio explorer
```

---

## Sample Queries

- What are our total financed emissions per PCAF methodology?
- Which financed companies have supply chain links to fossil fuel activities?
- Which portfolio companies qualify for EU Taxonomy alignment?
- Which SFDR Principal Adverse Impact indicators are triggered?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "AutoMaker AG",
      "type": "Corporate",
      "sector": "Automotive",
      "scope1_tco2e": 450000,
      "eu_taxonomy_aligned_pct": 28
    },
    {
      "name": "Steel Supplier GmbH",
      "type": "Supplier",
      "sector": "Metals",
      "scope1_tco2e": 890000,
      "fossil_fuel_exposure": true
    },
    {
      "name": "Green Energy SA",
      "type": "Corporate",
      "sector": "Renewables",
      "eu_taxonomy_aligned_pct": 95
    }
  ],
  "relationships": [
    {
      "source": "OurBank SA",
      "target": "AutoMaker AG",
      "type": "FINANCED_COMPANY",
      "exposure_eur_mn": 450
    },
    {
      "source": "AutoMaker AG",
      "target": "Steel Supplier GmbH",
      "type": "SUPPLIES_FROM",
      "scope3_category": "Category 1"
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

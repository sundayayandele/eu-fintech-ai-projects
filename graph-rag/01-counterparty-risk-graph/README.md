# 🏦 Counterparty Risk Knowledge Graph

**Regulation:** CRR III (EU 2024/1623) · Basel IV · SREP · EBA Large Exposures  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Models interbank exposure networks as a knowledge graph. Traverses multi-hop counterparty chains to reveal INDIRECT systemic risk that standard text search completely misses.

### Why Graph RAG (Not Standard RAG)?

Standard RAG finds text about Bank X. Graph RAG traverses: OurBank → EXPOSED_TO → Bank X → EXPOSED_TO → Bank Y → OWNED_BY → Unknown SPV, revealing hidden second-order contagion.

---

## Step-by-Step Guide

### Prerequisites
- Python 3.10+
- An API key: [OpenAI](https://platform.openai.com/api-keys) or [Anthropic](https://console.anthropic.com) — OR free local [Ollama](https://ollama.ai)

### Step-by-Step Setup

**Step 1: Install dependencies**
```bash
pip install -r requirements.txt
```

**Step 2: Set your API key**
```bash
export OPENAI_API_KEY='sk-...' # or use Ollama for free
```

**Step 3: Run a counterparty analysis**
```bash
python main.py --analyze 'BNP Alpha' --llm openai
```

**Step 4: View systemic risk map**
```bash
python main.py --systemic
```

**Step 5: Find hidden connections**
```bash
python main.py --connect 'OurBank SA' 'Shell Holdings BVI'
```

**Step 6: Launch interactive session**
```bash
python main.py --interactive
```


---

## Commands

```bash
python main.py --analyze "BNP Alpha"  # Full counterparty risk profile with 3-hop traversal
python main.py --systemic  # Compute centrality scores to find systemically important nodes
python main.py --connect "OurBank SA" "Shell Holdings BVI"  # Find hidden connection path
python main.py --hops 4 --analyze "ItalBank SpA"  # Deeper traversal for complex structures
python main.py --interactive  # Live investigation session
```

---

## Sample Queries

- What is our total direct and indirect exposure to Italian banks?
- Which counterparties exceed 25% of Tier 1 capital (CRR III Art.395)?
- If Deutsche Kredit defaults, which of our positions are at risk?
- Which counterparties are most systemically central in our network?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "OurBank SA",
      "type": "Bank",
      "country": "DE",
      "tier1_capital_eur_bn": 8.5
    },
    {
      "name": "BNP Alpha",
      "type": "Bank",
      "country": "FR",
      "rating": "A+",
      "total_assets_eur_bn": 680
    },
    {
      "name": "ItalBank SpA",
      "type": "Bank",
      "country": "IT",
      "rating": "BBB",
      "high_risk": true
    }
  ],
  "relationships": [
    {
      "source": "OurBank SA",
      "target": "BNP Alpha",
      "type": "HAS_EXPOSURE",
      "amount_eur_mn": 450,
      "product": "Repo"
    },
    {
      "source": "OurBank SA",
      "target": "ItalBank SpA",
      "type": "HAS_EXPOSURE",
      "amount_eur_mn": 195,
      "large_exposure_flag": true
    },
    {
      "source": "BNP Alpha",
      "target": "ItalBank SpA",
      "type": "HAS_EXPOSURE",
      "amount_eur_bn": 1.2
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

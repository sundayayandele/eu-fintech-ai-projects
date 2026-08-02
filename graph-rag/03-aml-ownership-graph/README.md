# 🕵️ AML Beneficial Ownership Graph

**Regulation:** AMLD6 (EU 2018/1673) · AMLA Regulation · FATF Recommendations · EBA AML Guidelines  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Traces corporate ownership chains to identify Ultimate Beneficial Owners (UBOs), PEP connections, and sanctions links. Implements AMLD6 25% ownership threshold traversal.

### Why Graph RAG (Not Standard RAG)?

Shell company structures intentionally use multiple layers to hide ownership. A simple lookup finds the registered owner. Graph RAG traverses all 5+ ownership hops to find the real beneficial owner — even through offshore trusts, nominee directors, and complex cross-holdings.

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

**Step 2: For sensitive customer data, use Ollama (GDPR — data stays local)**
```bash
ollama pull mistral
```

**Step 3: Run UBO chain trace**
```bash
python main.py --trace 'EuroTech SA' --llm ollama --model mistral
```

**Step 4: Check sanctions links**
```bash
python main.py --sanctions-check 'EuroTech SA'
```

**Step 5: Interactive investigation**
```bash
python main.py --interactive
```

**Step 6: Add your own ownership data**
```bash
Edit data/sample_data/aml_ownership_graph.json
```


---

## Commands

```bash
python main.py --trace "EuroTech SA"  # Trace full UBO chain — finds PEP/sanctions after 5 hops
python main.py --sanctions-check "Company Name"  # Check for sanctions links through ownership chains
python main.py --query "Which customers have PEP connections?"  # PEP network analysis
python main.py --interactive  # Full investigation session
```

---

## Sample Queries

- Who is the Ultimate Beneficial Owner of EuroTech SA?
- Does any entity in our portfolio have links to sanctioned parties?
- Which customers require Enhanced Due Diligence under AMLD6 Art.18?
- Are there any circular ownership structures indicating possible fraud?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "EuroTech SA",
      "type": "Company",
      "country": "DE"
    },
    {
      "name": "Alpha Holdings Ltd",
      "type": "Company",
      "country": "Malta",
      "shell": true
    },
    {
      "name": "Beta Investments BVI",
      "type": "Company",
      "country": "BVI",
      "high_risk": true
    },
    {
      "name": "Mr. Viktor Petrov",
      "type": "Person",
      "nationality": "RU",
      "pep": true
    },
    {
      "name": "Sanctioned Entity LLC",
      "type": "Company",
      "country": "RU",
      "sanctioned": true
    }
  ],
  "relationships": [
    {
      "source": "EuroTech SA",
      "target": "Alpha Holdings Ltd",
      "type": "OWNED_BY",
      "share_pct": 60
    },
    {
      "source": "Alpha Holdings Ltd",
      "target": "Beta Investments BVI",
      "type": "OWNED_BY",
      "share_pct": 75
    },
    {
      "source": "Beta Investments BVI",
      "target": "Mr. Viktor Petrov",
      "type": "CONTROLLED_BY"
    },
    {
      "source": "Mr. Viktor Petrov",
      "target": "Sanctioned Entity LLC",
      "type": "CONNECTED_TO"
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

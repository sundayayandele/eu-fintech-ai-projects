# ⚖️ EU Regulatory Relationship Graph

**Regulation:** DORA · EU AI Act · GDPR · MiFID II · PSD2 · AMLD6 · CRR III · CSRD  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps how EU financial regulations interconnect, reference each other, and overlap. Reveals regulatory chains: a change in one regulation ripples to all connected obligations.

### Why Graph RAG (Not Standard RAG)?

EU regulations form a dense network. DORA references GDPR, supersedes NIS2, complements EU AI Act. The Digital Omnibus proposal amends all three. Graph traversal reveals the full compliance impact instantly.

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

**Step 2: Set API key**
```bash
export OPENAI_API_KEY='sk-...'
```

**Step 3: Analyse DORA's regulatory relationships**
```bash
python main.py --impact 'DORA'
```

**Step 4: Find DORA-GDPR overlap**
```bash
python main.py --overlap 'DORA' 'GDPR'
```

**Step 5: Interactive exploration**
```bash
python main.py --interactive
```

**Step 6: Custom query**
```bash
python main.py --query 'Which regulations require a DPO?'
```


---

## Commands

```bash
python main.py --impact "EU AI Act"  # Full impact analysis: what else changes when this regulation is updated?
python main.py --impact "DORA"  # Which regulations did DORA supersede or create obligations for?
python main.py --overlap "DORA" "GDPR"  # Find overlapping obligations between two regulations
python main.py --query "Which regulations have mandatory breach notification?"  # Cross-regulation query
python main.py --interactive  # Explore regulatory relationships interactively
```

---

## Sample Queries

- What regulations overlap with DORA Art.9 incident notification?
- Which EU AI Act requirements affect MiFID II licensed firms?
- What changed for banks when the Digital Omnibus was proposed?
- Which regulations reference GDPR Article 5 data minimisation?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "DORA",
      "type": "Regulation",
      "ref": "EU 2022/2554",
      "effective": "2025-01-17"
    },
    {
      "name": "EU AI Act",
      "type": "Regulation",
      "ref": "EU 2024/1689",
      "effective": "2025-02-01+"
    },
    {
      "name": "GDPR",
      "type": "Regulation",
      "ref": "EU 2016/679",
      "effective": "2018-05-25"
    },
    {
      "name": "NIS2",
      "type": "Directive",
      "ref": "EU 2022/2555",
      "effective": "2024-10-17"
    }
  ],
  "relationships": [
    {
      "source": "DORA",
      "target": "GDPR",
      "type": "REFERENCES",
      "detail": "Art.9 breach reporting aligns GDPR Art.33"
    },
    {
      "source": "DORA",
      "target": "NIS2",
      "type": "LEX_SPECIALIS",
      "detail": "DORA supersedes NIS2 for financial entities"
    },
    {
      "source": "EU AI Act",
      "target": "DORA",
      "type": "COMPLEMENTS",
      "detail": "AI in ICT functions subject to both"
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

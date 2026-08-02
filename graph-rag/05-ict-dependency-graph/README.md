# 🔧 DORA ICT Third-Party Dependency Graph

**Regulation:** DORA Articles 28-33 · EBA/ESMA/EIOPA DORA RTS · CTPP Designation  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps all ICT vendor relationships, sub-contractor chains, and critical function dependencies for DORA compliance. Identifies concentration risk and undisclosed sub-contractors that violate DORA Article 30.

### Why Graph RAG (Not Standard RAG)?

DORA requires knowing not just your direct ICT vendors, but their sub-contractors too. Graph RAG traverses: OurBank → USES → AWS → SUBCONTRACTS_TO → Telecom SA (undisclosed!), immediately flagging the DORA Art.30 violation.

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

**Step 2: Map concentration risk**
```bash
python main.py --concentration --llm openai
```

**Step 3: Generate DORA register**
```bash
python main.py --register
```

**Step 4: Analyse specific provider**
```bash
python main.py --provider 'AWS Europe'
```

**Step 5: Add your own ICT vendor data**
```bash
Edit data/sample_data/ JSON files
```


---

## Commands

```bash
python main.py --concentration  # Find single points of failure across critical functions
python main.py --register  # Generate DORA Art.28 ICT Third-Party Register
python main.py --provider "AWS Europe"  # Deep-dive dependency analysis for one provider
python main.py --interactive  # ICT risk investigation session
```

---

## Sample Queries

- Which ICT providers support multiple critical functions (concentration risk)?
- Are there any sub-contractor chains that were not disclosed to us?
- Which providers qualify as Critical Third-Party Providers (CTPPs)?
- Generate the DORA Article 28 register with all required fields.

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "AWS Europe",
      "type": "ICTProvider",
      "service": "Cloud Infrastructure",
      "critical": true,
      "ctpp_candidate": true
    },
    {
      "name": "SWIFT",
      "type": "ICTProvider",
      "service": "Payment Messaging",
      "critical": true,
      "ctpp": true
    },
    {
      "name": "Subcontractor Telecom SA",
      "type": "SubContractor",
      "service": "Network",
      "undisclosed": true,
      "high_risk": true
    }
  ],
  "relationships": [
    {
      "source": "OurBank SA",
      "target": "AWS Europe",
      "type": "USES_ICT_SERVICE",
      "critical": true
    },
    {
      "source": "AWS Europe",
      "target": "Subcontractor Telecom SA",
      "type": "SUBCONTRACTS_TO",
      "disclosed_to_bank": false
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

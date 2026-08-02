# 🏠 Loan Portfolio Collateral Network Graph

**Regulation:** EBA LOM (EBA/GL/2020/06) · IFRS 9 ECL · CRR III Credit Risk Mitigation  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps borrowers, loans, collateral assets, and guarantors as a knowledge graph. Detects collateral concentration risk when the same asset secures multiple loans, and models stress scenarios for IFRS 9 impairment.

### Why Graph RAG (Not Standard RAG)?

Two loans can look unrelated but share the same collateral. If that collateral loses value, both loans are affected simultaneously. Graph RAG finds these hidden multi-loan collateral concentrations that standard portfolio views hide in separate systems.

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

**Step 2: Analyse collateral concentration**
```bash
python main.py --collateral 'Industrial Property Frankfurt'
```

**Step 3: Full borrower profile**
```bash
python main.py --borrower 'Müller GmbH'
```

**Step 4: Screen all collateral**
```bash
python main.py --query 'Show all multi-loan collateral'
```


---

## Commands

```bash
python main.py --collateral "Industrial Property Frankfurt"  # All loans secured by this asset, total LTV, stress scenario
python main.py --borrower "Müller GmbH"  # Full borrower credit profile: loans, collateral, guarantors, IFRS 9
python main.py --query "Which collateral assets secure more than one loan?"  # Concentration screening
python main.py --interactive  # Loan portfolio investigation
```

---

## Sample Queries

- Which collateral assets secure multiple loans (concentration risk)?
- What is the combined LTV if commercial property values drop 20%?
- Which loans would move to IFRS 9 Stage 3 in a stress scenario?
- Are there guarantor concentration risks (same guarantor for multiple loans)?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "M\u00fcller GmbH Loan",
      "type": "Loan",
      "amount_eur_mn": 4.5,
      "ifrs9_stage": 2
    },
    {
      "name": "Schmidt AG Loan",
      "type": "Loan",
      "amount_eur_mn": 2.8,
      "ifrs9_stage": 1
    },
    {
      "name": "Industrial Property Frankfurt",
      "type": "Collateral",
      "value_eur_mn": 6.2,
      "ltv_pct": 72
    }
  ],
  "relationships": [
    {
      "source": "M\u00fcller GmbH Loan",
      "target": "Industrial Property Frankfurt",
      "type": "SECURED_BY"
    },
    {
      "source": "Schmidt AG Loan",
      "target": "Industrial Property Frankfurt",
      "type": "SECURED_BY",
      "rank": "Second charge"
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

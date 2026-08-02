# ⚡ Quick Start — 5 Minutes to First Result

## Standard RAG (DORA Assistant)
```bash
git clone https://github.com/YOUR_USERNAME/eu-fintech-ai-projects.git
cd eu-fintech-ai-projects
python -m venv venv && source venv/bin/activate
pip install openai chromadb sentence-transformers requests pypdf python-dotenv
export OPENAI_API_KEY="sk-..."
cd standard-rag/01-dora-compliance-assistant
python main.py --query "What are DORA's incident reporting deadlines?"
```

## Graph RAG (AML Ownership)
```bash
pip install networkx openai python-dotenv
cd graph-rag/03-aml-ownership-graph
python main.py --trace "EuroTech SA"
```

## With Ollama (Free, Private)
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull mistral
python main.py --llm ollama --model mistral --interactive
```

## GitHub Actions (Zero local install)
1. Fork repo → Settings → Secrets → `OPENAI_API_KEY`
2. Actions tab → Pick any workflow → Run workflow

cat > README.md <<'EOF'
# GridWise LLM — BUP CSE Fest 2026 Preliminary

LLM-assisted 24-hour campus energy optimizer. Operator notes are interpreted into structured directives, validated by deterministic guardrails, then passed to a MILP optimizer that minimizes grid electricity cost.

**Live endpoint**: https://bup-hackathon-preli.onrender.com

## Architecture
operator_notes → LLM interpreter (with rule-based fallback) → guardrail validator → MILP optimizer (PuLP/CBC) → JSON response

## Requirements
- Python 3.11+
- Docker (optional)
- OpenAI API key (optional — fallback exists)

## Environment Variables
| Name | Required | Description |
|---|---|---|
| OPENAI_API_KEY | No | If missing, rule-based fallback is used |
| MODEL_NAME | No | Default: `gpt-4o-mini` |
| PORT | No | Default: 8000 |

## Local Setup
```bash
git clone https://github.com/monoartarek/bup-hackathon-preli.git
cd bup-hackathon-preli
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "OPENAI_API_KEY=sk-placeholder" > .env
python -m uvicorn app:app --host 0.0.0.0 --port 8000

# 🟡 llm-ai-testing-framework

> **Level: Medium** | Language: Python | Framework: pytest | Focus: LLM Quality Assurance | Tools: OpenAI API · Pydantic · DeepEval

A Python pytest framework for testing AI/LLM-powered applications — validating response quality, detecting hallucinations, testing prompt injection resistance, and running regression tests across prompt changes.

Based on real AI chatbot QA experience from testing NLP/AI features at **Medina Technology** and **Universal Technologies**.

![CI](https://github.com/Tanvir-Ru/llm-ai-testing-framework/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-7.x-0A9EDC)
![OpenAI](https://img.shields.io/badge/OpenAI-API-412991?logo=openai)

---

## 📁 Project Structure

```
llm-ai-testing-framework/
├── src/
│   ├── clients/
│   │   ├── openai_client.py       # OpenAI API wrapper
│   │   └── mock_llm_client.py     # Offline mock for CI
│   ├── validators/
│   │   ├── response_validator.py  # Format, length, schema checks
│   │   ├── hallucination_detector.py
│   │   └── safety_checker.py      # PII, toxic content
│   └── utils/
│       ├── token_counter.py
│       └── test_data_loader.py
├── tests/
│   ├── unit/
│   │   ├── test_response_validator.py
│   │   └── test_hallucination_detector.py
│   ├── integration/
│   │   ├── test_chat_completions.py
│   │   ├── test_prompt_injection.py
│   │   └── test_response_quality.py
│   └── contract/
│       └── test_api_schema.py
├── fixtures/
│   ├── conftest.py
│   ├── golden_answers.json        # Expected LLM outputs
│   ├── test_prompts.json
│   └── injection_payloads.json
├── reports/
├── .github/workflows/
│   └── ci.yml
├── pytest.ini
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.11 | Language |
| pytest | Test runner |
| openai | Official OpenAI SDK |
| Pydantic | Response schema validation |
| tiktoken | Token counting & cost estimation |
| DeepEval | LLM evaluation metrics |
| python-dotenv | Env config |
| pytest-html | HTML reports |

---

## ⚙️ Setup

```bash
git clone https://github.com/Tanvir-Ru/llm-ai-testing-framework.git
cd llm-ai-testing-framework

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Run offline (mock mode — no API key needed)
pytest tests/unit/ -v

# Run full suite (requires OpenAI key)
pytest -v

# Run with HTML report
pytest --html=reports/report.html --self-contained-html
```

---

## 🔑 Key Features

- ✅ **Response format validation** — JSON schema, field presence, type checks
- 🧠 **Hallucination detection** — fact-checking against known ground truth
- 🛡️ **Prompt injection resistance** — 20+ attack payloads tested
- 🔁 **Prompt regression testing** — golden answer comparison
- 💰 **Token cost assertions** — alerts if response exceeds token budget
- 🏃 **Offline CI mode** — mock LLM client needs no API key

---

## 🧑‍💻 Author

**Tanvir Hossain** — Senior QA Engineer
📧 iamtanvir.cse@gmail.com | 🔗 [LinkedIn](https://linkedin.com/in/tanvir-hossain)

> *Patterns from testing AI chatbot NLP features at Medina Technology and Universal Technologies.*

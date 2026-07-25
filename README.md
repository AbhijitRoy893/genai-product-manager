# 🛒 GenAI Product Manager

A product catalog management system with a **Groq-powered LLM assistant** that answers natural-language questions grounded in your live inventory. Built with a clean, layered Python architecture, SQLite persistence, and a Gradio UI.

> Originally started as a simple in-memory CRUD script, rebuilt with production-style practices: validation, persistence, error handling, logging, and tests.

---

## ✨ Features

- **Full CRUD** — add, view, search, update, and delete products
- **GenAI Assistant** — ask questions like *"What's the cheapest laptop?"* or *"Compare the Smart TV and Monitor"* and get answers grounded in the actual catalog (via Groq's `llama-3.3-70b-versatile`)
- **Persistent storage** — SQLite instead of an in-memory dict, so data survives restarts
- **Input validation** — Pydantic models reject bad data with clear error messages instead of silent failures
- **Secure by default** — API keys are loaded from environment variables, never hardcoded
- **Tested** — unit test suite covering the service layer with `pytest`
- **Logged** — structured logging for every mutating operation

---

## 🏗️ Architecture

```
genai-product-manager/
├── app/
│   ├── config.py         # Environment-based settings
│   ├── database.py       # SQLite connection & schema
│   ├── models.py         # Pydantic validation models
│   ├── services.py       # Business logic (CRUD), decoupled from UI/DB driver
│   ├── ai_assistant.py   # Groq LLM integration with catalog-grounded prompting
│   └── main.py           # Gradio UI — entry point
├── tests/
│   └── test_services.py  # Unit tests (isolated temp DB per test)
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The project follows a simple layered design:

```
UI (Gradio)  →  Service layer (business rules)  →  Database (SQLite)
                          ↓
                  AI Assistant (Groq API)
```

This separation means the service layer can be tested without any UI or network calls, and the UI could be swapped for a REST API (FastAPI) or CLI without touching business logic.

---

## 🚀 Getting Started

### 1. Clone and set up a virtual environment

```bash
git clone https://github.com/<your-username>/genai-product-manager.git
cd genai-product-manager
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure your API key

```bash
cp .env.example .env
```

Get a free API key from [console.groq.com](https://console.groq.com), then add it to `.env`:

```
GROQ_API_KEY=your_key_here
```

### 3. Run the app

```bash
python -m app.main
```

Gradio will print a local URL (e.g. `http://127.0.0.1:7860`) — open it in your browser.

### 4. Run the tests

```bash
pytest -v
```

---

## 🖥️ Usage

1. Click **Load Sample Data** to seed the catalog with 20 sample electronics products.
2. Use the **Add / Search / Update / Delete** tabs to manage products.
3. Go to the **Ask AI** tab and ask questions such as:
   - "What's the most expensive item in the catalog?"
   - "Recommend a budget-friendly laptop alternative."
   - "Compare the Smart Watch and Power Bank."

The assistant is given the current catalog as context on every request, so its answers stay accurate even as you add or remove products.

---

## 🔒 Security Notes

- API keys are **never** committed — `.env` is git-ignored, and `.env.example` only holds placeholders.
- All user input is validated through Pydantic before touching the database.
- SQL queries use parameterized statements (no string-formatted SQL), preventing SQL injection.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI | [Gradio](https://gradio.app) |
| GenAI | [Groq API](https://groq.com) (`llama-3.3-70b-versatile`) |
| Validation | [Pydantic](https://docs.pydantic.dev) |
| Persistence | SQLite (built into Python) |
| Testing | pytest |

---

## 🗺️ Possible Future Improvements

- Swap Gradio for a FastAPI backend + React frontend for a full-stack version
- Add authentication for multi-user support
- Add streaming responses for the AI assistant
- Add pagination for large catalogs
- Dockerize for one-command deployment

---

## 📄 License

MIT — free to use, modify, and share.

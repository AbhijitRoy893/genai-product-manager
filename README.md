# 🛒 GenAI Product Manager

A product catalog management system with a **GenAI assistant** that answers natural-language questions grounded in your live inventory — built with a clean, layered Python architecture, SQLite persistence, and a Gradio UI.

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Gradio](https://img.shields.io/badge/UI-Gradio-orange)](https://gradio.app)
[![Groq](https://img.shields.io/badge/LLM-Groq%20API-purple)](https://groq.com)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)](#-testing)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](#-license)

> Started as a simple in-memory CRUD script and rebuilt with production-style practices: input validation, persistent storage, layered architecture, structured logging, and automated tests.

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Demo](#-demo)
- [Architecture](#️-architecture)
- [Tech Stack](#️-tech-stack)
- [Getting Started](#-getting-started)
- [Usage](#-usage)
- [Testing](#-testing)
- [Security](#-security)
- [Project Structure](#-project-structure)
- [Roadmap](#️-roadmap)
- [License](#-license)

---

## 🔎 Overview

**GenAI Product Manager** is a full CRUD product catalog application with an integrated LLM assistant. Instead of just storing and retrieving products, users can *ask questions in plain English* — "What's the cheapest laptop?", "Compare the Smart Watch and Power Bank" — and get answers grounded in the actual, live catalog data via the Groq API.

The project is deliberately structured the way a small production service would be: a service layer isolated from the database and UI, validated inputs, typed models, and a test suite — rather than one flat script.

---

## ✨ Features

- 🗂️ **Full CRUD** — add, view, search, update, and delete products
- 🤖 **GenAI Assistant** — LLM-powered Q&A grounded in the current catalog (lightweight retrieval-augmented prompting)
- 💾 **Persistent storage** — SQLite instead of an in-memory dict; data survives restarts
- ✅ **Input validation** — Pydantic models reject bad data with clear, specific error messages
- 🔐 **Secure by default** — API keys loaded from environment variables, never hardcoded
- 🧪 **Tested** — unit test suite covering the service layer, isolated per test
- 📝 **Logged** — structured logging on every mutating operation

---

## 🖼️ Demo

**Catalog view** — full CRUD product listing:

![Catalog View](docs/catalog-view.png)

**GenAI Assistant** — answers grounded in the live catalog:

![AI Assistant](docs/ai-assistant.png)

---

## 🏗️ Architecture

```
   UI (Gradio)
        │
        ▼
  Service Layer   ──────►  AI Assistant (Groq API)
   (business rules)         catalog-grounded prompting
        │
        ▼
  SQLite Database
```

The service layer contains all business logic and has no knowledge of the UI or the specific database driver. This means:

- It can be unit tested without a UI or network calls
- The Gradio UI could be swapped for a REST API or CLI without touching business logic
- The database could be swapped (e.g. for MySQL/PostgreSQL) by changing `database.py` alone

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

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- A free [Groq API key](https://console.groq.com/keys)

### 1. Clone the repository

```bash
git clone https://github.com/AbhijitRoy893/genai-product-manager.git
cd genai-product-manager
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

```bash
cp .env.example .env
```

Open `.env` and add your key:

```
GROQ_API_KEY=your_key_here
```

### 5. Run the app

```bash
python -m app.main
```

Gradio will print a local URL (e.g. `http://127.0.0.1:7860`) — open it in your browser.

---

## 🖥️ Usage

1. Click **Load Sample Data** to seed the catalog with 20 sample electronics products.
2. Use the **Add / Search / Update / Delete** tabs to manage products.
3. Go to **Ask AI** and try questions like:
   - *"What's the most expensive item in the catalog?"*
   - *"Recommend a budget-friendly laptop alternative."*
   - *"Compare the Smart Watch and Power Bank."*

The assistant receives the current catalog as context on every request, so answers stay accurate as products are added or removed.

---

## 🧪 Testing

Run the unit test suite:

```bash
pytest -v
```

Each test runs against an isolated, temporary SQLite database, so tests never touch real data or interfere with each other.

---

## 🔒 Security

- API keys are **never** committed — `.env` is git-ignored; `.env.example` only holds placeholders
- All user input is validated through Pydantic before touching the database
- SQL queries use parameterized statements — no string-formatted SQL, no injection risk

---

## 📁 Project Structure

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

---

## 🗺️ Roadmap

- [ ] Swap Gradio for a FastAPI backend + React frontend
- [ ] Add authentication for multi-user support
- [ ] Stream AI responses token-by-token
- [ ] Add pagination for large catalogs
- [ ] Dockerize for one-command deployment
- [ ] Optional MySQL/PostgreSQL backend

---

## 📄 License

Distributed under the MIT License. Free to use, modify, and share.

---

<p align="center">Built with Python, Gradio, and the Groq API.</p>

## 👨🏻‍💻 Author

**Abhijit Roy**

**⭐ If this helped you, consider starring the repo — it helps a lot!**

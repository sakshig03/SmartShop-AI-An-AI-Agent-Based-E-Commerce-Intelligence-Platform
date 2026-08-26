# 🛍️ SmartShop AI v3.0 — Enterprise Multi-Agent E-Commerce Intelligence Platform

A production-quality AI project built with **Python**, **LangChain**, **LangGraph**, **SQLite**, **ChromaDB**, **Streamlit**, and **Plotly**.

---

## 🏗️ Architecture

```
                    USER
                      │
                      ▼
          Streamlit Chat Interface (app/chatbot.py)
                      │
                      ▼
              LangGraph Workflow (agent/graph/)
                      │
                      ▼
               👑 CEO AGENT
          (Intent · Category · Budget · Platforms · Flags)
                      │
                      ▼
             👔 SUPERVISOR AGENT
                (Keyword-based Routing — No LLM)
        ┌────────┬────────┬────────┬────────┐
        ▼        ▼        ▼        ▼        ▼
  Electronics  Fashion  Beauty  Analytics  Knowledge
   Manager    Manager  Manager  Manager    Manager
        │        │        │        │          │
        ▼        ▼        ▼        ▼          ▼
    Amazon    Ajio    Nykaa  Forecast    RAG Agent
   Flipkart  Myntra  Review  Viz Agent
                      │
                      ▼
                Services Layer
             (SQLite · XGBoost · LSTM · ChromaDB)
```

---

## 📁 Project Structure

```
SmartShop_AI/
├── app/                        ← Streamlit UI (no business logic)
│   ├── chatbot.py              ← Main entry point
│   ├── sidebar.py              ← Platform/settings panel
│   └── components/
│       ├── charts.py           ← Plotly chart renderer
│       ├── cards.py            ← Product cards (glassmorphism)
│       ├── tables.py           ← DataFrame table
│       └── metrics.py          ← KPI metric cards
│
├── agent/
│   ├── ceo/
│   │   ├── ceo_agent.py        ← LangGraph node (LLM)
│   │   ├── prompt.py           ← CEO system prompt
│   │   └── output_models.py    ← CEOPlan Pydantic model
│   │
│   ├── supervisor/
│   │   ├── supervisor.py       ← LangGraph node (no LLM)
│   │   └── router.py           ← Keyword → Manager mapping
│   │
│   ├── managers/
│   │   ├── electronics_manager.py
│   │   ├── fashion_manager.py
│   │   ├── beauty_manager.py
│   │   ├── analytics_manager.py
│   │   └── knowledge_manager.py
│   │
│   ├── employees/
│   │   ├── amazon/             ← Amazon search agent
│   │   ├── flipkart/           ← Flipkart search agent
│   │   ├── ajio/               ← Ajio search agent
│   │   ├── myntra/             ← Myntra search agent
│   │   ├── nykaa/              ← Nykaa search agent
│   │   ├── review_agent.py     ← Sentiment analysis
│   │   ├── forecast_agent.py   ← LSTM price forecasting
│   │   ├── fair_price_agent.py ← XGBoost fair price
│   │   ├── visualization_agent.py ← Plotly charts
│   │   └── rag_agent.py        ← ChromaDB RAG
│   │
│   └── graph/
│       ├── state.py            ← SmartShopState TypedDict
│       ├── graph_builder.py    ← Full LangGraph compilation
│       └── conditional_edges.py
│
├── services/                   ← Service layer (SQLite only, no LLM)
│   ├── search_service.py       ← Central product search
│   ├── amazon_service.py
│   ├── flipkart_service.py
│   ├── review_service.py
│   ├── forecast_service.py
│   ├── fair_price_service.py
│   └── chart_service.py
│
├── rag/
│   ├── rag_chain.py            ← RAG pipeline
│   ├── retriever.py            ← ChromaDB retriever
│   └── prompt_templates.py
│
├── database/
│   ├── smartshop.db            ← SQLite database (~60k products)
│   ├── schema.sql              ← Table definitions
│   └── seed.py                 ← Seed script
│
├── synthetic_data/             ← Platform data generators
│   ├── flipkart_generator.py
│   ├── ajio_generator.py
│   ├── myntra_generator.py
│   └── nykaa_generator.py
│
├── config/settings.py          ← Centralised config
├── utils/helpers.py            ← Shared utilities
└── tests/                      ← Unit tests (17 tests)
```

---

## 🚀 Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY (free at console.groq.com)
```

### 3. Run the App
```bash
TF_ENABLE_ONEDNN_OPTS=0 CUDA_VISIBLE_DEVICES=-1 PYTHONPATH=. streamlit run app/chatbot.py
```

### 4. Run Tests
```bash
PYTHONPATH=. python3 -m unittest tests.test_supervisor tests.test_ceo tests.test_services -v
```

### 5. Seed Database (optional — already seeded)
```bash
PYTHONPATH=. python3 database/seed.py
```

---

## 🎯 What You Can Ask

| Query | Manager | Agents |
|-------|---------|--------|
| Find HP laptop under 60000 | Electronics | Amazon, Flipkart |
| Best running shoes on Myntra | Fashion | Myntra |
| Best moisturizer on Nykaa | Beauty | Nykaa |
| Show price trend for Samsung | Analytics | Forecast, Viz |
| Is the iPhone price fair? | Electronics | FairPrice |
| Compare Samsung vs Apple phones | Electronics | Amazon, Flipkart |

---

## 🔧 Architecture Principles

| Rule | Implementation |
|------|---------------|
| CEO: orchestration only | ✅ LLM extracts intent/flags |
| Supervisor: routing only | ✅ Keyword-based, no LLM |
| Managers: planning only | ✅ No SQL, no LLM |
| Employees: one responsibility | ✅ One platform per agent |
| Services: data access only | ✅ SQLite/ML/ChromaDB |
| UI: presentation only | ✅ No business logic |

---

## 🛠️ Tech Stack

- **LangGraph** — Agent orchestration & state machine
- **LangChain + Groq** — LLM (openai/gpt-oss-120b)
- **SQLite** — Product database (60,000+ records)
- **ChromaDB** — Vector store for RAG
- **XGBoost** — Fair price prediction
- **LSTM / TensorFlow** — Price forecasting
- **Streamlit** — Chat UI with real-time trace
- **Plotly** — Interactive charts
- **Pydantic** — Structured LLM output

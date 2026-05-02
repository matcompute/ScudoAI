# ScudoAI

**EU AI Act Governance and Compliance Platform**

ScudoAI is a full-stack web application that helps organizations register, assess, and document their AI systems for compliance with the [EU AI Act](https://artificialintelligenceact.eu/) (Regulation 2024/1689). It leverages Google Gemini to automate risk classification, bias interpretation, and the generation of Annex IV technical documentation.

---

## Key Features

| Module | Description |
|---|---|
| **AI Model Registry** | Register and manage AI systems with metadata (type, framework, purpose, accuracy) |
| **Risk Assessment** | Automated EU AI Act risk classification (Unacceptable / High / Limited / Minimal) powered by Gemini |
| **Bias Detection** | Statistical fairness metrics (SPD, Equalized Odds, Disparate Impact) with AI-generated interpretation |
| **Compliance Reports** | Full Annex IV technical documentation generation covering Articles 9-15 |
| **Drift Monitoring** | Track model performance degradation with configurable alert thresholds |
| **Human Oversight Log** | Record and audit human review decisions per Article 14 requirements |
| **Dashboard** | Real-time overview of compliance score, risk distribution, and alerts |

---

## Architecture

```
ScudoAI/
├── backend/                      # Python / FastAPI
│   ├── app/
│   │   ├── main.py               # Application entry point, CORS, router registration
│   │   ├── config.py             # Environment configuration (JWT, Gemini, DB)
│   │   ├── database.py           # SQLAlchemy engine and session management
│   │   ├── models/               # 8 SQLAlchemy ORM models
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── routers/              # 8 API routers (auth, dashboard, models, risk, bias, compliance, drift, oversight)
│   │   ├── services/
│   │   │   └── gemini_service.py # Google Gemini API integration (risk analysis, bias interpretation, report generation)
│   │   └── utils/
│   │       └── security.py       # JWT authentication, bcrypt password hashing
│   └── requirements.txt
└── frontend/                     # React 18 / TypeScript / Vite
    ├── src/
    │   ├── App.tsx               # Routing and authentication guards
    │   ├── index.css             # Design system (dark theme, EU-inspired palette)
    │   ├── api/client.ts         # Axios HTTP client with JWT interceptor
    │   ├── contexts/AuthContext.tsx
    │   ├── components/Layout.tsx  # Sidebar navigation
    │   └── pages/
    │       ├── LoginPage.tsx
    │       ├── DashboardPage.tsx  # Stats, risk charts (Recharts)
    │       ├── ModelsPage.tsx     # Model registry with create/list
    │       └── ModelDetailPage.tsx # 6-tab detail view (Overview, Risk, Bias, Compliance, Drift, Oversight)
    └── package.json
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10, FastAPI, SQLAlchemy, Pydantic v2 |
| Frontend | React 18, TypeScript, Vite, Recharts |
| AI/LLM | Google Gemini API (`google-genai` SDK) |
| Auth | JWT (python-jose) + bcrypt |
| Database | SQLite (development), PostgreSQL-ready |
| Styling | Vanilla CSS, Inter font, dark theme |

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 20+
- Google Gemini API key ([Get one here](https://aistudio.google.com/apikey))

### 1. Clone the repository

```bash
git clone https://github.com/matcompute/ScudoAI.git
cd ScudoAI
```

### 2. Configure environment

Create a `.env` file in the project root:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Backend setup

```bash
cd backend
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

### 5. Open the application

Navigate to `http://localhost:5173` in your browser.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/register` | Create a new account |
| `POST` | `/api/auth/login` | Authenticate and receive JWT |
| `GET` | `/api/auth/me` | Get current user profile |
| `GET` | `/api/dashboard/summary` | Dashboard metrics |
| `POST` | `/api/models` | Register an AI model |
| `GET` | `/api/models` | List all models |
| `GET` | `/api/models/{id}` | Get model details |
| `PUT` | `/api/models/{id}` | Update model |
| `DELETE` | `/api/models/{id}` | Delete model |
| `POST` | `/api/models/{id}/risk` | Run Gemini risk assessment |
| `GET` | `/api/models/{id}/risk` | List risk assessments |
| `POST` | `/api/models/{id}/bias` | Run bias detection |
| `GET` | `/api/models/{id}/bias` | List bias reports |
| `POST` | `/api/models/{id}/compliance` | Generate compliance report |
| `GET` | `/api/models/{id}/compliance` | List compliance reports |
| `POST` | `/api/models/{id}/drift` | Log drift record |
| `GET` | `/api/models/{id}/drift` | List drift records |
| `POST` | `/api/models/{id}/oversight` | Log oversight decision |
| `GET` | `/api/models/{id}/oversight` | List oversight logs |

Interactive API documentation is available at `http://localhost:8000/docs` (Swagger UI).

---

## How It Works

ScudoAI is **not** an AI system itself — it is a **governance tool** that uses Google Gemini as an assistant to help compliance teams manage their AI portfolio. The workflow:

1. **Register** your AI system with its purpose, type, framework, and training data description.
2. **Assess risk** — Gemini analyzes the system against EU AI Act classification rules (Articles 5-7, Annex III) and returns a risk level with cited reasoning.
3. **Detect bias** — Statistical fairness metrics are computed and Gemini interprets the results in plain language, identifying affected groups and mitigation strategies.
4. **Generate documentation** — Gemini produces a full Annex IV technical documentation report (Articles 9-15) with the correct date, organization name, and preparer details.
5. **Monitor and audit** — Track model drift over time and maintain a human oversight log as required by Article 14.

---

## EU AI Act Coverage

| Article | Requirement | ScudoAI Module |
|---|---|---|
| Art. 6-7 | Risk classification | Risk Assessment |
| Art. 9 | Risk management system | Risk Assessment + Compliance Report |
| Art. 10 | Data governance | Bias Detection + Compliance Report |
| Art. 11 | Technical documentation | Compliance Report (Annex IV) |
| Art. 13 | Transparency | Explainability (XAI) |
| Art. 14 | Human oversight | Oversight Log |
| Art. 15 | Accuracy and robustness | Drift Monitoring |

---

## Screenshots

### Dashboard
The main dashboard provides a real-time overview of registered AI models, compliance scores, active drift alerts, and risk distribution charts.

### Model Detail
Each model has a 6-tab interface: Overview, Risk Assessment, Bias Detection, Compliance Reports, Drift Monitoring, and Human Oversight.

### Compliance Report
Generated reports include proper document metadata (date, version, organization, preparer) and cover all six Annex IV sections with EU AI Act article references.

---

## License

This project is proprietary software developed by [Tiruye Mulat Ayinet](https://github.com/matcompute).

---

## Contact

- **Developer**: Tiruye Mulat Ayinet
- **GitHub**: [github.com/matcompute](https://github.com/matcompute)
- **LinkedIn**: [linkedin.com/in/mulat1221](https://www.linkedin.com/in/mulat1221)

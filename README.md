# AutoReviewer & CI Copilot

An Inventory Management Web Application and REST API (FastAPI + SQLite) protected by an end-to-end automated software quality-gate pipeline: a local pre-commit secret and syntax scanner, multi-stage GitHub Actions CI with an 80% branch-coverage gate, an LLM-powered pull request reviewer with offline rule-based fallback, and an automated **Build Doctor** that triages failing CI logs in plain English.

- **Course:** Software Design I
- **Author:** Jay Patel
- **Repository:** https://github.com/JAIPATE/autoreviewer
- **Technical Report:** [docs/AutoReviewer_Software_Design_Report.pdf](docs/AutoReviewer_Software_Design_Report.pdf)

---

## Problem Being Solved

Small businesses and project teams frequently struggle with two parallel challenges:
1. **Manual Inventory Tracking:** Tracking product SKUs, stock quantities, unit pricing, and low-stock thresholds in spreadsheets is error-prone and lacks structured validation.
2. **Slow, Error-Prone Quality Gates:** While writing application code is fast, consistently enforcing code quality—checking for accidentally committed secrets, maintaining test coverage, reviewing pull requests for edge cases, and diagnosing opaque CI build logs—is manual and slow.

**AutoReviewer & CI Copilot** addresses both problems in a single cohesive two-layer software system: a clean Inventory Management application (**Layer A**) safeguarded by an automated DevSecOps quality-gate copilot (**Layer B**).

---

## Main Features

### Layer A — Inventory Management Web Application & REST API
- **Interactive Web Dashboard (`/`):** Real-time KPI summary cards (Total SKUs, Units in Stock, Total Inventory Value, Low/Out-of-Stock Alerts), full CRUD item management, live search and sorting, stock-status badges, client/server validation feedback, live API health indicator, and one-click sample data loading.
- **RESTful Inventory API (`/items`, `/health`):** Full Create, Read (single & paginated list), Update, and Delete operations backed by SQLite via SQLAlchemy 2.0 ORM and validated with Pydantic v2 schemas.
- **Interactive API Documentation (`/docs`, `/redoc`):** Automatically generated OpenAPI 3.1 Swagger UI and ReDoc interfaces.

### Layer B — Automated Quality-Gate & CI Copilot Pipeline
- **Pre-Commit Gate (`scripts/secret_scan.py`):** Git pre-commit hook that blocks staged commits containing hardcoded secrets (AWS keys, private key blocks, API keys, GitHub tokens, hardcoded passwords/tokens) or Python syntax errors.
- **Multi-Stage GitHub Actions CI (`.github/workflows/ci.yml`):** Automatically runs `ruff` linting, `pytest` unit/integration tests with an enforced **80% branch+statement coverage gate**, and a Docker image build + container `/health` smoke test.
- **AI Pull Request Reviewer (`scripts/ai_review.py` & `.github/workflows/ai-review.yml`):** Inspects pull request diffs and posts structured review comments via the Anthropic Messages API, seamlessly falling back to an offline rule-based static analyzer (`scripts/analysis.py`) when no API key is configured.
- **Build Doctor (`scripts/build_doctor.py`):** Triggered automatically when a PR CI run fails; extracts relevant error lines from `ci.log` and posts a concise plain-English root-cause explanation and suggested fix directly to the pull request.

---

## Technologies Used

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.12 | Core backend and automation scripts |
| **Web Framework** | FastAPI 0.115.6 & Uvicorn 0.34.0 | ASGI REST API, OpenAPI docs, static web dashboard hosting |
| **Data Validation** | Pydantic 2.10.4 | Strict request/response schema validation |
| **Database & ORM** | SQLite & SQLAlchemy 2.0.36 | Persistent relational storage and typed ORM mapping |
| **Frontend UI** | HTML5, CSS3, Vanilla JavaScript (ES6+) | Zero-dependency responsive Inventory Manager dashboard |
| **Testing & Coverage** | Pytest 8.3.4, pytest-cov 6.0.0, HTTPX 0.28.1 | Automated unit/integration testing with 80% branch-coverage gate |
| **Linting** | Ruff 0.8.4 | Fast static style, import, and bugbear checks (`E`, `F`, `I`, `B`) |
| **Containerization** | Docker & Docker Compose | Multi-stage non-root production container build |
| **CI/CD & AI** | GitHub Actions, Anthropic Messages API (stdlib `urllib`) | Automated CI, PR review comments, and Build Doctor triage |

---

## Prerequisites and Dependencies

- **Python 3.11 or 3.12+** (recommended: Python 3.12)
- **Git** (for cloning and optional pre-commit hook setup)
- **Docker Desktop** *(optional, only required for containerized execution)*
- **Anthropic API Key** *(optional, only needed for LLM-powered PR review and Build Doctor; offline rule-based fallback works with no key)*

All Python dependencies are declared in [`requirements.txt`](requirements.txt) (runtime) and [`requirements-dev.txt`](requirements-dev.txt) (runtime + testing & linting).

---

## Installation and Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/JAIPATE/autoreviewer.git
cd autoreviewer
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements-dev.txt
```

### 4. (Optional) Enable the Local Pre-Commit Security & Syntax Gate
```bash
sh scripts/install_hooks.sh
```
*(On Windows PowerShell without Git Bash, copy `scripts\hooks\pre-commit` to `.git\hooks\pre-commit`.)*

---

## Step-by-Step Execution Instructions

### Option A: Run Locally with Uvicorn
1. Start the FastAPI server from the repository root (with your virtual environment activated):
   ```bash
   uvicorn app.main:app --reload
   ```
2. Open the **Inventory Manager Web UI** in your browser:
   - **Web Dashboard:** [http://localhost:8000](http://localhost:8000)
   - **Swagger Interactive API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc API Reference:** [http://localhost:8000/redoc](http://localhost:8000/redoc)
3. Click **"Load Sample Items"** in the dashboard (or add items manually using the form on the left) to test Create, Read, Search, Sort, Update, and Delete workflows.

### Option B: Exercise the REST API via `curl`
```bash
# 1. Verify API health
curl http://localhost:8000/health

# 2. Create an inventory item
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget","quantity":5,"price":9.99}'

# 3. List items (supports ?skip=0&limit=50)
curl http://localhost:8000/items

# 4. Update item #1
curl -X PUT http://localhost:8000/items/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Premium Widget","quantity":12,"price":14.99}'

# 5. Delete item #1
curl -X DELETE http://localhost:8000/items/1
```

### Option C: Run with Docker Compose
```bash
docker compose up --build
```
The dashboard and API will be available at [http://localhost:8000](http://localhost:8000) with SQLite data persisted in the `api-data` Docker volume.

---

## Running Tests and Quality Checks

### Run the Automated Test Suite (with 80% Coverage Gate)
```bash
pytest -v
```
Pytest automatically measures line and branch coverage across `app/` and `scripts/` and fails the build if total coverage drops below **80%**.

### Run the Static Linter
```bash
ruff check .
```

### Test the Pre-Commit Scanner Directly
```bash
python -m scripts.secret_scan
```

---

## Test / Sample Account Details

**No login or user account is required** to use the Inventory Manager Web UI or REST API.
- The SQLite database (`data/app.db`) is created automatically on startup.
- For quick testing and demonstrations, click **"Load Sample Items"** in the left panel of the web dashboard to populate six realistic inventory SKUs covering *In Stock*, *Low Stock*, and *Out of Stock* states.
- For GitHub Actions AI features, no external account is required to run the offline rule-based fallback. To enable live LLM reviews, add an `ANTHROPIC_API_KEY` repository secret under **Settings → Secrets and variables → Actions**.

---

## User Interface & Screenshots

### Inventory Manager Web Dashboard (`/`)
The web dashboard provides an immediate overview of inventory health via four live KPI cards (Total SKUs, Units in Stock, Total Inventory Value, and Low/Out-of-Stock Alerts), an interactive Create/Update item form with inline validation, a searchable and sortable catalog table with status badges, and quick access to API health and documentation.

![Inventory Manager Web Dashboard](docs/screenshots/dashboard.png)

### Interactive OpenAPI / Swagger UI (`/docs`)
FastAPI automatically publishes a live OpenAPI specification at `/docs`, allowing developers and evaluators to inspect schemas and execute `GET`, `POST`, `PUT`, and `DELETE` requests directly from the browser.

![Swagger UI API Documentation](docs/screenshots/swagger-ui.png)

---

## Repository Structure

```text
autoreviewer/
├── .github/workflows/
│   ├── ai-review.yml          # Automated PR review workflow (LLM + offline fallback)
│   └── ci.yml                 # Lint, pytest (80% coverage), Build Doctor, Docker smoke test
├── app/
│   ├── static/
│   │   ├── app.js             # Frontend state, Fetch API CRUD, search/sort, toasts
│   │   ├── index.html         # Inventory Manager dashboard markup
│   │   └── styles.css         # Responsive UI stylesheet
│   ├── database.py            # SQLAlchemy engine, session factory, Base class
│   ├── main.py                # FastAPI routes, lifespan startup, static UI mounting
│   ├── models.py              # SQLAlchemy ORM Item model
│   └── schemas.py             # Pydantic validation schemas (ItemCreate/Update/Out)
├── docs/
│   ├── screenshots/           # Captured Web UI and Swagger UI screenshots
│   └── AutoReviewer_Software_Design_Report.pdf
├── scripts/
│   ├── hooks/pre-commit       # Git hook wrapper script
│   ├── ai_review.py           # PR diff reviewer entrypoint
│   ├── analysis.py            # Pure offline secret & risky-pattern analysis helpers
│   ├── build_doctor.py        # CI log failure extractor and PR triage bot
│   ├── install_hooks.sh       # Installs pre-commit hook into .git/hooks
│   ├── llm.py                 # Stdlib-only Anthropic & GitHub REST API client
│   └── secret_scan.py         # Staged-file secret & Python syntax gate
├── tests/
│   ├── conftest.py            # Isolated in-memory SQLite pytest fixture
│   ├── test_api.py            # API CRUD, validation, boundary, and UI tests
│   └── test_scripts.py        # Secret scanner, diff parser, and heuristic review tests
├── Dockerfile                 # Multi-stage non-root container build
├── docker-compose.yml         # Local containerized runtime with persistent volume
├── LICENSE                    # MIT License
├── pyproject.toml             # Ruff, pytest, and coverage configuration
├── requirements.txt           # Runtime Python dependencies
└── requirements-dev.txt       # Development, testing, and linting dependencies
```

---

## Enabling AI Features on GitHub

1. Navigate to **Settings → Secrets and variables → Actions → New repository secret** and add `ANTHROPIC_API_KEY`.
2. Navigate to **Settings → Branches → Add branch protection rule** for `main`: require pull requests and require the `test` and `docker` status checks to pass before merging.
3. Open a pull request. `AI PR Review` comments on the diff automatically; any failing CI check triggers `Build Doctor` to explain the failure on the PR.

---

## License & Third-Party Acknowledgements

This project is released under the [MIT License](LICENSE). It builds on open-source libraries including FastAPI (MIT), SQLAlchemy (MIT), Pydantic (MIT), Uvicorn (BSD-3-Clause), Pytest (MIT), HTTPX (BSD-3-Clause), and Ruff (MIT). AI coding assistance tools were utilized responsibly during development, documentation, and verification in accordance with course academic integrity guidelines.

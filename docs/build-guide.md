# Build guide: phases 0 and 1

This is the "how" for [roadmap.md](roadmap.md). Each step tells you **what to build**, **which library and which functions to use**, and **how to check it works**. It never gives the code.
Each step then has a **Code** part: the full code and a line-by-line explanation. Try first, then read it when you're blocked or to compare.

**How to work on each step:**
1. Read the goal and the hints.
2. Write the code yourself. Search the names given in the hints when you need to.
3. Run the check.
4. Only then read the **Code** part, and compare.

Run commands from the `TenderRadar` folder in a PowerShell terminal (IntelliJ: View → Tool Windows → Terminal).

> **Red imports in IntelliJ?** Either the library isn't installed (`uv add <library>`), or IntelliJ isn't using the project's `.venv` (see step 0.2).

### Python reading kit (used in every file below)
| Python | Meaning | Java |
|---|---|---|
| `from x import Y` | Import class/function `Y` from module `x` (a module = one `.py` file) | `import x.Y;` |
| `name: str` | A type hint: "this is a string". Python doesn't enforce it, mypy checks it | `String name;` |
| `str \| None` | Either a string or nothing | `@Nullable String` / `Optional<String>` |
| `def f(a: int) -> str:` | A function that takes an int and returns a string | `String f(int a)` |
| `@something` above a def/class | A decorator: wraps or registers the function | Annotations (`@Bean`, `@GetMapping`) |
| `with X() as x:` | Opens x, closes it automatically at the end of the block | try-with-resources |
| `yield` | Hands out one value and pauses the function there | An `Iterator`, written as a loop |
| `f"date {d}"` | String with `{expressions}` inside | `String.format` / `"date " + d` |
| `dict[str, Any]` | A map from string to anything (JSON objects become this) | `Map<String, Object>` |
| `self` | The current object, always written as the first parameter | `this` |
| `__init__` | The constructor | Constructor |

---

# Phase 0. Project skeleton
**Why this phase:** before any feature, we need an app that starts, connects to its database, and is tested and checked automatically. Every feature from now on plugs into this skeleton, so it's built once, properly. At the end of the phase the app does nothing useful yet, but everything around it works.

## Step 0.1 Install uv
**Why:** Every Python project needs its own set of libraries and versions, separate from other projects. uv manages that, like Maven. Without it, libraries go into your global Python (what `pip install` did) and projects end up fighting over versions.
**Goal:** have the tool that manages Python, the virtual environment and the dependencies (≈ Maven + SDKMAN).
```powershell
winget install --id=astral-sh.uv -e
```
**Check:** reopen the terminal, then run `uv --version`.

### Code (step 0.1)
> **Java:** uv = Maven + SDKMAN in one tool. It installs Python versions, creates the **virtual environment** (`.venv`: a private folder holding this project's libraries, like a per-project `~/.m2`), and manages dependencies in `pyproject.toml` (≈ `pom.xml`) and `uv.lock` (exact versions; commit it).

```powershell
winget install --id=astral-sh.uv -e
```
Close and reopen the terminal, then check it: `uv --version`.

## Step 0.2 Create the project and add the libraries
**Why:** We choose, once, every tool and library the project uses, and write them in `pyproject.toml`. Then you, CI and Docker all get exactly the same setup with one command (`uv sync`).
**Goal:** a Python project with a `src/` layout and all the libraries for phases 0–1.

**Do:**
1. Create the project in the current folder: `uv init --package --name tenderradar --python 3.12`. Look at what it created.
2. Add the runtime libraries with `uv add`: `fastapi[standard]`, `sqlalchemy`, `psycopg[binary]`, `alembic`, `httpx`, `pydantic-settings`. Put the names with `[...]` in quotes.
3. Add the development tools with `uv add --dev`: `pytest`, `ruff`, `mypy`.
4. Open `pyproject.toml` and find where uv wrote them (≈ `<dependencies>` in a `pom.xml`).
5. In `pyproject.toml`:
   - turn on the mypy plugin `pydantic.mypy` (section `[tool.mypy]`, key `plugins`);
   - make ruff ignore the `migrations` folder (section `[tool.ruff]`, key `extend-exclude`).
6. Add `.env` and `.idea/` to `.gitignore`.
7. IntelliJ: set the project SDK to the existing environment `TenderRadar\.venv\Scripts\python.exe`. Mark `src` as Sources Root and `tests` as Test Sources Root.

| Library | Role | Java equivalent |
|---|---|---|
| `fastapi[standard]` | Web framework, plus uvicorn (the server) | Spring Web + Tomcat |
| `sqlalchemy` | ORM | JPA / Hibernate |
| `psycopg[binary]` | Postgres driver | JDBC driver |
| `alembic` | Migrations | Flyway |
| `httpx` | HTTP client | `RestTemplate` |
| `pydantic-settings` | Config from environment variables | `@ConfigurationProperties` |

**Check:** a `.venv` folder exists, `uv.lock` exists, and imports aren't red in IntelliJ.

### Code (step 0.2)
```powershell
uv init --package --name tenderradar --python 3.12
```
| Part | Meaning |
|---|---|
| `--package` | An installable app with a `src/` folder (the standard layout for real projects) |
| `--name tenderradar` | The Python package name: lowercase, used in imports (`from tenderradar...`) |
| `--python 3.12` | The Python version for this project |

It creates `pyproject.toml`, `src/tenderradar/__init__.py`, `.python-version`, `.gitignore` and a git repository. Your existing `README.md` is kept.
It also adds a demo `main()` that prints "Hello", and a `tenderradar` command for it. You can leave both.

Add the libraries:
```powershell
uv add "fastapi[standard]" sqlalchemy "psycopg[binary]" alembic httpx pydantic-settings
uv add --dev pytest ruff mypy
```
| Library | Why we need it |
|---|---|
| `fastapi[standard]` | The web framework. `[standard]` also installs **uvicorn** (the web server) and the `fastapi dev` command |
| `sqlalchemy` | The ORM: talks to the database (≈ JPA/Hibernate) |
| `psycopg[binary]` | The Postgres driver (≈ the JDBC driver). `[binary]` = precompiled, nothing to build |
| `alembic` | Database migrations (≈ Flyway) |
| `httpx` | HTTP client to call BOAMP and TED (≈ `RestTemplate`) |
| `pydantic-settings` | Reads config from environment variables (≈ `@ConfigurationProperties`) |
| `pytest`, `ruff`, `mypy` | Tests, lint + format, type checks. `--dev` = only for development (≈ `<scope>test</scope>`) |

Now open `pyproject.toml` and add these lines at the end:
```toml
[tool.mypy]
plugins = ["pydantic.mypy"]

[tool.ruff]
extend-exclude = ["migrations"]
```
- `pydantic.mypy`: teaches mypy how Pydantic classes work. Without it, mypy wrongly reports `Settings()` as missing an argument.
- `extend-exclude`: ruff skips the migration files Alembic generates (they're not written in ruff's style).

**IntelliJ (fixes the red imports):** File → Project Structure → SDKs → `+` → Add Python SDK → Virtualenv Environment → **Existing** → choose `TenderRadar\.venv\Scripts\python.exe`. Then Project → SDK → pick it. Then right-click the `src` folder → Mark Directory as → Sources Root, and `tests` → Test Sources Root.

Add two lines to `.gitignore`: `.env` and `.idea/`.

## Step 0.3 Folders
**Why:** Each folder has one job: API, database, business logic, external calls. When we add a feature, you know where its code goes, and the business logic stays testable without a database or a web server.
**Goal:** the package structure.

**Do:** create the packages `api`, `db`, `domain` and `collector` inside `src/tenderradar/`, plus a `tests/` folder at the root. Each folder needs an **empty `__init__.py`** (that's what makes it a package).

| Folder | Holds | Uses |
|---|---|---|
| `api/` | Routes only | FastAPI |
| `db/` | Tables + repository functions. The only place with SQLAlchemy | SQLAlchemy |
| `domain/` | Business models and rules. No framework | Plain Python |
| `collector/` | BOAMP/TED clients + the job that ties it all together | httpx |
| `tests/` | Tests and fixtures, **outside** `src/` | pytest |

Everything that isn't Python code stays **at the root**, next to `pyproject.toml`: `docker-compose.yml`, `.env`, `alembic.ini`, `migrations/`, `.github/`.

### Code (step 0.3)
Create these folders and **empty** `__init__.py` files (an `__init__.py` file makes a folder a package, like a Java package):
```
src/tenderradar/__init__.py          (already there)
src/tenderradar/api/__init__.py
src/tenderradar/db/__init__.py
src/tenderradar/domain/__init__.py
src/tenderradar/collector/__init__.py
tests/__init__.py
```
> **Rule:** `domain/` never imports FastAPI or SQLAlchemy. It's plain Python, so it's easy to test (≈ keeping JPA annotations out of your domain).

**What goes where:**

| Folder | Holds | Uses | Java equivalent |
|---|---|---|---|
| `api/` | Routes only: read the request, call the code, return JSON | FastAPI | `@RestController` |
| `db/` | Tables (`TenderRow`) and repository functions (`upsert_tenders`). The **only** place that uses SQLAlchemy | SQLAlchemy | `@Entity` + `@Repository` |
| `domain/` | Business models (`Tender`) and rules (matching in Phase 3) | Plain Python only | Entities + business rules |
| `collector/` | `BoampClient` / `TedClient` call the external APIs. `run.py` puts it all together: fetch → map to `Tender` → save through `db/` | httpx | REST clients + a `@Service` |
| `tests/` | Tests and fixtures, **outside** `src/` | pytest | `src/test/java` |

**Outside `src/`, at the project root:** everything that isn't Python code: `docker-compose.yml`, `pyproject.toml`, `uv.lock`, `.env`, `.env.example`, `alembic.ini`, `migrations/`, `.github/`. Later this also includes the `Dockerfile`, `helm/` and `terraform/`.
> **Java:** the same idea as `pom.xml` and `docker-compose.yml` sitting next to `src/`, not inside it. `src/` only contains code that gets packaged.

## Step 0.4 Database in Docker Compose
**Why:** The app needs a database to store tenders. Docker gives you the same Postgres (with pgvector, for the AI search in Phase 5) on your laptop, in CI and in production, without installing anything on Windows.
**Goal:** Postgres with pgvector running on your laptop.

**Do:** write `docker-compose.yml` at the root with one service called `db`:
- image `pgvector/pgvector:pg17`
- the 3 variables that make Postgres create the user, password and database on the first start (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`)
- a port mapping `laptop:container`, where the container port is 5432
- a named volume on `/var/lib/postgresql/data`

**Check:** `docker compose up -d db`, then `docker compose ps` shows `db` as `Up`.

### Code (step 0.4)
File **`docker-compose.yml`** at the project root (next to `pyproject.toml`, not in `src/`):
```yaml
services:
  db:
    image: pgvector/pgvector:pg17
    environment:
      POSTGRES_USER: tenderradar
      POSTGRES_PASSWORD: tenderradar
      POSTGRES_DB: tenderradar
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```
| Line                            | Meaning                                                                                                                                                       |
|---------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `db:`                           | The service name. Other containers reach it at the host name `db`                                                                                             |
| `image: pgvector/pgvector:pg17` | Postgres 17 with the pgvector extension already installed                                                                                                     |
| `environment:`                  | On the **first** start, Postgres creates this user, password and database for you                                                                             |
| `ports: "5432:5432"`            | `laptop port : container port`. Use another left number (e.g. `5433:5432`) if 5432 is already used on your laptop, and then use that number in `DATABASE_URL` |
| `volumes:`                      | The data lives in a named volume, so it survives `docker compose down` (but not `down -v`)                                                                    |

```powershell
docker compose up -d db
docker compose ps
```
`up -d` starts it in the background; `ps` should show `db` as `Up`.

## Step 0.5 Config
**Why:** The app connects to a different database on your laptop, in CI and on Kubernetes. Reading the settings from environment variables means the same code everywhere, with different values, and no password in the code.
**Goal:** read the database URL from the environment, typed, and fail at startup if it's missing.

**Do:**
1. Create `.env` with a `DATABASE_URL` variable. Format: `postgresql+psycopg://USER:PASSWORD@localhost:LEFT_PORT/DATABASE`, using the values from step 0.4.
2. Create `.env.example`: the same keys with fake values (this one is committed).
3. In `src/tenderradar/config.py`:
   - a class `Settings` that **extends `BaseSettings`** (from `pydantic_settings`);
   - one required field for the URL. In Pydantic, a field is declared as `name: type`, and the name must match the variable (case doesn't matter);
   - tell it to also read the `.env` file: `model_config` with `SettingsConfigDict` and its `env_file` option;
   - a function `get_settings()` that returns a `Settings`, decorated with `@lru_cache` (from `functools`) so the settings are read only once.

**Check:** in a Python console (`uv run python`), import `get_settings` and print `get_settings().database_url`. Then rename `.env` for a moment and see the error you get.

### Code (step 0.5)
Create **`.env`** at the root (never committed, it holds real values):
```
DATABASE_URL=postgresql+psycopg://tenderradar:tenderradar@localhost:5432/tenderradar
```
Create **`.env.example`** with the same content (committed, so others know which variables exist).
The URL format is `postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE`. It must repeat the values from `docker-compose.yml`, with the **left** port.

File **`src/tenderradar/config.py`**:
```python
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_url: str


@lru_cache
def get_settings() -> Settings:
    return Settings()
```
| Line                                                 | Meaning                                                                                                                                                                                                                                                                            |
|------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `from functools import lru_cache`                    | Imports a decorator from the standard library (nothing to install)                                                                                                                                                                                                                 |
| `from pydantic_settings import ...`                  | Imports from the `pydantic-settings` library. Note: the library name uses `-`, the import uses `_`                                                                                                                                                                                 |
| `class Settings(BaseSettings):`                      | `Settings` **extends** `BaseSettings` (in Python, the parent class goes in parentheses)                                                                                                                                                                                            |
| `model_config = SettingsConfigDict(env_file=".env")` | Configuration for this class: "also read the `.env` file"                                                                                                                                                                                                                          |
| `database_url: str`                                  | **This is a field.** In a Pydantic class, `name: type` declares a field. Pydantic fills it from the environment variable with the same name, ignoring case: `DATABASE_URL` → `database_url`. No default value = **required**: the app fails at startup if it's missing (fail fast) |
| `@lru_cache`                                         | Remembers the result after the first call, so the settings are read only once (≈ a singleton bean)                                                                                                                                                                                 |
| `def get_settings() -> Settings:`                    | A function returning a `Settings` object. Everywhere else, call `get_settings().database_url`                                                                                                                                                                                      |

> **Java:** ≈ `@ConfigurationProperties` with one `String databaseUrl` field marked `@NotNull`. Environment variables beat `.env` values, so on Kubernetes you simply set `DATABASE_URL` and there's no `.env` file at all.

## Step 0.6 Database session
**Why:** Every feature (collector, API, matching) talks to the database. This step builds that access once: a connection pool shared by the whole app, and one session per piece of work.
**Goal:** one connection pool for the app, and one session per request.

**Do:** in `src/tenderradar/db/session.py`:
- an `engine` built with `create_engine` (from `sqlalchemy`), using the URL from `get_settings()` (≈ `DataSource`);
- a session factory `SessionLocal` built with `sessionmaker` (from `sqlalchemy.orm`) (≈ `EntityManagerFactory`);
- a function `get_session()` that opens a session with `with`, **`yield`s** it, and lets the `with` close it. Return type: `Iterator[Session]` (`Iterator` from `collections.abc`).

**Hint:** `yield` hands the session to FastAPI and pauses. FastAPI resumes the function after the request, so the session gets closed.

### Code (step 0.6)
File **`src/tenderradar/db/session.py`**:
```python
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from tenderradar.config import get_settings

engine = create_engine(get_settings().database_url)
SessionLocal = sessionmaker(engine)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```
| Line | Meaning |
|---|---|
| `from tenderradar.config import get_settings` | Imports **our own** code: package `tenderradar`, module `config.py` |
| `engine = create_engine(...)` | The connection pool, created once when the module loads (≈ `DataSource`) |
| `SessionLocal = sessionmaker(engine)` | A factory that creates sessions (≈ `EntityManagerFactory`) |
| `def get_session() -> Iterator[Session]:` | A function that **yields** one session (hence the type `Iterator[Session]`) |
| `with SessionLocal() as session:` | Opens a session and closes it automatically when the block ends, even after an error |
| `yield session` | Hands the session to FastAPI and **pauses**. When the request is over, FastAPI resumes the function, the `with` block ends, and the session closes |

> **Java:** `get_session` used with `Depends(...)` ≈ a request-scoped `EntityManager` that Spring closes for you.

## Step 0.7 First endpoint `/health`
**Why:** The first endpoint proves the whole chain works: server → FastAPI → session → Postgres. Kubernetes will also call `/health` to know whether the app is alive.
**Goal:** `GET /health` returns `{"status": "ok", "database": "ok"}` and really queries the database.

**Do:** in `src/tenderradar/api/main.py`:
- create the `app` with `FastAPI(title=...)`;
- a function decorated with `@app.get("/health")`;
- it receives a session through FastAPI's dependency injection: the parameter type is `Annotated[Session, Depends(get_session)]` (`Annotated` from `typing`, `Depends` from `fastapi`);
- it runs `SELECT 1` with `session.execute(...)`. Raw SQL must be wrapped in `text(...)` (from `sqlalchemy`);
- it returns a dict (FastAPI turns it into JSON).

**Check:** `uv run fastapi dev src/tenderradar/api/main.py`, then open http://127.0.0.1:8000/health and http://127.0.0.1:8000/docs. Stop the database (`docker compose stop db`) and call `/health` again: you should get an error.

### Code (step 0.7)
File **`src/tenderradar/api/main.py`**:
```python
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from tenderradar.db.session import get_session

app = FastAPI(title="TenderRadar")


@app.get("/health")
def health(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}
```
| Line | Meaning |
|---|---|
| `app = FastAPI(title=...)` | The application object. uvicorn loads this `app` |
| `@app.get("/health")` | Registers the function for `GET /health` (≈ `@GetMapping("/health")`) |
| `session: Annotated[Session, Depends(get_session)]` | "This parameter is a `Session`; FastAPI gets it by calling `get_session`" (≈ `@Autowired`, per request). `Annotated[Type, extra info]` attaches the `Depends` to the type |
| `session.execute(text("SELECT 1"))` | Runs raw SQL. If the database is down, this raises an error and the endpoint returns 500 |
| `return {...}` | A dict is turned into JSON automatically |

Run it:
```powershell
uv run fastapi dev src/tenderradar/api/main.py
```
Open http://127.0.0.1:8000/health and http://127.0.0.1:8000/docs. Stop it with Ctrl+C.
> `uv run X` runs X inside the project's `.venv`. You never "activate" anything. `fastapi dev` starts uvicorn and reloads it when you save a file.

## Step 0.8 First test
**Why:** From now on, every change is checked automatically. This first test also creates the test client that every future API test reuses.
**Goal:** an automatic test for `/health`.

**Do:**
1. `tests/conftest.py`: a **fixture** called `client` (decorator `@pytest.fixture`) that returns a `TestClient(app)` (from `fastapi.testclient`). pytest finds `conftest.py` by itself.
2. `tests/test_health.py`: a test function (its name must start with `test_`) that takes a parameter named `client`, calls `client.get("/health")`, and checks the status code and the JSON with plain `assert`.

**Hint:** pytest passes the fixture to any test with a parameter **of the same name** (≈ an injected `@BeforeEach` value).

**Check:** `uv run pytest` shows 1 passed (the database must be running).

### Code (step 0.8)
File **`tests/conftest.py`** (pytest reads it automatically; it's where shared fixtures go):
```python
import pytest
from fastapi.testclient import TestClient

from tenderradar.api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
```
File **`tests/test_health.py`**:
```python
from fastapi.testclient import TestClient


def test_health_says_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
```
| Line | Meaning |
|---|---|
| `@pytest.fixture` | Declares a fixture: a value pytest builds for tests |
| `def test_health_says_ok(client: ...)` | pytest sees the parameter `client`, finds the fixture with **the same name**, and passes its result in. Test functions must start with `test_` |
| `TestClient(app)` | Calls the app in memory, with no server (≈ `MockMvc`) |
| `assert x == y` | Plain `assert`. pytest shows both values when it fails (no `assertEquals` needed) |

```powershell
uv run pytest
```
The database must be running (`docker compose up -d db`), because `/health` really queries it.

## Step 0.9 Quality tools
**Why:** These tools catch mistakes before anything runs, and keep one code style so changes stay easy to review. CI will reject code that fails them.
**Goal:** clean code before every commit.

**Do:** run `uv run ruff check .`, `uv run ruff format .` and `uv run mypy src tests`, and fix everything they report. `ruff check --fix .` fixes the simple issues for you.

### Code (step 0.9)
```powershell
uv run ruff check .
uv run ruff format .
uv run mypy src tests
```
> ruff ≈ Checkstyle + Spotless; mypy ≈ the Java compiler's type checks, but for type hints. Fix everything they report before committing. `ruff check --fix .` fixes the simple issues for you.

## Step 0.10 Alembic (migrations)
**Why:** Our tables will change many times: Phase 1 adds `tenders`, Phase 3 companies and matches, Phase 5 vectors. A migration is one versioned script per change. Your laptop, CI and production databases all get the same changes, in the same order, automatically. Without migrations you'd run SQL by hand on each database, forget one, and the production database would no longer match the code.
**Goal:** versioned database changes (≈ Flyway), starting by enabling pgvector.

**Do:**
1. `uv run alembic init migrations`. Look at `alembic.ini` and `migrations/env.py`.
2. In `migrations/env.py`, make Alembic use **our** URL instead of the one in 
3. `alembic.ini`: import `get_settings`, then call `config.set_main_option("sqlalchemy.url", ...)` 
4. right after `config = context.config`.
3. Create an empty migration: `uv run alembic revision -m "enable pgvector"`.
4. In the generated file, fill `upgrade()` and `downgrade()` with `op.execute(...)`:
5. create the `vector` extension if it doesn't exist, and drop it if it exists.
5. `uv run alembic upgrade head`.

**Check:** `docker compose exec db psql -U tenderradar -c "\dx"` lists `vector`.

### Code (step 0.10)
> **Java:** Alembic = Flyway/Liquibase. Each migration is a Python file with `upgrade()` and `downgrade()`, and the `alembic_version` table remembers which ones ran.

```powershell
uv run alembic init migrations
```
This creates `alembic.ini` (at the root) and a `migrations/` folder.

**1. Make Alembic use our settings.** Open `migrations/env.py`:
- under the line `from alembic import context`, add:
  ```python
  from tenderradar.config import get_settings
  ```
- under the line `config = context.config`, add:
  ```python
  config.set_main_option("sqlalchemy.url", get_settings().database_url)
  ```
This way the database URL lives in **one** place (`.env` or the environment), not also in `alembic.ini`.

**2. Create the first migration:**
```powershell
uv run alembic revision -m "enable pgvector"
```
This creates `migrations/versions/<random id>_enable_pgvector.py`. Fill its two functions:
```python
def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP EXTENSION IF EXISTS vector")
```
`op.execute` runs raw SQL. pgvector is installed in the image but must be **enabled** in each database.

**3. Apply it and check it:**
```powershell
uv run alembic upgrade head
docker compose exec db psql -U tenderradar -c "\dx"
```
`upgrade head` = "run every migration not applied yet". `\dx` lists the extensions: you should see `vector`.

## Step 0.11 CI with GitHub Actions
**Why:** A machine checks every push, so broken code never reaches `main`. 
It's also what recruiters look for in a DevOps profile.
**Goal:** every push runs lint, type checks, migrations and tests on GitHub.

**Do:** write `.github/workflows/ci.yml` with one job on `ubuntu-latest`:
- a `services:` Postgres container (same image and variables as Compose, port 5432), with a health check (`pg_isready`) so the steps wait for it;
- the `DATABASE_URL` environment variable (there's no `.env` in CI). Host = `localhost`, because the job runs on the runner itself;
- steps: `actions/checkout`, `astral-sh/setup-uv`, `uv sync`, then the commands from steps 0.9 and 0.10 (use `ruff format --check`, which doesn't modify files), then `uv run pytest`.

Then create an empty GitHub repository, commit and push.

### Code (step 0.11)
File **`.github/workflows/ci.yml`**:
```yaml
name: CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      db:
        image: pgvector/pgvector:pg17
        env:
          POSTGRES_USER: tenderradar
          POSTGRES_PASSWORD: tenderradar
          POSTGRES_DB: tenderradar
        ports:
          - 5432:5432
        options: >-
          --health-cmd "pg_isready -U tenderradar"
          --health-interval 5s --health-timeout 5s --health-retries 10
    env:
      DATABASE_URL: postgresql+psycopg://tenderradar:tenderradar@localhost:5432/tenderradar
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv sync
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run mypy src tests
      - run: uv run alembic upgrade head
      - run: uv run pytest
```
| Part                        | Meaning                                                                                                  |
|-----------------------------|----------------------------------------------------------------------------------------------------------|
| `services: db:`             | GitHub starts a Postgres container next to the job, like Compose does                                    |
| `options: --health-cmd ...` | Waits until Postgres accepts connections before running the steps                                        |
| `env: DATABASE_URL`         | There's no `.env` in CI, so the variable is set here. `localhost:5432`, because the job runs on the host |
| `uv sync`                   | Installs exactly the versions in `uv.lock` (≈ `mvn dependency:resolve`)                                  |
| `ruff format --check`       | Fails if a file isn't formatted, without changing it                                                     |

This file wasn't run on GitHub during the check; the commands in it were all run locally.

Create an empty GitHub repository (no README), then:
```powershell
git add .
git commit -m "Phase 0: project skeleton"
git branch -M main
git remote add origin <your repo URL>
git push -u origin main
```

**Phase 0 is done when:** `/health` says database ok, the tests pass, and the CI run is green.

---

# Phase 1. Collector (F2)
**Why this phase:** everything TenderRadar does (summaries, matching, emails) starts from tenders in our database. This phase fetches them every night from BOAMP and TED, and stores them without duplicates.

## Business rules to confirm before Phase 1
These come from the real API data. Nothing is coded until you confirm them:
- **ASSUMED:** we collect **every BOAMP notice type**: call for tenders, rectification, cancellation, award result, pre-information (about 450 notices on 27 Nov 2026). We store the type, and later only open calls for tenders (`APPEL_OFFRE`) get matched.
- **ASSUMED:** the first run fetches the **last 7 days**. After that, each run starts from the checkpoint.
- **ASSUMED:** a rectification (`RECTIFICATIF`) or a cancellation (`ANNULATION`) is stored as its own row, with a link to the original notice (BOAMP field `annonce_lie`). Marking the original as "amended" or "cancelled", and copying the new deadline into it, come later.
- **ASSUMED:** BOAMP has **no estimated value field at the top level** (it's buried in the `donnees` JSON). In v1 it stays empty for BOAMP; TED gives it.
- **ASSUMED:** TED: we collect only notices whose place of performance is France.
- **ASSUMED:** some EU-level tenders appear in **both** BOAMP (family `JOUE`) and TED. In v1 we accept these duplicates and remove them later.
- **ASSUMED:** TED gives a title in every EU language: we keep French, else English. The value is the **sum of the lot values**, and 0 means "unknown". The deadline is the **earliest lot deadline**, day only.

## Step 1.1 The Tender model (domain)
**Why:** BOAMP and TED describe a tender differently. We define our own `Tender` once, so the rest of the app (matching, API, emails) never needs to know where a tender came from.
**Goal:** one Python class that represents a tender, whatever the source.

**Do:** in `src/tenderradar/domain/tender.py`, a `@dataclass` called `Tender` (from `dataclasses`). Internal data, so a dataclass, not Pydantic.

| Field | Type | Required? |
|---|---|---|
| `source` ("boamp" / "ted"), `source_id`, `title`, `buyer`, `notice_type`, `url` | `str` | yes |
| `published_on` | `date` | yes |
| `deadline` | `datetime \| None` | no, default `None` |
| `places`, `cpv_codes`, `linked_ids` | `list[str]` | no, default empty list |
| `estimated_value` | `Decimal \| None` (never `float` for money) | no, default `None` |
| `raw` (the original record) | `dict[str, Any]` | no, default empty dict |

**Traps:**
- Fields with a default must come **after** the fields without one.
- A list or dict default must be written with `field(default_factory=list)` (or `dict`). With `= []`, every object would share the same list.

**Check:** in `uv run python`, create a `Tender` with only the required fields and print it.

### Code (step 1.1)
File **`src/tenderradar/domain/tender.py`**:
```python
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any


@dataclass
class Tender:
    source: str
    source_id: str
    title: str
    buyer: str
    notice_type: str
    published_on: date
    url: str
    deadline: datetime | None = None
    places: list[str] = field(default_factory=list)
    cpv_codes: list[str] = field(default_factory=list)
    estimated_value: Decimal | None = None
    linked_ids: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)
```
| Line | Meaning |
|---|---|
| `@dataclass` | Generates the constructor, `__eq__` and `__repr__` from the fields (≈ a Java `record`). A dataclass, not Pydantic, because this is **internal** data |
| `published_on: date` | A date without time (≈ `LocalDate`). `datetime` ≈ `OffsetDateTime` |
| `Decimal` | Exact decimal for money (≈ `BigDecimal`). Never use `float` for money |
| `Any` | "Any type". Used for raw JSON whose shape we don't control |
| `deadline: datetime \| None = None` | Optional field with a default. **Fields with defaults must come after fields without** |
| `field(default_factory=list)` | Each object gets its **own new** empty list. Writing `= []` is forbidden: all objects would share one list |
| `raw` | The whole original record. If we need a new field later, we can read it from `raw` without calling the API again |

Where each field comes from:

| Field | BOAMP field | TED field |
|---|---|---|
| `source_id` | `idweb` | `publication-number` |
| `title` | `objet` | `notice-title` (French, else English) |
| `buyer` | `nomacheteur` | `buyer-name` |
| `notice_type` | `nature` | `notice-type` |
| `published_on` | `dateparution` | `publication-date` |
| `deadline` | `datelimitereponse` (empty for ~1 in 3 notices) | `deadline-receipt-tender-date-lot` (earliest) |
| `places` | `code_departement` (department numbers, e.g. `"44"`) | `place-of-performance` (NUTS codes, e.g. `"FR101"`) |
| `cpv_codes` | – (BOAMP uses its own `descripteur_code`) | `classification-cpv` |
| `estimated_value` | – | `estimated-value-lot` (sum) |
| `linked_ids` | `annonce_lie` | – |
| `url` | `url_avis` | built from the publication number |

## Step 1.2 Save real API responses as test fixtures
**Why:** Tests must not depend on the internet: it's slow, and the data changes every day. A saved real response gives fast tests that always give the same result, with real data shapes.
**Goal:** tests that never call the real API.
```powershell
mkdir tests/fixtures
curl.exe -o tests/fixtures/boamp_page.json "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records?limit=5&order_by=dateparution%20desc"
```
Use `curl.exe`, not `curl`: in Windows PowerShell, `curl` is an alias for another command. Open the file and find the fields from the mapping table in step 1.4.

### Code (step 1.2)
```powershell
mkdir tests/fixtures
curl.exe -o tests/fixtures/boamp_page.json "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records?limit=5&order_by=dateparution%20desc"
```
Tests read these files and never call the real API, so they're fast and always give the same result. Use `curl.exe`, not `curl`: in Windows PowerShell, `curl` is an alias for a different command. The TED fixture comes in step 1.8.

## Step 1.3 Retries
**Why:** External APIs sometimes fail: TED timed out during our own check. Without retries, one network hiccup would make the nightly job miss a whole day.
**Goal:** a helper that resends a request when the network fails or the server answers 5xx. TED really does time out sometimes.

**Do:** in `src/tenderradar/collector/retry.py`, a function `send_with_retry(http, request)` that:
- tries `http.send(request)` (`http` is an `httpx.Client`, `request` an `httpx.Request`);
- returns the response at once if the status is below 500;
- catches `httpx.TransportError` (network problems) and keeps going;
- waits 1s, then 2s, then 4s between tries (`time.sleep`), then makes one last try that lets the error go up.

### Code (step 1.3)
File **`src/tenderradar/collector/retry.py`**:
```python
import time

import httpx

WAIT_SECONDS = [1, 2, 4]


def send_with_retry(http: httpx.Client, request: httpx.Request) -> httpx.Response:
    for wait in WAIT_SECONDS:
        try:
            response = http.send(request)
            if response.status_code < 500:
                return response
        except httpx.TransportError:
            pass
        time.sleep(wait)
    return http.send(request)
```
| Line | Meaning |
|---|---|
| `WAIT_SECONDS = [1, 2, 4]` | A module constant (uppercase by convention, ≈ `static final`) |
| `for wait in WAIT_SECONDS:` | Up to 3 tries, waiting 1s, then 2s, then 4s between them |
| `if response.status_code < 500: return response` | Success or a client error (4xx): return at once. A 5xx (server problem) is worth retrying |
| `except httpx.TransportError: pass` | Network problems (timeout, connection refused): ignore and retry (≈ `catch (...) {}`) |
| `return http.send(request)` | A 4th and last try. If it fails, the error goes up to the caller |

TED really does time out sometimes: during the check, a request timed out and the same one worked a minute later. This is why the retries matter.

## Step 1.4 BOAMP client
**Why:** Our first real data source: fetch the new BOAMP notices and turn each one into our `Tender`.
**Goal:** read every BOAMP notice published since a date, page by page, and turn each one into a `Tender`.

**The API:** `GET https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records`, with these query parameters:
- `where` = `dateparution>=date'2026-11-27'`
- `order_by` = `dateparution,idweb` (a stable order, so paging never skips a record)
- `limit` = 100 (the maximum)
- `offset` = 0, 100, 200…

The response JSON has the records in `results`.

**Do:** in `src/tenderradar/collector/boamp.py`:
1. A class `BoampClient` whose constructor receives an `httpx.Client` and stores it (≈ constructor injection, so tests can pass a fake one).
2. A method `fetch_since(self, since)` that is a **generator** (it uses `yield`):
   - a loop that builds each request with `self.http.build_request("GET", url, params=...)` and sends it with `send_with_retry`;
   - `raise_for_status()`, then `.json()["results"]`;
   - `yield from` the records;
   - stop when a page has fewer than 100 records.
   - Return type: `Iterator[dict[str, Any]]`.
3. A function `to_tender(record)` that maps one record to a `Tender`:

| `Tender` field | BOAMP key | Note |
|---|---|---|
| `source_id` | `idweb` | |
| `title` | `objet` | |
| `buyer` | `nomacheteur` | |
| `notice_type` | `nature` | |
| `published_on` | `dateparution` | text → date: `date.fromisoformat` |
| `deadline` | `datelimitereponse` | **can be missing**; text → datetime: `datetime.fromisoformat` |
| `places` | `code_departement` | |
| `linked_ids` | `annonce_lie` | **often missing** → empty list |
| `url` | `url_avis` | |
| `raw` | the whole record | |

**Hints:** `record["key"]` crashes if the key is missing (good for required data). `record.get("key")` returns `None` instead. `value or []` gives an empty list when the value is `None`.

**Tests** in `tests/test_boamp.py`:
- load the fixture with `json.loads` and `Path(__file__).parent / "fixtures" / ...` (from `pathlib`), then check that `to_tender` maps the fields correctly;
- test `fetch_since` **without the internet**: build an `httpx.Client(transport=httpx.MockTransport(fake_server))`, where `fake_server` is a function you write that records each request and returns `httpx.Response(200, json=...)` with the fixture. Check that it made one call (5 records < 100) and sent the right `where`.

**Check:** `uv run pytest tests/test_boamp.py`.

### Code (step 1.4)
File **`src/tenderradar/collector/boamp.py`**:
```python
from collections.abc import Iterator
from datetime import date, datetime
from typing import Any

import httpx

from tenderradar.collector.retry import send_with_retry
from tenderradar.domain.tender import Tender

BASE_URL = (
    "https://boamp-datadila.opendatasoft.com"
    "/api/explore/v2.1/catalog/datasets/boamp/records"
)
PAGE_SIZE = 100


class BoampClient:
    def __init__(self, http: httpx.Client) -> None:
        self.http = http

    def fetch_since(self, since: date) -> Iterator[dict[str, Any]]:
        offset = 0
        while True:
            params: dict[str, str | int] = {
                "where": f"dateparution>=date'{since.isoformat()}'",
                "order_by": "dateparution,idweb",
                "limit": PAGE_SIZE,
                "offset": offset,
            }
            request = self.http.build_request("GET", BASE_URL, params=params)
            response = send_with_retry(self.http, request)
            response.raise_for_status()
            records = response.json()["results"]
            yield from records
            if len(records) < PAGE_SIZE:
                return
            offset += PAGE_SIZE


def to_tender(record: dict[str, Any]) -> Tender:
    deadline = record.get("datelimitereponse")
    return Tender(
        source="boamp",
        source_id=record["idweb"],
        title=record["objet"],
        buyer=record["nomacheteur"],
        notice_type=record["nature"],
        published_on=date.fromisoformat(record["dateparution"]),
        url=record["url_avis"],
        deadline=datetime.fromisoformat(deadline) if deadline else None,
        places=record.get("code_departement") or [],
        linked_ids=record.get("annonce_lie") or [],
        raw=record,
    )
```
| Line | Meaning |
|---|---|
| `BASE_URL = ("..." "...")` | Two strings side by side are joined into one. The parentheses only allow splitting the line |
| `def __init__(self, http: httpx.Client)` | The constructor receives the HTTP client (≈ constructor injection), so tests can pass a fake one |
| `self.http = http` | Stores it as a field (≈ `this.http = http`). No field declaration needed |
| `-> Iterator[dict[str, Any]]` | The function produces records one by one (it's a **generator**, because it contains `yield`) |
| `while True:` | Loops until a `return` |
| `params: dict[str, str \| int]` | The query string parameters. The type hint lets mypy check them |
| `"where": f"dateparution>=date'{since.isoformat()}'"` | BOAMP's filter language (ODSQL): "published on or after this date". `isoformat()` gives `2026-11-27` |
| `"order_by": "dateparution,idweb"` | A **stable** order, so paging never skips or repeats a record |
| `build_request(...)` then `send_with_retry(...)` | Builds the request once, so the retry helper can resend the same one |
| `response.raise_for_status()` | Raises an error if the status is 4xx/5xx (otherwise you'd parse an error page) |
| `response.json()["results"]` | Parses the JSON body into a dict and takes the `results` list |
| `yield from records` | Hands out each record of the page, one at a time |
| `if len(records) < PAGE_SIZE: return` | A short page means it was the last one |
| `record["idweb"]` | Reading a required key: crashes (`KeyError`) if missing, which is what we want for required data |
| `record.get("datelimitereponse")` | Reading an optional key: returns `None` if missing |
| `x if condition else y` | The ternary operator (≈ `condition ? x : y`) |
| `record.get("code_departement") or []` | `or` returns the right side when the left is empty or `None`: "the list, or an empty list" |

> **Java:** a generator ≈ an `Iterator` you write as a simple loop. Memory stays small even with thousands of records: only one page is in memory at a time.
> **API limit:** `offset + limit` can't go above 10,000. At about 450 notices a day, that's fine. BOAMP is slow: about 7 seconds per page.

File **`tests/test_boamp.py`**:
```python
import json
from datetime import date
from pathlib import Path
from typing import Any

import httpx

from tenderradar.collector.boamp import BoampClient, to_tender

FIXTURE = Path(__file__).parent / "fixtures" / "boamp_page.json"


def load_page() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_to_tender_maps_the_main_fields() -> None:
    record = load_page()["results"][0]

    tender = to_tender(record)

    assert tender.source == "boamp"
    assert tender.source_id == record["idweb"]
    assert tender.title == record["objet"]
    assert tender.buyer == record["nomacheteur"]
    assert tender.published_on == date.fromisoformat(record["dateparution"])
    assert tender.raw == record


def test_fetch_since_sends_the_date_and_stops_on_a_short_page() -> None:
    page = load_page()
    requests: list[httpx.Request] = []

    def fake_server(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=page)

    http = httpx.Client(transport=httpx.MockTransport(fake_server))
    records = list(BoampClient(http).fetch_since(date(2026, 11, 27)))

    assert len(records) == len(page["results"])
    assert len(requests) == 1
    assert requests[0].url.params["where"] == "dateparution>=date'2026-11-27'"
```
| Line | Meaning |
|---|---|
| `Path(__file__).parent / "fixtures" / ...` | `__file__` = this test file's path. `/` joins path parts (≈ `Path.resolve`). Works from any folder |
| `json.loads(text)` | Turns JSON text into dicts and lists |
| `def fake_server(...)` inside the test | A function defined inside another function. It records each request and returns the fixture |
| `httpx.MockTransport(fake_server)` | A fake network: the client calls `fake_server` instead of the internet (≈ WireMock / MockRestServiceServer) |
| `list(generator)` | Runs the generator to the end and collects everything |
| `assert len(requests) == 1` | The fixture has 5 records (< 100), so the client must stop after one call |

```powershell
uv run pytest tests/test_boamp.py
```

## Step 1.5 The tables
**Why:** Tenders must survive restarts, and the API and matching must be able to query them. This step describes the tables in code, and Alembic (step 0.10) creates them in every database.
**Goal:** the `tenders` and `checkpoints` tables, created through a migration.

**Do:** in `src/tenderradar/db/models.py`:
1. A `Base` class that extends `DeclarativeBase` (from `sqlalchemy.orm`).
2. A `TenderRow(Base)` class:
   - `__tablename__ = "tenders"`;
   - one column per `Tender` field, declared as `name: Mapped[type]`. Add `= mapped_column(...)` when you need more than the defaults. `Mapped[X | None]` makes the column nullable;
   - an `id` primary key;
   - Postgres types: `ARRAY(String)` for the lists, `JSONB` for `raw` (both from `sqlalchemy.dialects.postgresql`), `Numeric(14, 2)` for the value, `DateTime(timezone=True)` for every datetime;
   - `created_at` and `updated_at`, filled by the database: `server_default=func.now()`;
   - a **unique constraint on (`source`, `source_id`)** through `__table_args__` and `UniqueConstraint`. Step 1.6 depends on it.
3. A `CheckpointRow(Base)` class: table `checkpoints`, `source` as the primary key, and `last_published_on` (a date).

Then in `migrations/env.py`, import `Base` and set `target_metadata = Base.metadata`, and run:
```powershell
uv run alembic revision --autogenerate -m "create tenders and checkpoints"
uv run alembic upgrade head
```
**Read the generated migration before applying it.**

**Check:** `docker compose exec db psql -U tenderradar -c "\d tenders"` shows the table and its unique constraint.

### Code (step 1.5)
File **`src/tenderradar/db/models.py`**:
```python
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TenderRow(Base):
    __tablename__ = "tenders"
    __table_args__ = (UniqueConstraint("source", "source_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(10))
    source_id: Mapped[str] = mapped_column(String(50))
    title: Mapped[str]
    buyer: Mapped[str]
    notice_type: Mapped[str] = mapped_column(String(50))
    published_on: Mapped[date]
    url: Mapped[str]
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    places: Mapped[list[str]] = mapped_column(ARRAY(String))
    cpv_codes: Mapped[list[str]] = mapped_column(ARRAY(String))
    estimated_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    linked_ids: Mapped[list[str]] = mapped_column(ARRAY(String))
    raw: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class CheckpointRow(Base):
    __tablename__ = "checkpoints"

    source: Mapped[str] = mapped_column(String(10), primary_key=True)
    last_published_on: Mapped[date]
```
| Line | Meaning |
|---|---|
| `class Base(DeclarativeBase): pass` | The parent of all tables. `pass` = "empty body" (Python needs something there) |
| `__tablename__ = "tenders"` | ≈ `@Table(name = "tenders")` |
| `__table_args__ = (UniqueConstraint(...),)` | ≈ `@Table(uniqueConstraints = ...)`. This makes the upsert possible (D3). The trailing comma makes it a one-item tuple |
| `id: Mapped[int] = mapped_column(primary_key=True)` | ≈ `@Id @GeneratedValue`: Postgres numbers the rows |
| `title: Mapped[str]` | A column. `Mapped[str]` = NOT NULL; `Mapped[str \| None]` = nullable. No `mapped_column` needed when the defaults are fine |
| `String(10)` | `VARCHAR(10)` |
| `DateTime(timezone=True)` | `TIMESTAMP WITH TIME ZONE`. Always use it: BOAMP deadlines include a time zone |
| `ARRAY(String)` / `JSONB` | Postgres-only types: a text array, and binary JSON you can query |
| `Numeric(14, 2)` | ≈ `DECIMAL(14,2)`, for money |
| `server_default=func.now()` | The database fills it with `now()` on insert |
| `CheckpointRow` | Step 1.7. One row per source: the last day collected |

> **Java:** `Mapped[str]` ≈ a JPA field with `@Column(nullable = false)`. `TenderRow` is the database shape; `Tender` (domain) stays free of SQLAlchemy.

In **`migrations/env.py`**, so Alembic can compare these classes with the database:
- under `from tenderradar.config import get_settings`, add `from tenderradar.db.models import Base`
- replace `target_metadata = None` with `target_metadata = Base.metadata`

Then:
```powershell
uv run alembic revision --autogenerate -m "create tenders and checkpoints"
uv run alembic upgrade head
```
`--autogenerate` compares the classes with the real database and writes the `create_table` code for you. **Always read the generated file before applying it**: autogenerate can miss things (for example, renames look like "drop + add").

## Step 1.6 Upsert
**Why:** The job runs every night and sees some tenders again, including amended ones. An upsert inserts the new ones and updates the existing ones, so there are no duplicates and changed deadlines get updated (D3).
**Goal:** save tenders so that a tender seen again is **updated**, not duplicated (D3), and know how many were inserted vs updated.

**Do:** in `src/tenderradar/db/tender_repository.py`, a function `upsert_tenders(session, tenders) -> tuple[int, int]`:
1. Remove duplicates inside the list (same `source` + `source_id`). Postgres refuses to upsert the same row twice in one statement. A dict comprehension keyed by the pair works well.
2. Turn each `Tender` into a dict with `asdict` (from `dataclasses`). The names match the columns.
3. Build one statement with the **Postgres** `insert` (from `sqlalchemy.dialects.postgresql`, not the generic one): `insert(TenderRow).values(rows)`.
4. Add `.on_conflict_do_update(index_elements=[...], set_={...})`. In `set_`, each column gets `statement.excluded[column]` (the new value), and `updated_at` gets `func.now()`.
5. Count inserted vs updated: add `.returning(literal_column("xmax = 0", Boolean))`. This Postgres trick returns `True` for an inserted row and `False` for an updated one. Run it with `session.scalars(...).all()`.

**Test** in `tests/test_tender_repository.py`, against the real Postgres:
- In `conftest.py`, add a fixture `session` that opens a connection from `engine`, begins a transaction, `yield`s a `Session(bind=connection)`, and **rolls back** at the end (≈ `@Transactional` on a Spring test).
- Upsert the same tender twice with different titles. Expect `(1, 0)`, then `(0, 1)`, then one row with the new title (read it back with `select(TenderRow).where(...)`).

### Code (step 1.6)
File **`src/tenderradar/db/tender_repository.py`**:
```python
from dataclasses import asdict

from sqlalchemy import Boolean, func, literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from tenderradar.db.models import TenderRow
from tenderradar.domain.tender import Tender


def upsert_tenders(session: Session, tenders: list[Tender]) -> tuple[int, int]:
    unique = {(t.source, t.source_id): t for t in tenders}
    rows = [asdict(t) for t in unique.values()]
    if not rows:
        return 0, 0

    statement = insert(TenderRow).values(rows)
    columns_to_update = {
        name: statement.excluded[name]
        for name in rows[0]
        if name not in ("source", "source_id")
    }
    upsert = statement.on_conflict_do_update(
        index_elements=["source", "source_id"],
        set_={**columns_to_update, "updated_at": func.now()},
    ).returning(literal_column("xmax = 0", Boolean))

    was_inserted = session.scalars(upsert).all()
    inserted = sum(was_inserted)
    return inserted, len(was_inserted) - inserted
```
| Line | Meaning |
|---|---|
| `-> tuple[int, int]` | Returns two numbers: (inserted, updated). The caller unpacks them: `new, changed = upsert_tenders(...)` |
| `{(t.source, t.source_id): t for t in tenders}` | A **dict comprehension**: key = the pair (source, id), value = the tender. A repeated key keeps the last tender, which removes duplicates. Postgres refuses to upsert the same row twice in one statement |
| `[asdict(t) for t in ...]` | Turns each dataclass into a dict `{"title": ..., ...}`. The field names match the column names |
| `if not rows: return 0, 0` | An empty list counts as "false" in Python |
| `insert(TenderRow).values(rows)` | One `INSERT ... VALUES (...), (...)` for all rows. The Postgres version of `insert`, because only it supports `ON CONFLICT` |
| `statement.excluded[name]` | In SQL, `EXCLUDED.title` = "the new value that conflicted" |
| `on_conflict_do_update(...)` | `ON CONFLICT (source, source_id) DO UPDATE SET ...`: update the row if it exists, insert it otherwise |
| `{**columns_to_update, "updated_at": func.now()}` | `**` copies a dict into a new one (≈ `putAll`), then adds one key |
| `.returning(literal_column("xmax = 0", Boolean))` | A Postgres trick: for each row, returns `true` if it was inserted and `false` if it was updated |
| `session.scalars(upsert).all()` | Runs it and returns that list of booleans |
| `sum(was_inserted)` | `True` counts as 1, so the sum = the number inserted |

Tests use the real Postgres. Add a `session` fixture to **`tests/conftest.py`**, which now looks like this:
```python
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tenderradar.api.main import app
from tenderradar.db.session import engine


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def session() -> Iterator[Session]:
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection) as session:
            yield session
        transaction.rollback()
```
The fixture opens a transaction, gives the test a session inside it (`yield`), and **rolls everything back** when the test ends. Tests leave no data behind (≈ `@Transactional` on a Spring test). The tables must exist: run `alembic upgrade head` first.

File **`tests/test_tender_repository.py`**:
```python
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from tenderradar.db.models import TenderRow
from tenderradar.db.tender_repository import upsert_tenders
from tenderradar.domain.tender import Tender


def make_tender(title: str) -> Tender:
    return Tender(
        source="boamp",
        source_id="TEST-1",
        title=title,
        buyer="Ville de Test",
        notice_type="APPEL_OFFRE",
        published_on=date(2026, 11, 27),
        url="https://example.test/1",
    )


def test_upsert_inserts_then_updates_the_same_row(session: Session) -> None:
    assert upsert_tenders(session, [make_tender("Old title")]) == (1, 0)
    assert upsert_tenders(session, [make_tender("New title")]) == (0, 1)

    rows = session.scalars(
        select(TenderRow).where(TenderRow.source_id == "TEST-1")
    ).all()
    assert len(rows) == 1
    assert rows[0].title == "New title"
```
`select(TenderRow).where(...)` ≈ a JPA Criteria query: `SELECT * FROM tenders WHERE source_id = 'TEST-1'`.

## Step 1.7 Checkpoint
**Why:** The job must remember where it stopped, so each night it fetches only what's new instead of everything again.
**Goal:** remember the last day collected for each source, so the next run starts from there.

**Do:** in `src/tenderradar/db/checkpoint_repository.py`:
- `get_checkpoint(session, source) -> date | None`: find the row by primary key with `session.get(...)`;
- `save_checkpoint(session, source, day)`: insert or update it with `session.merge(...)` (≈ `em.merge`).

**Test:** empty at first, then save two dates, then read back the second one.

**Rule:** the checkpoint is saved in the **same transaction** as the tenders, and the next run starts **from** that day (`>=`). If a run crashes, it simply redoes the same days, and the upsert makes that harmless.

### Code (step 1.7)
File **`src/tenderradar/db/checkpoint_repository.py`**:
```python
from datetime import date

from sqlalchemy.orm import Session

from tenderradar.db.models import CheckpointRow


def get_checkpoint(session: Session, source: str) -> date | None:
    row = session.get(CheckpointRow, source)
    return row.last_published_on if row else None


def save_checkpoint(session: Session, source: str, day: date) -> None:
    session.merge(CheckpointRow(source=source, last_published_on=day))
```
| Line | Meaning |
|---|---|
| `session.get(CheckpointRow, source)` | Finds a row by primary key, or `None` (≈ `em.find`) |
| `CheckpointRow(source=..., last_published_on=...)` | SQLAlchemy creates a keyword constructor for every table class |
| `session.merge(...)` | Inserts the row, or updates it if the primary key already exists (≈ `em.merge`) |

File **`tests/test_checkpoint_repository.py`**:
```python
from datetime import date

from sqlalchemy.orm import Session

from tenderradar.db.checkpoint_repository import get_checkpoint, save_checkpoint


def test_checkpoint_is_empty_then_saved_then_replaced(session: Session) -> None:
    assert get_checkpoint(session, "test") is None

    save_checkpoint(session, "test", date(2026, 11, 27))
    save_checkpoint(session, "test", date(2026, 11, 28))

    assert get_checkpoint(session, "test") == date(2026, 11, 28)
```
> **Why it's safe:** the checkpoint is saved in the **same transaction** as the tenders, and the next run starts **from** that day (`>=`), not after it. If a run crashes, nothing is saved and the next run redoes the same days. The upsert makes redoing them harmless.

## Step 1.8 TED client
**Why:** TED adds EU-level tenders that aren't on BOAMP. It follows the same pattern as BOAMP, which shows the design works for any new source.
**Goal:** same as BOAMP, for TED.

**The API:** `POST https://api.ted.europa.eu/v3/notices/search` with a JSON body:
- `query`: `place-of-performance=FRA AND publication-date>=20261127` (the date as `YYYYMMDD`: `strftime('%Y%m%d')`)
- `fields`: the list of fields you want (see the table below)
- `limit`: 100
- `page`: 1, 2, 3… (pages by **number**, not by offset)

The response JSON has the notices in `notices`.

**Fixture:** put the JSON body in `tests/fixtures/ted_query.json` (limit 5), then:
```powershell
curl.exe -o tests/fixtures/ted_page.json -X POST https://api.ted.europa.eu/v3/notices/search -H "Content-Type: application/json" -d "@tests/fixtures/ted_query.json"
```
Open the result: the shapes are **different** from BOAMP.

**Do:** in `src/tenderradar/collector/ted.py`, `TedClient.fetch_since` (build the request with `build_request("POST", url, json=body)`) and `to_tender`:

| `Tender` field | TED field | Shape → what to do |
|---|---|---|
| `source_id` | `publication-number` | text |
| `title` | `notice-title` | `{"fra": "...", "eng": "...", ...}` → French, else English, else the first one. Write a small helper `pick_language` |
| `buyer` | `buyer-name` | `{"fra": ["..."]}` → pick the language, then the first item of the list |
| `notice_type` | `notice-type` | text |
| `published_on` | `publication-date` | `"2026-11-27+01:00"` → keep the first 10 characters (`[:10]`), then a date |
| `deadline` | `deadline-receipt-tender-date-lot` | a list, can be missing → the earliest (`min`), first 10 characters |
| `places` | `place-of-performance` | a list with duplicates → remove them, keeping the order (`dict.fromkeys`) |
| `cpv_codes` | `classification-cpv` | same |
| `estimated_value` | `estimated-value-lot` | a list of texts, can be missing → `Decimal` each, `sum`, 0 → `None` |
| `url` | – | `https://ted.europa.eu/en/notice/-/detail/{publication-number}` |

**Tests:**
- one test with a **hand-made** notice, to check every rule above with known values;
- one test that runs `to_tender` on **every** notice of the real fixture (catches shapes you didn't expect);
- `fetch_since` with `MockTransport`: read the body that was sent with `json.loads(request.content)` and check the query contains the date.

### Code (step 1.8)
Save a fixture first. TED needs a JSON body, so put it in a file **`tests/fixtures/ted_query.json`**:
```json
{
  "query": "place-of-performance=FRA AND publication-date>=20261127",
  "fields": ["publication-number", "notice-title", "buyer-name", "notice-type",
             "publication-date", "deadline-receipt-tender-date-lot",
             "place-of-performance", "classification-cpv", "estimated-value-lot"],
  "limit": 5,
  "page": 1
}
```
Then send it (`@file` = "read the body from this file"; this avoids PowerShell's quoting problems with JSON):
```powershell
curl.exe -o tests/fixtures/ted_page.json -X POST https://api.ted.europa.eu/v3/notices/search -H "Content-Type: application/json" -d "@tests/fixtures/ted_query.json"
```

File **`src/tenderradar/collector/ted.py`**:
```python
from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import httpx

from tenderradar.collector.retry import send_with_retry
from tenderradar.domain.tender import Tender

SEARCH_URL = "https://api.ted.europa.eu/v3/notices/search"
PAGE_SIZE = 100
FIELDS = [
    "publication-number",
    "notice-title",
    "buyer-name",
    "notice-type",
    "publication-date",
    "deadline-receipt-tender-date-lot",
    "place-of-performance",
    "classification-cpv",
    "estimated-value-lot",
]


class TedClient:
    def __init__(self, http: httpx.Client) -> None:
        self.http = http

    def fetch_since(self, since: date) -> Iterator[dict[str, Any]]:
        page = 1
        while True:
            body = {
                "query": "place-of-performance=FRA"
                f" AND publication-date>={since.strftime('%Y%m%d')}",
                "fields": FIELDS,
                "limit": PAGE_SIZE,
                "page": page,
            }
            request = self.http.build_request("POST", SEARCH_URL, json=body)
            response = send_with_retry(self.http, request)
            response.raise_for_status()
            notices = response.json()["notices"]
            yield from notices
            if len(notices) < PAGE_SIZE:
                return
            page += 1


def pick_language(texts: dict[str, Any]) -> Any:
    for language in ("fra", "eng"):
        if language in texts:
            return texts[language]
    return next(iter(texts.values()), "")


def unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


def to_tender(notice: dict[str, Any]) -> Tender:
    number = notice["publication-number"]
    deadlines = notice.get("deadline-receipt-tender-date-lot", [])
    lot_values = [Decimal(v) for v in notice.get("estimated-value-lot", [])]
    total_value = sum(lot_values, Decimal(0))
    return Tender(
        source="ted",
        source_id=number,
        title=pick_language(notice.get("notice-title", {})),
        buyer=pick_language(notice.get("buyer-name", {}))[0],
        notice_type=notice["notice-type"],
        published_on=date.fromisoformat(notice["publication-date"][:10]),
        url=f"https://ted.europa.eu/en/notice/-/detail/{number}",
        deadline=datetime.fromisoformat(min(deadlines)[:10]) if deadlines else None,
        places=unique(notice.get("place-of-performance", [])),
        cpv_codes=unique(notice.get("classification-cpv", [])),
        estimated_value=total_value or None,
        raw=notice,
    )
```
What differs from BOAMP:

| Line | Meaning |
|---|---|
| `build_request("POST", ..., json=body)` | TED searches with a **POST** and a JSON body. `json=` turns the dict into JSON and sets the header |
| `since.strftime('%Y%m%d')` | Formats the date as `20261127`, the format TED expects (≈ `DateTimeFormatter`) |
| `"page": page` | TED pages by number (1, 2, 3...), not by offset |
| `pick_language(...)` | TED sends texts as `{"fra": "...", "eng": "...", ...}`. Keep French, else English, else the first one. `next(iter(...), "")` = "the first value, or `""` if empty" |
| `...[0]` after `pick_language` for the buyer | `buyer-name` is `{"fra": ["Ville de Draveil"]}`: a **list** per language, so take the first item |
| `dict.fromkeys(values)` | Removes duplicates and keeps the order (TED repeats codes once per lot) |
| `notice["publication-date"][:10]` | `[:10]` = the first 10 characters (≈ `substring(0, 10)`). `"2026-11-27+01:00"` → `"2026-11-27"` |
| `min(deadlines)` | The earliest deadline (the strings sort like dates) |
| `sum(lot_values, Decimal(0))` | Adds up the lot values, starting from an exact `Decimal` zero |
| `total_value or None` | A zero total counts as empty, so it becomes `None` ("unknown") |

File **`tests/test_ted.py`**:
```python
import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx

from tenderradar.collector.ted import TedClient, to_tender

FIXTURE = Path(__file__).parent / "fixtures" / "ted_page.json"


def load_page() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_to_tender_picks_french_and_removes_duplicates() -> None:
    notice = {
        "publication-number": "824634-2026",
        "notice-title": {"eng": "Maintenance", "fra": "Maintenance informatique"},
        "buyer-name": {"fra": ["Paris Musées"]},
        "notice-type": "cn-standard",
        "publication-date": "2026-11-27+01:00",
        "deadline-receipt-tender-date-lot": ["2027-01-15+02:00", "2027-01-10+02:00"],
        "place-of-performance": ["FR101", "FRA", "FR101"],
        "classification-cpv": ["50312600", "50312600"],
        "estimated-value-lot": ["1000.50", "2000"],
    }

    tender = to_tender(notice)

    assert tender.title == "Maintenance informatique"
    assert tender.buyer == "Paris Musées"
    assert tender.published_on == date(2026, 11, 27)
    assert tender.deadline is not None and tender.deadline.date() == date(2027, 1, 10)
    assert tender.places == ["FR101", "FRA"]
    assert tender.cpv_codes == ["50312600"]
    assert tender.estimated_value == Decimal("3000.50")


def test_to_tender_works_on_every_real_notice() -> None:
    for notice in load_page()["notices"]:
        assert to_tender(notice).source == "ted"


def test_fetch_since_posts_the_query_and_stops_on_a_short_page() -> None:
    page = load_page()
    bodies: list[dict[str, Any]] = []

    def fake_server(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json=page)

    http = httpx.Client(transport=httpx.MockTransport(fake_server))
    notices = list(TedClient(http).fetch_since(date(2026, 11, 27)))

    assert len(notices) == len(page["notices"])
    assert len(bodies) == 1
    assert "publication-date>=20261127" in bodies[0]["query"]
```
- The first test uses a **hand-made** notice, so every rule (French first, duplicates removed, earliest deadline, sum of values) is checked with known values.
- The second runs the mapping on **real** notices, to catch shapes we didn't expect.
- `request.content` = the raw body the client sent. `x in text` = "text contains x".

## Step 1.9 The collector command
**Why:** This step joins all the pieces into one command. Kubernetes will run this exact command every night as a CronJob.
**Goal:** one command that collects both sources, logs what it did, and can run every night.

**Do:** in `src/tenderradar/collector/run.py`:
1. A function `collect(source, fetch, to_tender)` that receives **functions** as parameters, so it works for both sources. Type them with `Callable` (from `collections.abc`). It:
   - opens a session with `SessionLocal()`;
   - reads the checkpoint, or uses today minus 7 days (`date.today()`, `timedelta`);
   - goes through `fetch(since)` in groups of 500 (`batched` from `itertools`) and upserts each group, adding up the inserted and updated counts;
   - keeps the newest `published_on` it saw;
   - saves the checkpoint, then `session.commit()` **once** at the end (all or nothing);
   - logs one line: source, since, inserted, updated, duration (`time.monotonic()`).
2. A function `main()` that sets up logging (`logging.basicConfig`), opens one `httpx.Client(timeout=30)`, and calls `collect` for BOAMP and then TED.
3. Register the command in `pyproject.toml`, section `[project.scripts]`: `tenderradar-collect = "tenderradar.collector.run:main"`.

**Hint:** get a logger with `logging.getLogger(__name__)` and pass the values as arguments (`log.info("%s ...", value)`), like SLF4J's `{}`.

**Check:** `uv run tenderradar-collect`, **twice**:
- 1st run: thousands inserted (BOAMP and TED are slow: about 3 minutes each).
- 2nd run: 0 inserted, only updates for the checkpoint day.

Then look at the data: `docker compose exec db psql -U tenderradar -c "select source, count(*) from tenders group by source"`.

### Code (step 1.9)
File **`src/tenderradar/collector/run.py`**:
```python
import logging
import time
from collections.abc import Callable, Iterator
from datetime import date, timedelta
from itertools import batched
from typing import Any

import httpx

from tenderradar.collector import boamp, ted
from tenderradar.db.checkpoint_repository import get_checkpoint, save_checkpoint
from tenderradar.db.session import SessionLocal
from tenderradar.db.tender_repository import upsert_tenders
from tenderradar.domain.tender import Tender

log = logging.getLogger(__name__)

FIRST_RUN_DAYS = 7
BATCH_SIZE = 500

Fetch = Callable[[date], Iterator[dict[str, Any]]]
ToTender = Callable[[dict[str, Any]], Tender]


def collect(source: str, fetch: Fetch, to_tender: ToTender) -> None:
    started = time.monotonic()
    inserted = updated = 0
    last_day: date | None = None

    with SessionLocal() as session:
        since = get_checkpoint(session, source) or date.today() - timedelta(
            days=FIRST_RUN_DAYS
        )
        for batch in batched(fetch(since), BATCH_SIZE):
            tenders = [to_tender(record) for record in batch]
            new, changed = upsert_tenders(session, tenders)
            inserted += new
            updated += changed
            newest = max(t.published_on for t in tenders)
            last_day = max(last_day, newest) if last_day else newest

        if last_day:
            save_checkpoint(session, source, last_day)
        session.commit()

    log.info(
        "%s: since %s, %d inserted, %d updated, %.1fs",
        source,
        since,
        inserted,
        updated,
        time.monotonic() - started,
    )


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    with httpx.Client(timeout=30) as http:
        collect("boamp", boamp.BoampClient(http).fetch_since, boamp.to_tender)
        collect("ted", ted.TedClient(http).fetch_since, ted.to_tender)
```
| Line | Meaning |
|---|---|
| `from tenderradar.collector import boamp, ted` | Imports the two **modules**; their contents are then used as `boamp.to_tender`, `ted.to_tender` |
| `log = logging.getLogger(__name__)` | A logger named after this module (≈ `LoggerFactory.getLogger(Run.class)`) |
| `Fetch = Callable[[date], Iterator[...]]` | A **type alias**: "a function that takes a date and returns records" (≈ a functional interface like `Function<LocalDate, Iterator<...>>`) |
| `collect(source, fetch, to_tender)` | One function for both sources: we pass **functions** as arguments. This is why BOAMP and TED have the same shape (`fetch_since` + `to_tender`) |
| `inserted = updated = 0` | Sets both to 0 |
| `get_checkpoint(...) or date.today() - timedelta(days=7)` | The checkpoint, or 7 days ago if this is the first run |
| `batched(fetch(since), BATCH_SIZE)` | Groups the records into lists of 500 (`itertools.batched`, Python 3.12+), one upsert per group |
| `new, changed = upsert_tenders(...)` | **Unpacking**: the returned pair goes into two variables |
| `max(t.published_on for t in tenders)` | The newest day in this group |
| `session.commit()` | **One** commit at the end: all or nothing for this source |
| `log.info("%s ...", source, ...)` | Log values are passed separately, not with an f-string (≈ SLF4J `{}` placeholders) |
| `def main()` | The entry point. `logging.basicConfig` sets up the log format once (≈ `logback.xml`) |
| `httpx.Client(timeout=30)` | One HTTP client shared by both sources (it keeps connections open). 30-second timeout per request |

Register the command in **`pyproject.toml`**, in the `[project.scripts]` section that uv created:
```toml
[project.scripts]
tenderradar = "tenderradar:main"
tenderradar-collect = "tenderradar.collector.run:main"
```
`"tenderradar.collector.run:main"` = "the `main` function in `src/tenderradar/collector/run.py`". Run it:
```powershell
uv run tenderradar-collect
```
Run it **twice**. Expected results, from the check on 2026-11-29:
- **First run:** `boamp: since 2026-11-22, 2530 inserted, 0 updated` (about 3 minutes: BOAMP is slow).
- **First run, TED:** `ted: since 2026-11-23, 2046 inserted, 0 updated` (about 3.5 minutes).
- **Second run:** `boamp: since 2026-11-29, 0 inserted, 279 updated`. The day of the checkpoint is read again on purpose, and nothing is duplicated.

Look at the data:
```powershell
docker compose exec db psql -U tenderradar -c "select source, count(*), max(published_on) from tenders group by source"
```
> Later, in Kubernetes, this same command becomes a **CronJob**.

**Phase 1 is done when:** the command fills the database from both sources, a second run inserts nothing, and CI is green.


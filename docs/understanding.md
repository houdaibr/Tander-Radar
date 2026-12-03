# Understanding: questions I asked, short answers

Revision notes. One question, one short answer, plus a Java equivalent when there is one.

---

## Docker and Kubernetes

### Docker ports: which side is which? `"5432:5432"`
**`"HOST:CONTAINER"`.** The **left** number is the port on **your laptop**. The **right** number is the port **inside the container**, where Postgres actually listens.

Example: `"5433:5432"`. Postgres listens on 5432 inside its container, and Docker opens 5433 on your laptop and forwards it to the container.

Who uses which port:

| Who connects | Address to use | Why |
|---|---|---|
| Your app running on Windows (`uv run ...`), IntelliJ, DBeaver | `localhost:5433` (the **left** port) | You're outside Docker, so you go through the port Docker opened on the host |
| Another container in the same `docker-compose.yml` (e.g. the API in Docker later) | `db:5432` (**service name** + **right** port) | Containers talk directly on Docker's internal network. The host port isn't involved |
| A pod in Kubernetes | `postgres-service:5432` | Same idea: Service name + container port |

The two numbers are often the same (`5432:5432`) only because nothing else uses 5432 on the laptop. Use a different left port when the host port is already taken (for example a Postgres installed on Windows).

> **Rule:** from the host, use the left port. From another container, use the service name and the right port.

### So when do I use `db` and when `localhost`?
It depends on **where the code that connects is running**, not on where Postgres is:

| The caller runs… | Address |
|---|---|
| Directly on a machine: your laptop (`uv run`, IntelliJ, DBeaver), the CI VM's steps | `localhost:LEFT_PORT` |
| In a container in the same Compose file (e.g. our API in Docker later) | `db:5432` (service name + right port) |
| In a CI job with `container:` | `db:5432` |
| In a Kubernetes pod | The Kubernetes Service name (e.g. `postgres:5432`) or the managed database's hostname |

So `db`-style names are used **anywhere the caller is itself in a container on the same network**, not only in Kubernetes.

### How do I run the CI on GitHub?
- **Nothing to "run" by hand:** GitHub runs the workflow on its own at every `git push`, because of `on: push` in the file.
- **The file must be at `.github/workflows/ci.yml`** (a folder named `workflows`). GitHub ignores YAML files anywhere else.
- **You need a GitHub repo:** create an empty one on github.com, link it with `git remote add origin <url>`, then commit and `git push -u origin main`.
- **Where to see the result:** the **Actions** tab of the repo. Each push gets a green ✓ or a red ✗, and you can click it to see each step's logs.

### In GitHub Actions CI, which address does the job use for Postgres?
- **The runner VM is the "host"**, like your laptop. Our steps (`alembic`, `pytest`) run **directly on the VM**, not in a container.
- **Postgres runs in a container** on that VM (`services: db:`). `ports: 5432:5432` publishes it on the VM.
- So it's the same as on your laptop: from the host, use **`localhost` + the left port**, which gives `localhost:5432`.
- It's 5432 only because both numbers are the same. With `5433:5432`, it would be `localhost:5433`.
- **`db:5432`** (service name + right port) would only apply if the job itself ran in a container (`container:` in the workflow). We don't do that.
- **Why not `db:5432`:** the name `db` only exists **inside Docker's network**. The VM isn't in that network, so it can't resolve `db`. It's the same as `uv run pytest` on Windows, which can't reach `db:5432` either.
- **My laptop uses 5439, CI uses 5432: is that OK?** Yes. CI doesn't read `docker-compose.yaml`: the workflow declares its own Postgres with its own `ports:`. The CI VM is fresh and empty, so 5432 is free. Each place uses `localhost` + **its own** left port: `localhost:5439` in `.env` on the laptop, `localhost:5432` in the workflow's `DATABASE_URL`. (You can also put `5439:5432` in the workflow and use `localhost:5439` there, if you prefer the same number.)

### Who creates the database, the user and the password?
**Docker Compose does, through the Postgres image.** On the **first** start, the image reads `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` and creates that user, that password and that database. You don't create anything by hand. "tenderradar" is just a name we picked; any name works.

`DATABASE_URL` in `.env` must then repeat the **same** values:
```
postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE
postgresql+psycopg://tenderradar:tenderradar@localhost:5432/tenderradar
```
- `postgresql+psycopg`: the database type + the driver SQLAlchemy uses (≈ `jdbc:postgresql:`)
- `HOST:PORT`: `localhost` + the **left** port when the app runs on your laptop, or `db:5432` when it runs in Compose

> **Trap:** these variables are read **only when the data volume is empty**. If you change them later, nothing happens. Reset with `docker compose down -v` (`-v` deletes the volume, so all data is lost) and start again.
> In production, the password comes from a secret, never a value written in a file.

### Does Ollama in a container keep my laptop fast?
No. A container still uses the laptop's CPU and RAM. To keep it light: use a small model in development, stop the container when it's not needed (`docker compose stop`), and test against a fake LLM.

### Is kind OK for production?
No. kind runs Kubernetes inside Docker on one machine, for local tests only. Production is a managed cluster (OKE, EKS…).

### Can we use EKS instead of OKE?
Yes, but EKS bills the control plane every hour, and free credits run out. So: OKE (free) for the always-on demo, plus a few days on EKS with the same Helm chart, then `terraform destroy`. See D9 in [tech-decisions.md](tech-decisions.md).

### Where does `docker-compose.yml` go?
At the project root, next to `pyproject.toml`, never in `src/`. `src/` only contains Python code that gets packaged (like `pom.xml` sitting next to `src/` in Java).

---

## Python ecosystem

| Tool | What it does | Java equivalent |
|---|---|---|
| **uv** | Installs Python, creates `.venv`, manages dependencies | Maven + SDKMAN |
| `pyproject.toml` / `uv.lock` | Project file / exact pinned versions | `pom.xml` / a lock file |
| **FastAPI** | Web framework: routes, validation, `/docs` | Spring Web |
| **uvicorn** | The web server that runs the FastAPI `app` | Tomcat |
| **Pydantic** | Validates external input (requests, config) | Bean Validation + DTOs |
| **pydantic-settings** | Reads env variables / `.env` into a typed class | `@ConfigurationProperties` |
| **SQLAlchemy** | ORM: maps classes to tables, builds SQL | JPA / Hibernate |
| **Alembic** | Versioned database migrations | Flyway / Liquibase |
| **psycopg** | The Postgres driver | JDBC driver |
| **httpx** | HTTP client to call other APIs | `RestTemplate` / `WebClient` |
| **pytest** | Tests; fixtures are injected by parameter name | JUnit + `@BeforeEach` |
| **ruff** | Lint + format | Checkstyle + Spotless |
| **mypy** | Checks type hints | The compiler's type checks |

### Is uvicorn like Tomcat?
Yes: it listens on the port and passes each request to the `app`. In Spring Boot, Tomcat is embedded inside your app. In Python you start uvicorn, and it loads your `app`. `fastapi dev` starts uvicorn with auto-reload.

### Do I need `__init__.py`?
Yes, one in every folder that is a package. Python 3 sometimes works without it, but pytest, mypy and the `src/` layout expect it.

### What is a connection pool? "One pool for the app, one session per request"
- **Opening a database connection is slow** (network, login, setup). Doing it on every request would waste time.
- **The pool** (`engine`) opens a few connections once and keeps them open. When code needs the database, it **borrows** one and gives it back afterwards, without closing it. One pool for the whole app, created at startup.
- **A session** is the short-lived "unit of work" for one request: it borrows a connection from the pool, runs the queries, tracks the objects, and commits or rolls back. When the request ends, the session closes and the connection goes **back to the pool**, ready for the next request.

> **Java:** the pool = HikariCP behind your `DataSource` (Spring Boot sets it up for you). The session = the `EntityManager` of one request/transaction.
> Like a car-rental desk: the pool is the parking lot (a few cars always ready), a session is one rental (take a car, drive, return it).

### What does `uv run fastapi dev src/tenderradar/api/main.py` do?
| Part | Meaning |
|---|---|
| `uv run` | Run the next command inside the project's `.venv` |
| `fastapi` | The command-line tool installed by `fastapi[standard]` |
| `dev` | Development mode: **reloads on every save**, listens only on `127.0.0.1:8000` (your laptop) |
| `src/tenderradar/api/main.py` | The file that holds the `app = FastAPI()` object. The tool finds the variable named `app` |

Under the hood it starts **uvicorn** (the server), which loads `app` and listens on port 8000. Same as `uv run uvicorn tenderradar.api.main:app --reload`.
In Docker/Kubernetes you use `fastapi run ...` instead: no reload, and it listens on `0.0.0.0` so traffic from outside the container can reach it.
> **Java:** `dev` ≈ `mvn spring-boot:run` with DevTools; `run` ≈ `java -jar app.jar`.

### Why a `client` fixture and not just `client = TestClient(app)` at the top of the test file?
Both work (FastAPI's own docs use the global one). The fixture is better as the project grows:
- **Fresh per test:** each test gets its own client, so no state leaks between tests (≈ `@BeforeEach` vs a `static` field).
- **Shared without imports:** in `conftest.py`, every test file gets it just by naming a parameter `client`.
- **Room for setup and cleanup:** later the fixture can swap the real database for a test one (`app.dependency_overrides`), or use `with TestClient(app) as c: yield c` to run the app's startup/shutdown code. The global variable can't clean up after itself.
- **Created only when needed:** tests that don't ask for `client` never build it.

### `fastapi dev` vs `fastapi run`
Both start the app with uvicorn. `dev` is for coding: it reloads on save and listens on `127.0.0.1` only. `run` is for production (Docker, Kubernetes): no reload, and it listens on `0.0.0.0`. ≈ `mvn spring-boot:run` + DevTools vs `java -jar`.

### What does `uv run pytest` run?
**All the tests** (≈ `mvn test`). pytest searches the folder for files named `test_*.py` or `*_test.py`, and inside them runs every function whose name starts with `test_`.

| Command | Runs |
|---|---|
| `uv run pytest` | All tests |
| `uv run pytest tests/test_health.py` | One file |
| `uv run pytest tests/test_health.py::test_health_says_ok` | One test (≈ `-Dtest=Class#method`) |
| `uv run pytest -k boamp` | Tests whose name contains "boamp" |
| `uv run pytest -v` | Shows each test name and its result |
| `uv run pytest -x` | Stops at the first failure |

### mypy says `Missing named argument "database_url" for "Settings"`
mypy doesn't know that `BaseSettings` fills its fields from the environment, so it thinks `Settings()` forgot a required argument. Fix: turn on Pydantic's mypy plugin in `pyproject.toml`:
```toml
[tool.mypy]
plugins = ["pydantic.mypy"]
```

### ruff check, ruff format, mypy, pytest: who does what?
| Command | Checks | Runs your code? | Java equivalent |
|---|---|---|---|
| `ruff check .` | **Lint:** likely bugs and bad patterns (unused imports, unused variables, undefined names…) | No | Checkstyle / SonarLint |
| `ruff format .` | **Layout:** rewrites files to one style (spaces, quotes, line length). Changes files; `--check` only reports | No | Spotless / IntelliJ "Reformat Code" |
| `mypy src tests` | **Types:** wrong types, `None` where a value is required, wrong arguments | No | The compiler's type checks |
| `pytest` | **Behaviour:** does the code do the right thing? | **Yes** | JUnit |

The first three read the code without running it (static checks): fast, and they catch mistakes before tests. Only pytest runs the code. You need all four: clean code can still give wrong results, and passing tests can still hide a type bug.

### What does `uv run X` do?
It runs X inside the project's `.venv`. No need to "activate" anything.

---

## Migrations (Alembic)

### How do Alembic migrations work, and why not let the ORM create the tables?
- **We do use an ORM:** SQLAlchemy. Alembic is made by the same author and works with it.
- **The ORM could create the tables itself** (`Base.metadata.create_all()`, ≈ Hibernate `ddl-auto=update`). But it only creates **missing** tables. It never safely changes a column, renames, or migrates data, and it keeps no history. That's dangerous in production, which is why Spring projects use Flyway instead of `ddl-auto` there.
- **The flow with Alembic:**
  1. Change the model class in `db/models.py` (add a table or a column).
  2. `alembic revision --autogenerate -m "..."`: Alembic compares your classes with the real database and **writes the script** for the difference.
  3. **Read the script** and fix it if needed (it can miss renames).
  4. `alembic upgrade head`: applies it.
- **How each database knows what's left to run:** Alembic keeps an `alembic_version` table in every database with the last migration applied. `upgrade head` runs only the missing ones, in order. Your laptop, CI and production each catch up on their own.
- **In production:** `alembic upgrade head` runs at deploy time, before the new app version starts (for example as a Kubernetes Job).

> **Java:** SQLAlchemy ≈ Hibernate; Alembic ≈ Flyway (`flyway_schema_history` ≈ `alembic_version`). The only difference: Alembic can **write** the script for you from the model classes.

### What are the files Alembic generates?
`alembic init migrations` creates a few files once. Then each `alembic revision` adds one file to `versions/`.

| File | What it is | Do I touch it? |
|------|------------|----------------|
| `alembic.ini` (project root) | Alembic's settings: where the migrations folder is, log format. It also has a DB URL line, but we ignore it. | Almost never |
| `migrations/env.py` | The code Alembic runs before every command. It answers two questions: **which database?** (we point it to our `.env` through `get_settings()`) and **which models to compare with?** (`target_metadata = Base.metadata`, needed for autogenerate). | **Once**, at setup |
| `migrations/script.py.mako` | The template for each new migration file. | Never |
| `migrations/versions/xxxx_message.py` | **One file per schema change.** This is the real migration. | Read and fix after autogenerate |

**What's inside a migration file (the ones in `versions/`):**
- **`revision`:** this migration's ID (a random string like `3f2a9c1b`).
- **`down_revision`:** the ID of the previous migration. That's how Alembic knows the order: each file points to the one before it, like a chain. The first one has `None`.
- **`upgrade()`:** what to do to move forward (create a table, add a column).
- **`downgrade()`:** how to undo it (drop that table or column). It's used to roll back.
- The `op.` calls in them (`op.create_table`, `op.add_column`, `op.execute("raw SQL")`) are Alembic's commands for changing the schema.

**How it fits together:** `upgrade head` reads `alembic_version` in the database (for example `3f2a9c1b`), follows the chain from there to the newest file, and runs each `upgrade()` in order.

> **Java:** `versions/` ≈ Flyway's `db/migration/` folder. Flyway orders files by their name (`V1__`, `V2__`); Alembic orders them with `down_revision`. `env.py` ≈ the `spring.flyway.*` settings.

### What does `uv run alembic revision -m "enable pgvector"` do?
- It creates **one new, empty migration file** in `versions/`. The file name contains the message, and `upgrade()` and `downgrade()` just say `pass`. It runs **nothing** on the database.
- **No `--autogenerate`** means Alembic doesn't compare anything, so **you write the content yourself**. Here that's `CREATE EXTENSION vector` in `upgrade()` and `DROP EXTENSION` in `downgrade()`.
- **Why by hand:** autogenerate only sees tables and columns from the model classes. A Postgres extension isn't in any model, so it can't detect it. (Also, at that point we have no models yet.)
- Then `alembic upgrade head` actually runs it.

> **Java:** like creating an empty `V1__enable_pgvector.sql` for Flyway and writing the SQL yourself.

### With `--autogenerate`, does Alembic write `upgrade()` and `downgrade()` itself?
- **Yes, both.** For each difference it writes the step forward in `upgrade()` and its opposite in `downgrade()`: `create_table` ↔ `drop_table`, `add_column` ↔ `drop_column`, `create_index` ↔ `drop_index`.
- **You still read it**, because it can be wrong or incomplete:
  - **A rename** looks like "drop the old column + add a new one", which **loses the data**. Fix it to `alter_column(..., new_column_name=...)`.
  - **Things outside the models** (extensions, raw SQL, data changes) aren't detected. Add them by hand.
  - **Some details** (a changed type or default value) are sometimes missed.

### Does Alembic run all the files every time? How does it detect a schema change?
**No.** There are two separate commands, and **you run both yourself** (in production, the deploy runs `upgrade`):

| Command | What it does | Compares |
|---------|--------------|----------|
| `alembic revision --autogenerate -m "..."` | **Writes** a new file in `versions/`. Runs nothing on the database. | Your model classes (`Base.metadata`) **vs the real database** (not vs the old files) |
| `alembic upgrade head` | **Runs** the files the database hasn't run yet | The ID in `alembic_version` **vs the newest file** |

**Example with two migrations:**
1. **First file:** it creates the `tenders` table. Its ID is `a1`, and its `down_revision` is `None`.
   - `upgrade head`: the database has no version yet, so `a1` runs. Now `alembic_version` = `a1`.
2. **You add a `region` column** to `TenderRow` in `db/models.py`. The database doesn't change yet.
3. **`alembic revision --autogenerate -m "add region"`:** Alembic connects to the database and sees that the model has `region` but the `tenders` table doesn't. It writes file `b2` (`down_revision = a1`), whose `upgrade()` adds the `region` column and whose `downgrade()` drops it.
4. **You read `b2`** and fix it if needed.
5. **`alembic upgrade head`:** the database is at `a1`, so only `b2` runs. Now `alembic_version` = `b2`.
6. **Run `upgrade head` again:** nothing happens, because the database is already at the newest file.

**A new database** (a teammate's laptop, CI, prod for the first time) starts with no version, so it runs `a1`, then `b2`, in the chain's order.

**Trap:** autogenerate refuses to run ("Target database is not up to date") if your database hasn't run all the files yet. Run `upgrade head` first, so it compares against the right schema.
- **The normal cycle:** before you start, `alembic_version` **equals** the newest file. Change the model → autogenerate writes a new file (now the database is one file behind, which is normal) → `upgrade head` → equal again.
- **"Not up to date"** means the ID in `alembic_version` isn't the newest file in `versions/`. Example: you pulled a teammate's `b2` (it adds `region`), but your database is still at `a1`.
- **Why refuse:** the database has no `region` column yet. If autogenerate compared your models against it now, it would write a new file that adds `region` again, a duplicate of `b2`. Running `upgrade head` first brings the database to `b2`, so autogenerate only picks up **your** new change.


---

## Project structure

| Folder | Holds | Uses | Java equivalent |
|---|---|---|---|
| `api/` | Routes only (thin) | FastAPI | `@RestController` |
| `db/` | Tables + repository functions. The **only** place with SQLAlchemy | SQLAlchemy | `@Entity` + `@Repository` |
| `domain/` | Business models (`Tender`) and rules. No database, no framework | Plain Python | Entities + business rules |
| `collector/` | `BoampClient`, `TedClient` call the external APIs. `run.py` puts it all together | httpx | REST clients + a `@Service` |
| `tests/` | Tests and fixtures, outside `src/` | pytest | `src/test/java` |

- External APIs are called in `collector/` with **httpx**, not with SQLAlchemy.
- `domain/` is closer to entities + business rules than to a service. The "service" role (fetch → map → save) is `collector/run.py`.

---

## Database and AI choices

### Why Postgres and not Oracle 23ai?
Oracle 23ai has vector search too, and it was a valid option. Postgres + pgvector won because:
- it's what Python/AI job offers ask for;
- it's a small free container that runs in Compose and in Kubernetes;
- it runs on any cloud, so moving to EKS is easy.

Oracle's free edition is heavy and limited (about 2 GB RAM, 12 GB of data), and its Always Free Autonomous DB runs outside the cluster.

### Can SQLAlchemy, LangChain and LlamaIndex work with Oracle?
Yes, all three. Postgres simply has many more examples and tutorials.
- **SQLAlchemy:** the ORM (like JPA).
- **LangChain:** glue code for LLM apps (models, prompts, steps, vector stores). We use it in v2 for RAG (D12), because job offers ask for it.
- **LlamaIndex:** focused on RAG (split, embed, retrieve documents). Left out to avoid two tools doing the same job.

### How does the LLM know which company we're talking about?
We send the company profile **with** the tender in each request, behind the scenes. The LLM doesn't remember anything between calls.

### What does "matching in 3 stages" (D4) mean?
Each night, for each company:
1. **Rules (cheap):** still open, in the company's region, value in range.
2. **Similarity:** keep the ~20 tenders closest to the profile (vectors in pgvector).
3. **LLM:** score only those 20, with reasons and red flags.

This way the slow LLM never reads thousands of tenders.

### What is the tender page?
F6: every tender has its own page with the summary, the key facts and the source of each fact.

### Free demo vs what a company would use in production?
See the "Free demo vs enterprise production" section in [tech-decisions.md](tech-decisions.md): managed Kubernetes, a hosted LLM, managed Postgres, Vault, SSO, Datadog…

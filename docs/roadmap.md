# Roadmap: how we build it

**Rule:** every phase ends with something that **runs and is tested**. No phase starts with AI: first real data, then a simple version without AI (the baseline), then the AI improves it.

| Phase | Goal                                                | Features                 | You learn                                             |
|-------|-----------------------------------------------------|--------------------------|-------------------------------------------------------|
| 0     | Empty project that runs, tests and starts in Docker | –                        | Python project setup, FastAPI, Docker Compose, CI     |
| 1     | Real tenders in our database every night            | F2                       | HTTP clients, SQLAlchemy, migrations, idempotent jobs |
| 2     | See tenders through the API                         | F6 (no AI yet)           | FastAPI routes, Pydantic schemas, pagination          |
| 3     | First matches without AI (baseline)                 | F4 stage 1, F5           | Business rules in code, testing rules                 |
| 4     | AI understands each tender                          | F3                       | Ollama, prompts, structured output, evaluation        |
| 5     | AI matching                                         | F4 stages 2–3            | Embeddings, pgvector, LLM scoring                     |
| 6     | AI builds the company profile                       | F1                       | Background tasks, reading websites                    |
| 7     | Users get the value                                 | Front end, login, F7, F8 | Auth, data isolation, email                           |
| 8     | Online for everyone                                 | F9                       | Docker images (arm64), Helm, Terraform, OKE           |

**How to do each step:** commands, files and classes are in [build-guide.md](build-guide.md).

**Why start with F2 (collector)?** Every other feature reads tenders. It uses real APIs and needs no AI, and its results are easy to check: "are yesterday's BOAMP tenders in the database?"

---

## Phase 0. Project skeleton
**Choices to confirm first** (they become decision D13):
- **uv** to manage Python, the virtual environment and dependencies (one tool instead of pip + venv; fast and now common in job offers).
- **SQLAlchemy 2 + Alembic** for the database and its migrations (the equivalent of JPA + Flyway). **psycopg 3** as the driver.
- **httpx** to call BOAMP and TED. **pydantic-settings** to read config from environment variables.
- **pytest**, **ruff** (lint + format) and **mypy** (type checks).

**Steps:**
1. Create the project with uv, add the dependencies, and commit.
2. Create the folders:
   ```
   TenderRadar/
   ├── src/tenderradar/
   │   ├── api/          FastAPI routes
   │   ├── collector/    BOAMP + TED clients
   │   ├── db/           tables and sessions
   │   ├── domain/       business models and rules (no FastAPI, no SQL)
   │   └── config.py     settings from environment variables
   ├── tests/
   ├── migrations/       Alembic
   ├── docker-compose.yml
   └── pyproject.toml
   ```
3. Add a `/health` endpoint and its test.
4. Docker Compose: Postgres with pgvector. The app connects to it, and `/health` also checks the database.
5. First Alembic migration: enable the `vector` extension.
6. GitHub Actions: on every push, run ruff, mypy and pytest.

**Done when:** one command starts everything, `/health` answers "ok, database ok", and CI is green.

## Phase 1. Collector (F2)
1. Write down the fields we keep for a tender (source, source id, title, buyer, deadline, region, CPV codes, value, URL, raw JSON). Write them in `domain/` first, without the database.
2. BOAMP client: fetch the tenders published since a given date, page by page. Test it with a **saved real response** (a fixture), not the live API.
3. Map a BOAMP record to our tender model. Test the mapping with the 2 real samples we already fetched (the printing contract and its rectificatif).
4. Create the `tenders` table and its migration. Save with an **upsert on (source, source id)** (D3).
5. Save a checkpoint: the date of the last successful run, so the next run starts from there.
6. A command that runs the collector once. Running it twice must not create duplicates (test this).
7. Same for TED: client, mapping, tests.
8. Retries when an API call fails, and a log line at the end of each run (how many new tenders and how many updated).

**Done when:** running the command fills the database with real tenders from both sources, and running it again changes nothing.

## Phase 2. Read tenders through the API
1. `GET /tenders`: list with filters (region, deadline after) and pagination.
2. `GET /tenders/{id}`: the tender page data (official facts only for now).
3. Pydantic response schemas, separate from the database tables.
4. API tests with a test database.

**Done when:** `/docs` shows real tenders you can filter.

## Phase 3. Baseline matching without AI
1. The `companies` and `profiles` tables. Create the 3 demo profiles by hand (no AI yet).
2. Stage 1 rules (D4): still open, in the company's regions, value in range, plus keywords.
3. Store the results in a `matches` table.
4. `GET /companies/{id}/matches`: the feed (F5), read from stored results only.
5. Build the **evaluation set**: 30 real tenders labelled by hand as "fits" or "doesn't fit" an IT company.
6. Measure the baseline's precision on that set. This is the number the AI must beat.

**Done when:** each demo company gets a match list, and we know how good rules alone are.

## Phases 4–8 (detailed when we reach them)
- **4. AI understanding (F3):** Ollama in Docker Compose with a small model, then a summary and key facts for each tender as validated JSON (Pydantic). Official fields win. Measured on the 30 tenders.
- **5. AI matching (F4):** embeddings with bge-m3 into pgvector, the top 20 by similarity, then an LLM score with reasons and red flags. Compare with the baseline.
- **6. AI profile (F1):** read the company's website in the background, draft the profile, and let the user validate it.
- **7. Users:** front end (technology to decide), login, data isolation between companies, daily email (F7), 👍/👎 (F8).
- **8. Deployment:** arm64 images, Helm chart, Terraform for OKE, CI/CD, demo accounts (F9).

## Before writing code
These business rules are still open (see the open questions in [features-v1.md](features-v1.md)):
- The score above which a tender counts as a match (60?).
- Top 5 matches in the email, or all of them.
- One profile per company, or several.

None of them block phases 0–2.

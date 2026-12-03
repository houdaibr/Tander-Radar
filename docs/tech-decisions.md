# Technical decisions and trade-offs

Each decision gives the choice, the options we considered, why we chose it, and what we give up.
**Rule:** never rewrite an accepted decision. If we change our mind, add a new one that says "replaces Dx", so the reasoning stays visible.

| #   | Decision                                             | Status       |
|-----|------------------------------------------------------|--------------|
| D1  | Official APIs (BOAMP + TED), no scraping in v1       | Accepted     |
| D2  | Collect all sectors, tune quality for IT             | Accepted     |
| D3  | Update modified tenders, not just add new ones       | Accepted     |
| D4  | Matching in 3 stages: rules → similarity → LLM       | Accepted     |// I m not sure what u mean by this
| D5  | Delivery: multi-company web app + daily email        | Accepted     |
| D6  | PostgreSQL + pgvector                                | Accepted     |
| D7  | Open-source LLM via Ollama, swappable through config | Accepted     |
| D8  | Ollama in Docker for local development               | Accepted     |
| D9  | Hosting: Oracle OKE free tier (EKS compared)         | **Proposed** |
| D10 | v2 scope: RAG, scraping, MCP                         | Accepted     |
| D11 | Python + FastAPI                                     | Accepted     |
| D12 | LangChain for v2 RAG                                 | Accepted     |

Also see [Free demo vs enterprise production](#free-demo-vs-enterprise-production): what a paid, real deployment would swap in.

---

## D1. Official APIs, no scraping in v1
- **Options:** the BOAMP + TED APIs · scraping buyer platforms · both.
- **Choice:** the APIs only. Both are free, need no key and return structured data. We checked both with real tenders on 2026-11-29.
- **Gains:** clean, legal, stable data, with no HTML parsing to break.
- **Gives up:** some small tenders (MAPA) published only on buyer platforms. They're covered in v2.

## D2. Collect all sectors, tune quality for IT
- **Options:** collect IT only · **collect everything, focus the evaluation and demo on IT**.
- **Choice:** collect everything. What we collect and who we target are separate decisions.
- **Gains:** any profile can be matched without re-fetching data, and quality is measured clearly on one sector.
- **Gives up:** more storage and more tenders to analyse each night (mitigated by D4), and non-IT quality isn't measured in v1.

## D3. Update modified tenders
- **Options:** insert new tenders only · **upsert by source id**.
- **Choice:** upsert. When a tender changes ("rectificatif"), we update it and re-run its analysis and matches.
- **Gains:** deadlines are always current, and running the job twice gives the same result (it's idempotent).
- **Gives up:** amendments must be linked to the original notice, and changed tenders cost extra AI calls.// not sure what u mean by this ?

## D4. Matching in 3 stages
- **Options:** the LLM on every company × tender pair (too slow) · keywords only (too noisy: "informatique" returned a printing contract) · **a funnel**.
- **Choice:**
  1. **Rules:** still open, in the company's regions, value in range.
  2. **Similarity:** keep the top N (e.g. 20) closest to the profile.
  3. **LLM:** score 0–100 with reasons and red flags for those N.

  A **rules-only baseline is built first**, to prove the AI improves on it.
- **Gains:** fast and cheap, and every stage can be measured.
- **Gives up:** a good tender can be dropped early. We watch for this with the evaluation set and tune N.// what u mean by this, gives a concrete example

## D5. Delivery: multi-company web app + daily email
- **Options:** one shared demo dashboard · **each company logs in to its own matches, plus an email** · the user's AI assistant (MCP).
- **Choice:** web app + email in v1. The output screens get designed **before** the pipeline ("working backwards").// same here what u mean by this ?
- **Gains:** works on its own for the demo and for real users, and the email brings users back.
- **Gives up:** we need authentication, data isolation between companies and a front end.// not sure what u mean by this ?

## D6. PostgreSQL + pgvector
- **Options:** **Postgres + pgvector** · Postgres + a separate vector database (Qdrant…) · NoSQL.
- **Choice:** Postgres + pgvector. One database covers relational data, semantic search and French full-text search, and one query can mix them.
- **Gains:** one system to run and learn, free, and ready for RAG in v2.
- **Gives up:** a dedicated vector database scales further. We'll never need that.

## D7. Open-source LLM via Ollama, swappable through config
- **Options:** a paid hosted API · a hosted free tier (rate-limited, terms change) · **open-weight models through Ollama**.
- **Choice:**
  - **LLM:** Qwen 2.5 7B Instruct, to be compared against Mistral 7B on the evaluation set.
  - **Embeddings:** bge-m3 (multilingual).
  - The code calls **an OpenAI-compatible API**, set by `base_url`, `api_key` and `model`. Switching provider = changing config, not code.
- **Gains:** €0, no data leaves our server, no rate limits. A slow CPU is fine because the AI runs in the **nightly batch**.
- **Gives up:** less accurate than the top hosted models (measured with the evaluation set), it needs about 6–8 GB of RAM, and live features run in the background.

## D8. Ollama in Docker for local development
- **Options:** install it on Windows · **a Docker container started with Docker Compose** · use the one in the cloud.
- **Choice:** a container with a **small model** (1.5B–3B) for development; the 7B model only in production.
- **Note:** a container still uses the laptop's CPU and RAM. To keep the laptop fast, use a small model, stop the container when it's not needed, and test against a fake LLM.
- **Gains:** one command to start and stop, and the same setup as production.
- **Gives up:** the dev model gives worse answers. Quality is judged only on the 7B model.

## D9. Hosting: Oracle OKE free tier (EKS compared) · Proposed
**Need:** real managed Kubernetes with about 8 GB of RAM free for Ollama, plus Postgres, the API and the jobs, at €0.

|                                 | **AWS EKS**                                                 | **Oracle OKE (basic)**                      | One free VM + k3s   |
|---------------------------------|-------------------------------------------------------------|---------------------------------------------|---------------------|
| Control plane                   | Paid per hour, even when idle                               | Free                                        | You run it yourself |
| Nodes big enough for a 7B model | Not in the free tier                                        | Always Free ARM: up to 4 CPUs and 24 GB RAM | Same free VM        |
| Monthly cost                    | Paid (new-account credits only cover it for a limited time) | €0                                          | €0                  |
| Job-market value                | ⭐ Most asked for                                            | Less common                                 | Low                 |

- **Can we use EKS?** Yes, technically. But it isn't free: the control plane is billed every hour, and the nodes need enough RAM for Ollama. Any free credits on a new AWS account run out, and then it's a monthly bill.
- **Choice (proposed):** **OKE** for the always-on demo, provisioned with Terraform. The Kubernetes manifests and Helm chart don't depend on the provider, so **deploying the same app on EKS for a few days** to learn it (then destroying it with Terraform) stays possible.
- **Gives up (OKE):**
  - The nodes are **ARM**, so images must be built for `arm64`.
  - Free capacity is often unavailable in busy regions.
  - Idle free resources can be reclaimed, and the terms can change.
  - A credit card is needed to verify the account.
- **Before accepting:** check the current free tier terms of both providers at sign-up.

## D10. v2 scope: RAG, scraping, MCP
- **Choice:** these move to v2:
  - **RAG on the tender documents:** they sit on buyer platforms, often behind logins.
  - **Scraping buyer platforms:** fragile and legally sensitive.
  - **MCP server:** a second channel, and already a known skill.
- **Gains:** v1 stays small enough to finish and deploy, and v2 adds a new skill (RAG) on a working product.
- **Gives up:** v1 can't answer detailed questions about a tender's documents.

## D11. Python + FastAPI
- **Options:** Java + Spring (known stack) · **Python + FastAPI**.
- **Choice:** Python + FastAPI. It matches AI and DevOps job offers and the AI ecosystem, with typed validation (Pydantic), automatic API docs and async support.
- **Gives up:** slower to build at first, and weaker static typing than Java (we compensate with type hints, mypy and Pydantic).

## D12. LangChain for v2 RAG
- **Options:** plain calls to Ollama + SQL on pgvector · **LangChain** · LlamaIndex · both.
- **Choice:** LangChain for the v2 RAG on tender documents (V2-1). It is the framework AI job offers ask for most, and LangGraph (its agent part) is a natural next step.
- **Fits v1 choices:** it talks to Ollama (`langchain-ollama`) and to pgvector (`langchain-postgres`), so D6 and D7 stay unchanged.
- **Gains:** a skill job offers ask for, with ready-made parts for splitting documents, retrieving chunks and citing sources.
- **Gives up:** an extra layer of abstraction that changes often between versions. v1 stays without it (plain calls), and LlamaIndex is left out to avoid two tools doing the same job.

---

## Free demo vs enterprise production
The choices above aim for **€0 and learning**. A company running this for real would swap some parts for managed or paid services. The design keeps each swap cheap: the AI provider is set in config (D7), it's standard Postgres (D6), and the Helm chart doesn't depend on the cloud provider (D9).

| Part            | Our demo (free)                                 | Typical enterprise production                                              | Why they pay for it                           |
|-----------------|-------------------------------------------------|----------------------------------------------------------------------------|-----------------------------------------------|
| Kubernetes      | Oracle OKE, free ARM nodes                      | AWS EKS / Azure AKS / Google GKE, autoscaling across several zones         | Uptime guarantees (SLA), support, scaling     |
| LLM             | Ollama + Qwen 2.5 7B on CPU                     | A hosted API (Azure OpenAI, AWS Bedrock, Mistral API) or vLLM on GPU nodes | Better accuracy, speed, live features         |
| Embeddings      | bge-m3 on Ollama                                | The same model on GPU, or a hosted embeddings API                          | Speed at scale                                |
| Database        | Postgres + pgvector in the cluster              | Managed Postgres with pgvector (AWS RDS / Aurora, Cloud SQL, Azure)        | Automatic backups, replicas, failover         |
| Nightly jobs    | Kubernetes CronJobs                             | The same, or Airflow / Argo Workflows                                      | Retries, history, dependencies between jobs   |
| Secrets         | Kubernetes Secrets                              | Vault or a cloud secrets manager, via External Secrets                     | Rotation, audit trail                         |
| Terraform state | A free storage bucket (to decide)               | A remote backend with locking (S3, Terraform Cloud)                        | Several people working safely                 |
| Email           | A free email tier (to decide)                   | AWS SES / SendGrid with a verified domain (SPF, DKIM)                      | Deliverability, volume                        |
| Login           | The app's own login (to decide)                 | Company SSO (Entra ID, Okta, Keycloak)                                     | Central control of users                      |
| Monitoring      | Prometheus + Grafana in the cluster (to decide) | Datadog / Grafana Cloud, plus LLM tracing (Langfuse, LangSmith)            | Alerts, on-call, AI cost and quality tracking |
| CI/CD           | GitHub Actions (to decide)                      | The same, plus Argo CD (GitOps) and separate staging / prod                | Safe, repeatable releases                     |

**In an interview:** "I built it for €0, but every part can be swapped for its enterprise equivalent without rewriting the app."

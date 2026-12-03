# Architecture overview (high level)

This is the big picture. The low-level design (folders, classes, tables) comes later.

## Flow

```
 BOAMP API ─┐
            ├─► 1. COLLECT (nightly job) ─► 2. UNDERSTAND (AI) ─► 3. MATCH (rules → similarity → AI)
 TED API ───┘          new + updated           summary, facts          score, reasons, red flags
                                │                    │                          │
                                ▼                    ▼                          ▼
                        ┌──────────────────── PostgreSQL + pgvector ────────────────────┐
                        │   tenders · companies · profiles · matches · feedback          │
                        └───────────────┬─────────────────────────────┬──────────────────┘
                                        ▼                             ▼
                              4a. WEB APP (dashboard)        4b. DAILY EMAIL DIGEST
                                 logged-in company              each morning
```

## Components

| Component                 | Job                                                                           | Runs                                        |
|---------------------------|-------------------------------------------------------------------------------|---------------------------------------------|
| **API** (FastAPI)         | Accounts, profiles, match feed, tender pages, feedback                        | Always on                                   |
| **Web front end**         | The dashboard the user sees                                                   | Always on (technology to be decided)        |
| **Collector**             | Fetches new and updated tenders from BOAMP and TED, saves them                | Nightly                                     |
| **AI pipeline**           | Summarizes and extracts facts once per tender, then embeds and scores matches | Nightly, after the collector                |
| **Profile builder**       | Reads a company website and drafts its profile                                | When a company onboards (in the background) |
| **Digest sender**         | Emails each company its new matches                                           | Every morning                               |
| **Ollama**                | Runs the open-source LLM and the embedding model; only reachable internally   | Always on                                   |
| **PostgreSQL + pgvector** | Stores everything, including the vectors for semantic search                  | Always on                                   |

## Key principles

1. **AI runs ahead of time, not while the user waits.** All the heavy AI work happens in the nightly batch. The web app only reads stored results, so it's fast and cheap.
2. **Each tender is analysed once**, and the result is reused for every company.
3. **Official data wins over the AI.** Deadlines, buyers and regions come from the source; the AI fills in the gaps.
4. **Every AI provider is swappable through config** (URL, API key, model name). ([decision D7](tech-decisions.md))
5. **Collect broadly, target narrowly.** We store all sectors, and v1 quality is tuned for IT. ([decision D2](tech-decisions.md))

## Channels (how users get the value)

| Channel                                  | Version |
|------------------------------------------|---------|
| Web app (dashboard + tender pages)       | v1      |// what do u mean by tender page eah tender will ahvea page with key facts
| Daily email digest                       | v1      |
| MCP server (the user's own AI assistant) | v2      |

## Environments

|                        | Local (development)                                                                          | Production                                                                                   |
|------------------------|----------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| Where                  | Your laptop, with Docker Compose                                                             | Oracle OKE, a managed Kubernetes cluster on the free tier ([decision D9](tech-decisions.md)) |
| Ollama                 | A container with a **small** model (fast to develop with) ([decision D8](tech-decisions.md)) | A pod with the full 7B model, reachable inside the cluster only                              |
| Database               | A Postgres + pgvector container                                                              | Postgres + pgvector in the cluster, with a persistent disk                                   |
| Infrastructure as code | –                                                                                            | Terraform (cluster, network, nodes)                                                          |

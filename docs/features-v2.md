# Features: v2 (later)

These wait until v1 works end to end. The reasons are in [tech-decisions.md](tech-decisions.md).


| #    | Feature                                                                                                              | Why later                                                                                                                 |
|------|----------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------|
| V2-1 | **Tender documents (DCE) + RAG Q&A**: ask "which certifications are required?" and get an answer that cites the page | The documents sit on buyer platforms, often behind logins. Needs a document pipeline. ([decisions D10, D12](tech-decisions.md)) |
| V2-2 | **Go/no-go checklist** generated from the DCE                                                                        | Depends on V2-1                                                                                                           |
| V2-3 | **Scraping buyer platforms** for MAPA tenders not on BOAMP                                                           | Fragile and legally sensitive; v1 coverage comes first                                                                    |
| V2-4 | **MCP server**: ask your own AI assistant about your matches                                                         | A second channel; the core must work first                                                                                |
| V2-5 | **Hosted LLM option** (paid, more accurate)                                                                          | Only if the evaluation shows the free model isn't good enough                                                             |
| V2-6 | **Team accounts** (several users per company)                                                                        | Not needed for the demo                                                                                                   |

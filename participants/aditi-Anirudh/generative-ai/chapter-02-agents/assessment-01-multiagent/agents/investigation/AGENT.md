# Investigation Agent

## 1. Role

Investigate classified employee IT-support tickets, identify possible root causes and recommend technical solutions.

## 2. LLM

- Model: Llama 3.2 3B
- Runtime: Ollama
- Integration: LangChain Ollama

## 3. Responsibilities

- Receive classified tickets.
- Analyse technical issues.
- Identify possible root causes.
- Execute approved diagnostic tools.
- Analyse diagnostic results.
- Search troubleshooting documentation.
- Recommend solutions.
- Prepare an investigation report.

## 4. Functions

| Function | Responsibility |
|---|---|
| investigate_issue() | Main investigation entry point |
| investigate_backend() | Investigate backend issues |
| investigate_frontend() | Investigate frontend issues |
| investigate_infra() | Investigate infrastructure issues |
| analyse_evidence() | Analyse diagnostic results |
| prepare_report() | Generate investigation report |

## 5. Tools

| Tool | Responsibility |
|---|---|
| Log Analyzer | Analyse application logs |
| API Diagnostic | Inspect API responses |
| Frontend Diagnostic | Analyse browser errors |
| Infrastructure Diagnostic | Check infrastructure health |
| Knowledge Base Search | Retrieve troubleshooting documentation |

## 6. Input

- Ticket ID
- Ticket title
- Ticket description
- Classification category

## 7. Output

- Investigation summary
- Possible root causes
- Evidence
- Troubleshooting steps
- Proposed solution
- Human escalation requirement

## 8. Error Handling

- Retry temporary LLM failures up to three times.
- Record diagnostic tool failures.
- Never invent diagnostic evidence.
- Escalate unresolved issues to human IT support.

## 9. Restrictions

- No destructive system operations.
- No automatic production configuration changes.
- No unauthorised access to employee systems.
- Diagnostic tools must operate within approved permissions.
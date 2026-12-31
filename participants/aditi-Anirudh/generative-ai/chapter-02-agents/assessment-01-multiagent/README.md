
# Employee IT Support Multi-Agent System

A multi-agent AI assistant designed to automate the initial investigation and handling of employee IT support tickets.

The application uses LangGraph to orchestrate three specialised agents. Each agent performs a specific task, shares information through a common workflow state, and contributes to the final ticket response.

## Architecture

```text
             Employee IT Ticket
                     |
                     v
          Classification Agent
                  (Laya)
                     |
                     v
          Investigation Agent
             (Qwen2.5-Coder)
                     |
              Diagnostic Tools
             /       |       \
        Log Analysis API Check Knowledge Base
                     |
                     v
            Resolution Agent
             (Qwen2.5-Coder)
                     |
              +------+------+
              |             |
              v             v
         Guidance       Escalation
              |             |
              +------+------+
                     |
                     v
                Final Result
```

If an agent fails, the workflow routes the ticket to the Error Handler, which prepares a human-support escalation response.

## Agents and Responsibilities

### 1. Classification Agent

**Model:** Laya Router

Responsibilities:
- Analyse employee ticket titles and descriptions.
- Identify the appropriate technical category.
- Classify tickets into:
  - backend
  - frontend
  - infra
- Pass the classification result to the Investigation Agent.

### 2. Investigation Agent

**Model:** Qwen2.5-Coder 1.5B using Ollama

Responsibilities:
- Investigate the classified IT ticket.
- Analyse available diagnostic evidence.
- Identify possible root causes.
- Search internal troubleshooting documentation.
- Recommend troubleshooting steps.
- Prepare a structured investigation report.

Available tools:

- `analyse_logs` – Analyse supplied application logs.
- `check_api` – Check an approved API endpoint.
- `search_knowledge_base` – Search internal troubleshooting documents.

### 3. Resolution Agent

**Model:** Qwen2.5-Coder 1.5B using Ollama

Responsibilities:
- Receive the investigation report.
- Explain the technical issue in simple language.
- Generate employee-facing troubleshooting guidance.
- Escalate issues requiring human support.

## Information Flow

The agents communicate through a shared LangGraph state.

| Information | Source | Destination |
|---|---|---|
| Ticket ID | Employee input | All agents |
| Ticket title | Employee input | Classification and Investigation |
| Ticket description | Employee input | Classification and Investigation |
| Category | Classification | Investigation |
| Investigation report | Investigation | Resolution |
| Resolution report | Resolution | Final output |
| Error information | Failed workflow node | Error Handler |

## Error Handling

The workflow implements exception handling and conditional routing.

1. Each agent node catches execution exceptions.
2. Error information is stored in the shared workflow state.
3. LangGraph checks the error state after each agent.
4. Failed executions are routed to the Error Handler.
5. The Error Handler creates an escalation response for human IT support.

The system does not claim that a ticket has been fixed without confirmation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| LangGraph | Agent orchestration |
| LangChain | LLM integration and tools |
| Laya Router | Ticket classification |
| Ollama | Local model runtime |
| Qwen2.5-Coder 1.5B | Investigation and resolution |
| Pydantic | Structured data validation |
| Pytest | Testing |

## Project Structure

```text
assessment-01-multiagent/
│
├── agents/
│   ├── classification/
│   │   ├── __init__.py
│   │   ├── AGENT.md
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   └── schemas.py
│   │
│   ├── investigation/
│   │   ├── __init__.py
│   │   ├── AGENT.md
│   │   ├── agent.py
│   │   ├── tools.py
│   │   └── schemas.py
│   │
│   └── resolution/
│       ├── __init__.py
│       ├── AGENT.md
│       ├── agent.py
│       └── schemas.py
│
├── graph/
│   ├── __init__.py
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
│
├── knowledge_base/
│   └── backend_troubleshooting.md
│
├── tests/
│   ├── __init__.py
│   ├── test_classification.py
│   ├── test_investigation.py
│   ├── test_investigation_tools.py
│   └── test_resolution.py
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11 or 3.12.
- Ollama installed.
- Internet access on first run: Laya downloads its model from Hugging Face.
- Qwen2.5-Coder 1.5B model available locally.

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd assessment-01-multiagent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

This includes LangGraph and Laya (`laya==0.7.1`, which also installs PyTorch and Transformers, so the download is large).

### 4. Download the Ollama model

```bash
ollama pull qwen2.5-coder:1.5b
```

Make sure Ollama is running.

### 5. Configure environment variables

Optional. The values below are the defaults, apart from `API_ALLOWED_HOSTS`. To change them, create a `.env` file in the project root:

```env
OLLAMA_BASE_URL=http://localhost:11434
INVESTIGATION_MODEL=qwen2.5-coder:1.5b
API_ALLOWED_HOSTS=localhost,127.0.0.1
```

Do not commit your `.env` file.

## Running the Application

Start the application:

```bash
python main.py
```

Enter the ticket information when prompted.

Example:

```text
Ticket ID: IT-001
Ticket title: Backend API returning HTTP 500
Description: The employee portal cannot retrieve user records.
```

The application will execute the Classification, Investigation and Resolution stages.

## Running Tests

Run all tests:

```bash
python -m pytest -v
```

Run individual test files:

```bash
python -m pytest tests/test_classification.py -v

python -m pytest tests/test_investigation.py -v

python -m pytest tests/test_investigation_tools.py -v

python -m pytest tests/test_resolution.py -v
```

## Safety Considerations

- Diagnostic tools are intended for read-only investigation.
- API checks use an approved host allowlist.
- The agents must not invent diagnostic evidence.
- The agents must not perform destructive operations.
- Issues that cannot be safely investigated are escalated to human IT support.

## Current Limitations

- Automated retry handling is not yet implemented.
- The API diagnostic tool requires additional network-level protections before production deployment.
- The current application is a command-line prototype.
- The workflow requires further end-to-end testing before production use.

## Future Improvements

- Add bounded retries for temporary model and tool failures.
- Add ticket persistence using a database.
- Build an employee-facing web interface.
- Add monitoring and execution logs.
- Integrate with an IT service management platform.
- Add human review and approval workflows.

## Author

Employee IT Support Multi-Agent System

Built using Python, LangGraph, LangChain, Laya Router and Ollama.

# Multi-Agent Customer Support with MCP

This project implements a simple **multi-agent customer support system** powered by an **MCP server** and three cooperating agents:

- `RouterAgent` – routes tasks and orchestrates other agents
- `CustomerDataAgent` – handles customer data via MCP tools
- `SupportAgent` – generates support responses and summaries

The system uses:
- A SQLite database (`customers.db`) with sample customers and tickets
- A FastAPI-based MCP server exposing tools over HTTP
- A Python script that runs three end-to-end scenarios to demonstrate agent-to-agent (A2A) coordination

---

## 1. Setup

### 1.1 Create and activate a virtual environment

```bash
python3 -m venv .venv
# On macOS / Linux:
source .venv/bin/activate
# On Windows (PowerShell):
# .venv\Scripts\Activate.ps1
```

### 1.2 Install dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Initialize the database

Run the following script to create the SQLite database (`customers.db`) and populate it with sample data (customers and tickets):

```bash
python database_setup.py
```

After this step, you should see a file named `customers.db` in the project folder.

---

## 3. Run the MCP server

Start the FastAPI-based MCP server, which exposes the customer tools (such as `get_customer`, `list_customers`, `update_customer`, `create_ticket`, `get_customer_history`):

```bash
uvicorn mcp_server:app --host 0.0.0.0 --port 8000
```

- `mcp_server` is the Python file name: `mcp_server.py`
- `app` is the FastAPI instance defined inside that file

Leave this server **running** in one terminal window.

---

## 4. Run the multi-agent scenarios (end-to-end)

Open **another terminal** (and make sure the same virtual environment is activated), then run:

```bash
python run_scenarios.py
```

This script will:

1. Initialize the three agents:
   - `RouterAgent`
   - `CustomerDataAgent`
   - `SupportAgent`
2. Connect to the MCP server at `http://localhost:8000`
3. Execute **three scenarios** that demonstrate A2A coordination:

### Scenario 1 – Task Allocation

- Input example:  
  *"I need help with my account, customer ID 12345"*
- Flow:
  - RouterAgent asks CustomerDataAgent for customer info (via MCP tool `get_customer`)
  - Based on status, RouterAgent allocates the task to SupportAgent
  - SupportAgent generates an account help response

The script prints a JSON structure containing:
- The customer record
- The support response
- A log list showing step-by-step routing

### Scenario 2 – Negotiation / Escalation

- Input example:  
  *"I want to cancel my subscription but I'm having billing issues"*
- Flow:
  - RouterAgent detects multiple intents (cancellation + billing)
  - RouterAgent first checks with SupportAgent about billing capability
  - Then RouterAgent fetches full customer context via CustomerDataAgent
  - SupportAgent generates a response that both addresses billing and cancellation,
    and mentions escalation for high urgency

The output JSON includes:
- The customer info
- The negotiated response
- A detailed log of interactions between RouterAgent, CustomerDataAgent, and SupportAgent

### Scenario 3 – Multi-Step Coordination

- Goal:
  - For all **active** customers, gather their ticket history
  - Filter **high-priority** tickets
  - Generate a small report summarizing high-priority tickets per customer

- Flow:
  - RouterAgent calls CustomerDataAgent to `list_customers` (status = active)
  - For each customer, RouterAgent calls `get_customer_history`
  - RouterAgent aggregates tickets by customer (only `priority = "high"`)
  - RouterAgent asks SupportAgent to generate a `ticket_report` summary

The output JSON includes:
- A summary (e.g., number of customers with high-priority tickets)
- A `tickets_by_customer` dictionary
- A short natural language `support_report_text`
- A log list showing all intermediate calls

---

## 5. Files in this repository

- `database_setup.py`  
  Initializes the SQLite database and inserts sample data.

- `mcp_server.py`  
  FastAPI MCP server exposing the following tools over HTTP:
  - `get_customer`
  - `list_customers`
  - `update_customer`
  - `create_ticket`
  - `get_customer_history`

- `agents.py`  
  Contains the three agent classes:
  - `RouterAgent`
  - `CustomerDataAgent`
  - `SupportAgent`  
  These classes implement A2A-style coordination and call the MCP server using HTTP.

- `run_scenarios.py`  
  End-to-end demo script that:
  - Initializes agents
  - Runs three scenarios
  - Prints the outputs and logs

- `requirements.txt`  
  Python dependencies for the project.

- `README.md`  
  Setup instructions and a short description of the system.

---

## 6. Conclusion of assignment deliverables

1. **Code Repository (GitHub)**  
   - This project contains:
     - MCP server implementation (`mcp_server.py`)
     - Agent implementations (`agents.py`)
     - Configuration / scripts (`database_setup.py`, `run_scenarios.py`)
     - `requirements.txt` and this `README.md` with setup instructions

2. **Colab Notebook or Python program (end-to-end)**  
   - The `run_scenarios.py` script shows the end-to-end flow and prints out at least **3 scenarios** with A2A coordination.
   - You can also mirror the same flows inside a Colab notebook.

3. **Conclusion**: In the last cell of Colab notebook.
    


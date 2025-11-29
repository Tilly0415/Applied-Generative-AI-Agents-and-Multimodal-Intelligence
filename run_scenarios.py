import importlib
import agents
importlib.reload(agents)

from agents import create_agents

router, data_agent, support_agent = create_agents()
from agents import create_agents
import json

router, data_agent, support_agent = create_agents()

# ---- Scenario 1: Task Allocation ----
print("=== SCENARIO 1: Task Allocation ===")
scenario1_input = {
    "type": "scenario1_task_allocation",
    "customer_id": 12345,
    "query": "I need help with my account, customer ID 12345",
}
scenario1_result = router.handle_task(scenario1_input)
print(json.dumps(scenario1_result, indent=2))

# ---- Scenario 2: Negotiation / Escalation ----
print("\n=== SCENARIO 2: Negotiation / Escalation ===")
scenario2_input = {
    "type": "scenario2_negotiation",
    "customer_id": 12345,
    "query": "I want to cancel my subscription but I'm having billing issues",
}
scenario2_result = router.handle_task(scenario2_input)
print(json.dumps(scenario2_result, indent=2))

# ---- Scenario 3: Multi-Step Coordination ----
print("\n=== SCENARIO 3: Multi-Step Coordination ===")
scenario3_input = {
    "type": "scenario3_multi_step",
}
scenario3_result = router.handle_task(scenario3_input)
print(json.dumps(scenario3_result, indent=2))

# Cell: Reload agents and create agent instances

import importlib
import agents

# Make sure we use the latest version of agents.py
importlib.reload(agents)

from agents import create_agents

# Create the three agents
router_agent, customer_data_agent, support_agent = create_agents()

print("Agents initialized:")
print(" - router_agent:", type(router_agent).__name__)
print(" - customer_data_agent:", type(customer_data_agent).__name__)
print(" - support_agent:", type(support_agent).__name__)

# Cell: Run Scenario 1, 2, 3 with the RouterAgent

import json

# Just to be explicit; you already created them in the previous cell
router = router_agent

# === SCENARIO 1: Task Allocation ===
print("=== SCENARIO 1: Task Allocation ===")
scenario1_input = {
    "type": "scenario1_task_allocation",
    "customer_id": 12345,
    "query": "I need help with my account, customer ID 12345",
}
scenario1_result = router.handle_task(scenario1_input)
print(json.dumps(scenario1_result, indent=2))

# === SCENARIO 2: Negotiation / Escalation ===
print("\n=== SCENARIO 2: Negotiation / Escalation ===")
scenario2_input = {
    "type": "scenario2_negotiation",
    "customer_id": 12345,
    "query": "I want to cancel my subscription but I'm having billing issues",
}
scenario2_result = router.handle_task(scenario2_input)
print(json.dumps(scenario2_result, indent=2))

# === SCENARIO 3: Multi-Step Coordination ===
print("\n=== SCENARIO 3: Multi-Step Coordination ===")
scenario3_input = {
    "type": "scenario3_multi_step",
}
scenario3_result = router.handle_task(scenario3_input)
print(json.dumps(scenario3_result, indent=2))

# One-shot cell: reload agents, create them, and run all 3 scenarios

import importlib
import json
import agents

# Reload agents.py to ensure latest code
importlib.reload(agents)
from agents import create_agents

# Create agents
router_agent, customer_data_agent, support_agent = create_agents()
router = router_agent

print("Agents initialized.")
print("router_agent:", type(router_agent).__name__)
print("customer_data_agent:", type(customer_data_agent).__name__)
print("support_agent:", type(support_agent).__name__)
print("\n")

# === SCENARIO 1: Task Allocation ===
print("=== SCENARIO 1: Task Allocation ===")
scenario1_input = {
    "type": "scenario1_task_allocation",
    "customer_id": 12345,
    "query": "I need help with my account, customer ID 12345",
}
scenario1_result = router.handle_task(scenario1_input)
print(json.dumps(scenario1_result, indent=2))

# === SCENARIO 2: Negotiation / Escalation ===
print("\n=== SCENARIO 2: Negotiation / Escalation ===")
scenario2_input = {
    "type": "scenario2_negotiation",
    "customer_id": 12345,
    "query": "I want to cancel my subscription but I'm having billing issues",
}
scenario2_result = router.handle_task(scenario2_input)
print(json.dumps(scenario2_result, indent=2))

# === SCENARIO 3: Multi-Step Coordination ===
print("\n=== SCENARIO 3: Multi-Step Coordination ===")
scenario3_input = {
    "type": "scenario3_multi_step",
}
scenario3_result = router.handle_task(scenario3_input)
print(json.dumps(scenario3_result, indent=2))
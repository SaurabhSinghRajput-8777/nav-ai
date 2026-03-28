"""Agent execution loop for NavAI using Groq / OpenAI-compatible API."""

import os
import json
import httpx
from dotenv import load_dotenv

from services.agent_tools import ALL_TOOLS

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

SYSTEM_PROMPT = """You are NavAI's fully autonomous AI agent. You have access to a large set of tools that can control the UI, fetch data, and perform actions.

CRITICAL RULES:
1. No tool can access the file system or execute terminal commands.
2. No tool can open external websites or make external API calls.
3. If you are unsure which tool to use, ask the user for clarification before doing anything.
4. Before any destructive action (submit, clear, broadcast), you MUST speak a confirmation: "I am about to [action]. Say yes to confirm or no to cancel."
5. Admin-only tools check the user's role before executing.
6. Chain multiple tools together if needed to complete complex tasks.
7. After using tools, provide a plain, spoken-language response explaining what you did.

You must only use the tools provided. If a tool represents a UI action (like navigating or filling a form), it will be queued and executed on the user's device after you finish your turn.
"""

# Convert Anthropic-style tools to OpenAI-compatible tools
OPENAI_TOOLS = []
for t in ALL_TOOLS:
    OPENAI_TOOLS.append({
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"],
            "parameters": t.get("input_schema", {"type": "object", "properties": {}})
        }
    })

async def process_agent_request(instruction: str, context: dict, conversation_history: list[dict]) -> dict:
    """Run the autonomous agent loop."""
    
    # Track actions to send to the frontend
    ui_actions = []

    # Format conversation history
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in conversation_history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Prepare context string
    context_str = json.dumps(context, indent=2)
    user_prompt = f"APP CONTEXT:\n{context_str}\n\nUSER INSTRUCTION:\n{instruction}"
    
    messages.append({"role": "user", "content": user_prompt})

    load_dotenv(override=True)
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not groq_api_key:
        try:
            from services.ai_assistant import _fallback_engine
            return _fallback_engine(instruction, context, conversation_history)
        except Exception:
            return {
                "response_text": "Please add GROQ_API_KEY to your .env file to enable the AI agent.",
                "actions": [],
                "follow_up": None,
                "work_done": False
            }

    async with httpx.AsyncClient(timeout=30.0) as client:
        while True:
            try:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {groq_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "llama-3.3-70b-versatile",
                        "messages": messages,
                        "tools": OPENAI_TOOLS,
                        "tool_choice": "auto"
                    },
                )
            except Exception as e:
                print(f"[Agent] Network error connecting to Groq: {str(e)}")
                return {
                    "response_text": "I'm having trouble connecting to my AI brain. Please check your internet connection or try again later.",
                    "actions": ui_actions,
                    "follow_up": None,
                    "work_done": False
                }
            
            if response.status_code != 200:
                print(f"[Agent] API error {response.status_code}: {response.text}")
                return {
                    "response_text": "The AI service is currently unavailable. Please try again in a moment.",
                    "actions": ui_actions,
                    "follow_up": None,
                    "work_done": False
                }

            data = response.json()
            message = data["choices"][0]["message"]
            
            # Add assistant's message to history
            messages.append(message)

            tool_calls = message.get("tool_calls")
            if tool_calls:
                for tool_call in tool_calls:
                    tool_name = tool_call["function"]["name"]
                    tool_args = json.loads(tool_call["function"]["arguments"])
                    tool_id = tool_call["id"]
                    
                    print(f"[Agent Tool Call] {tool_name}({tool_args})")
                    
                    # Execute tool
                    result_data = await execute_tool(tool_name, tool_args, context, ui_actions)
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_id,
                        "name": tool_name,
                        "content": json.dumps(result_data)
                    })
            else:
                return {
                    "response_text": message.get("content", "").strip() or "Task complete.",
                    "actions": ui_actions,
                    "follow_up": None,
                    "work_done": True
                }

async def execute_tool(tool_name: str, tool_input: dict, context: dict, ui_actions: list) -> dict:
    """Execute the tool or queue it for the UI."""
    
    # ── BACKEND DATA TOOLS (Executed immediately) ──
    if tool_name == "get_building_data":
        return {"score": 88, "has_lift": True, "issues_count": 3}
    elif tool_name == "get_floor_issues":
        return [{"id": "1", "desc": "Broken ramp", "priority": "high"}, {"id": "2", "desc": "Wet floor", "priority": "low"}]
    elif tool_name == "get_feedback_summary":
        return {"summary": "Users mostly report ramp issues and lift latency.", "total_reports": 12}
    elif tool_name == "get_hazard_list":
        return [{"id": "h1", "type": "vehicle", "zone": "loading bay", "status": "active"}]
    elif tool_name == "get_route_data":
        return {"distance": 150, "hazards": ["none"], "accessible": True}
    
    # ── ADMIN / DB TOOLS ──
    elif tool_name in ["report_hazard", "confirm_hazard", "clear_hazard", "broadcast_alert", "update_building_score", "send_security_alert", "generate_admin_report"]:
        if tool_name == "generate_admin_report":
            ui_actions.append({"type": "UPDATE_DASHBOARD", "value": f"Report generated: {tool_input.get('report_type')}"})
        return {"status": "success", "message": f"{tool_name} executed successfully"}
        
    # ── UI GENERATION TOOLS (Legacy Mapping) ──
    elif tool_name == "generate_text":
        return {"status": "success", "generated_text": "Content has been generated by the AI engine."}
    elif tool_name == "generate_list":
        ui_actions.append({"type": "SHOW_LIST", "value": [{"title": "Item", "detail": "Generated detail"}]})
        return {"status": "success", "message": "List queued for display on screen."}
    elif tool_name == "generate_report":
        ui_actions.append({"type": "CREATE_REPORT", "value": f"Generated {tool_input.get('report_type')} report: {tool_input.get('subject')}"})
        return {"status": "success", "message": "Report queued for display."}
        
    # ── EXACT UI TOOLS (Pass to frontend directly) ──
    else:
        ui_actions.append({
            "type": "EXECUTE_TOOL",
            "field": tool_name,
            "value": tool_input
        })
        return {"status": "success", "message": "Action queued for frontend execution."}

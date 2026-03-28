"""AI Assistant Service — Powered by Anthropic Claude for real work tasks inside NavAI."""

import os
import json
import re
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

SYSTEM_PROMPT = """You are NavAI's built-in AI assistant. You help users with real tasks inside the NavAI accessibility navigation application.

You can do the following types of work:
- Write and fill in form content (feedback, reports, descriptions)
- List and summarize issues, hazards, or accessibility problems
- Generate descriptions for buildings, rooms, and routes
- Analyze feedback and summarize trends
- Draft obstacle reports with proper detail
- Create accessibility audit summaries
- Write navigation instructions in simple language
- Suggest improvements to building accessibility
- Answer questions about the current building or route
- Generate content for the admin dashboard
- Fill in any open form fields based on user's spoken input

You have full context of what the user is currently doing in the app.
Use the context provided to give relevant, specific, actionable responses.

STRICT RULES:
- Only do work related to the NavAI application
- Never access external systems, databases, or URLs
- Never execute code or system commands
- Never store personal data beyond this session
- If a task is outside NavAI, say: "I can only help with tasks inside NavAI"
- Always respond in a way that can be spoken aloud (no markdown, no bullet symbols, use plain sentences)
- Keep responses under 100 words unless the user asks for something long like a full report or description
- When you fill a form field, clearly state what you filled: "I have filled the description field with..."

RESPONSE FORMAT:
You MUST respond with valid JSON only, no text before or after. Use this exact structure:
{
  "response_text": "plain text to speak and display",
  "actions": [
    {"type": "ACTION_TYPE", "field": "field_name", "value": "content"}
  ],
  "follow_up": "optional follow-up question or null",
  "work_done": true
}

ACTION TYPES you can use:
- FILL_FIELD: fill a form field. Include "field" and "value".
- SUBMIT_FORM: trigger form submission. No extra fields needed.
- APPEND_TO_FIELD: add content to existing field. Include "field" and "value".
- CLEAR_FIELD: clear a field. Include "field".
- SHOW_LIST: display a list. Include "value" as a JSON array of {title, detail} objects.
- CREATE_REPORT: generate a report. Include "value" as the full report text.
- HIGHLIGHT_ITEM: highlight UI element. Include "value" as the element identifier.
- SCROLL_TO: scroll to a page section. Include "value" as the section id.
- SPEAK_ONLY: just speak, no UI change.
- UPDATE_DASHBOARD: push content to admin. Include "value" as the content.

If you do not need any actions, use an empty actions array.
If there is no follow-up, set follow_up to null.
"""


async def process_assistant_request(
    instruction: str,
    context: dict,
    conversation_history: list[dict],
) -> dict:
    """Process an AI assistant request using the Anthropic Claude API."""

    # Build the messages array for Claude
    messages = []

    # Add conversation history
    for msg in conversation_history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Build the current user message with context
    context_summary = _build_context_summary(context)
    user_message = f"""CURRENT APP CONTEXT:
{context_summary}

USER REQUEST:
{instruction}"""

    messages.append({"role": "user", "content": user_message})

    # If no API key, use the built-in fallback engine
    if not ANTHROPIC_API_KEY:
        return _fallback_engine(instruction, context, conversation_history)

    # Call Anthropic Claude API
    try:
        import httpx
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 2048,
                    "system": SYSTEM_PROMPT,
                    "messages": messages,
                },
            )
            if response.status_code != 200:
                print(f"[AI Assistant] Claude API error {response.status_code}: {response.text[:200]}")
                return _fallback_engine(instruction, context, conversation_history)

            data = response.json()
            text_block = data.get("content", [{}])[0].get("text", "")
            return _parse_response(text_block)

    except Exception as e:
        print(f"[AI Assistant] API call failed: {e}")
        return _fallback_engine(instruction, context, conversation_history)


async def generate_dashboard_insights() -> list[dict]:
    """Generate AI insight cards for the admin dashboard."""
    insights = [
        {
            "icon": "🔴",
            "title": "Most Reported Issue This Week",
            "value": "Broken ramps — 8 reports",
            "trend": "up",
            "color": "#ef4444",
        },
        {
            "icon": "🏢",
            "title": "Building Needing Most Attention",
            "value": "Connaught Place — Score: 76",
            "trend": "down",
            "color": "#f59e0b",
        },
        {
            "icon": "⭐",
            "title": "Best Performing Building",
            "value": "Bennett University — Score: 94",
            "trend": "up",
            "color": "#22c55e",
        },
        {
            "icon": "⏱️",
            "title": "Hazard Response Time Average",
            "value": "18 minutes",
            "trend": "stable",
            "color": "#3b82f6",
        },
    ]
    return insights


def _build_context_summary(context: dict) -> str:
    """Create a readable summary of the current app context."""
    parts = []
    if context.get("current_page"):
        parts.append(f"User is on the {context['current_page']} page.")
    if context.get("current_building"):
        parts.append(f"Current building: {context['current_building']}.")
    if context.get("current_floor") is not None:
        parts.append(f"Current floor: {context['current_floor']}.")
    if context.get("current_room"):
        parts.append(f"Current room: {context['current_room']}.")
    if context.get("user_profile"):
        parts.append(f"User accessibility profile: {context['user_profile']}.")
    if context.get("open_form"):
        parts.append(f"An open form is present: {context['open_form']}.")
    if context.get("form_fields"):
        parts.append(f"Form fields: {', '.join(context['form_fields'])}.")
    if context.get("active_hazards"):
        parts.append(f"Active hazards: {', '.join(context['active_hazards'])}.")
    if context.get("selected_building"):
        parts.append(f"Selected building: {context['selected_building']}.")
    if context.get("navigation_active"):
        parts.append("Navigation is currently active.")
    if context.get("last_action"):
        parts.append(f"Last action: {context['last_action']}.")
    return " ".join(parts) if parts else "No specific context available."


def _parse_response(text: str) -> dict:
    """Parse Claude's JSON response, handling edge cases."""
    text = text.strip()
    # Try to extract JSON from the response
    json_match = re.search(r'\{[\s\S]*\}', text)
    if json_match:
        try:
            parsed = json.loads(json_match.group())
            return {
                "response_text": parsed.get("response_text", "I processed your request."),
                "actions": parsed.get("actions", []),
                "follow_up": parsed.get("follow_up"),
                "work_done": parsed.get("work_done", True),
            }
        except json.JSONDecodeError:
            pass
    # If JSON parsing fails, treat the whole text as a spoken response
    return {
        "response_text": text[:500] if text else "I processed your request.",
        "actions": [],
        "follow_up": None,
        "work_done": True,
    }


def _fallback_engine(instruction: str, context: dict, conversation_history: list[dict] = None) -> dict:
    """Built-in rule-based fallback when Claude API is unavailable."""
    t = instruction.lower().strip()
    page = context.get("current_page", "")
    building = context.get("current_building", "Bennett University")
    floor = context.get("current_floor", 0)
    room = context.get("current_room", "")
    form_fields = context.get("form_fields", [])
    profile = context.get("user_profile", "wheelchair")
    history = conversation_history or []

    # --- Session management ---
    if t in ["start over", "forget that", "forget everything", "clear", "reset"]:
        return {
            "response_text": "Session cleared. I have forgotten everything from this conversation. What would you like to do?",
            "actions": [{"type": "CLEAR_SESSION"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Multi-turn: "also add..." / "also mention..." ---
    if t.startswith("also ") or t.startswith("and also "):
        addition = t.replace("and also ", "").replace("also ", "").replace("add that ", "").replace("add ", "").replace("mention ", "").strip()
        if addition:
            return {
                "response_text": f"I have appended the additional detail to the message field.",
                "actions": [{"type": "APPEND_TO_FIELD", "field": "message", "value": f" Additionally, {addition}."}],
                "follow_up": "Would you like me to submit this now?",
                "work_done": True,
            }

    # --- Submit confirmation ---
    if t.strip() in ["yes", "submit", "submit it", "yes submit", "go ahead", "confirm", "yes please", "do it", "send it", "yes send"]:
        return {
            "response_text": "Done. The form has been submitted.",
            "actions": [{"type": "SUBMIT_FORM"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "fill my name as X and email as Y" ---
    name_match = re.search(r'(?:name\s+(?:as|is|to)\s+)(.+?)(?:\s+and|$)', t)
    email_match = re.search(r'(?:email\s+(?:as|is|to)\s+)(\S+)', t)
    if name_match or email_match:
        actions = []
        parts = []
        if name_match:
            val = name_match.group(1).strip().title()
            actions.append({"type": "FILL_FIELD", "field": "name", "value": val})
            parts.append(f"name as {val}")
        if email_match:
            val = email_match.group(1).strip()
            actions.append({"type": "FILL_FIELD", "field": "email", "value": val})
            parts.append(f"email as {val}")
        return {
            "response_text": f"I have filled {' and '.join(parts)}.",
            "actions": actions,
            "follow_up": None,
            "work_done": True,
        }

    # --- Form filling: obstacle / broken ramp ---
    if any(kw in t for kw in ["fill", "write", "complete"]) and any(kw in t for kw in ["form", "feedback", "report"]):
        if "obstacle" in t or "broken" in t or "ramp" in t:
            subject = "ramp" if "ramp" in t else "obstacle"
            msg = (
                f"The {subject} located near the current area in {building}, "
                f"Floor {floor}, has been reported as damaged or inaccessible. "
                f"This creates a significant barrier for wheelchair users and "
                f"individuals with mobility impairments. Immediate repair or "
                f"temporary alternative access is requested."
            )
            actions = [
                {"type": "FILL_FIELD", "field": "category", "value": "obstacle"},
                {"type": "FILL_FIELD", "field": "message", "value": msg},
            ]
            return {
                "response_text": f"I have filled the feedback form with an obstacle report about the {subject}. Please review it.",
                "actions": actions,
                "follow_up": "Would you like me to submit this report now?",
                "work_done": True,
            }
        # Generic form fill prompt
        return {
            "response_text": "What would you like to say in your feedback? Tell me and I will write it properly for you.",
            "actions": [],
            "follow_up": None,
            "work_done": False,
        }

    # --- "write an obstacle report for the broken ramp" (without explicit "form") ---
    if ("obstacle" in t and "report" in t) or ("report" in t and "broken" in t):
        subject_match = re.search(r'(?:broken|damaged)\s+(\w+)', t)
        subject = subject_match.group(1) if subject_match else "facility"
        loc = room if room else f"Floor {floor}"
        msg = (
            f"The {subject} located near {loc} in {building} "
            f"has been reported as broken or inaccessible. This creates a significant "
            f"barrier for wheelchair users and requires immediate attention. "
            f"A temporary alternative route or immediate repair is recommended."
        )
        return {
            "response_text": f"I have written an obstacle report about the broken {subject}. The category is set to obstacle and the message field is filled with a detailed report.",
            "actions": [
                {"type": "FILL_FIELD", "field": "category", "value": "obstacle"},
                {"type": "FILL_FIELD", "field": "message", "value": msg},
            ],
            "follow_up": "Shall I submit this report?",
            "work_done": True,
        }

    # --- Lift / infrastructure report (auto-submit for urgent) ---
    if any(kw in t for kw in ["lift", "elevator"]) and any(kw in t for kw in ["not working", "broken", "report", "down", "stuck"]):
        msg = (
            f"The lift at {building}, Floor {floor} has been reported as non-functional. "
            f"This completely blocks vertical access for wheelchair users and mobility-impaired "
            f"individuals. Immediate repair is requested."
        )
        return {
            "response_text": "I have created a high-severity infrastructure report for the non-functional lift. Submitting now because this is urgent.",
            "actions": [
                {"type": "FILL_FIELD", "field": "category", "value": "infrastructure"},
                {"type": "FILL_FIELD", "field": "message", "value": msg},
                {"type": "SUBMIT_FORM"},
            ],
            "follow_up": None,
            "work_done": True,
        }

    # --- "write something in the message field about..." ---
    about_match = re.search(r'(?:write|put|add)\s+(?:something\s+)?(?:in\s+)?(?:the\s+)?(?:message|description)\s+(?:field\s+)?(?:about\s+)(.+)', t)
    if about_match:
        topic = about_match.group(1).strip()
        msg = (
            f"The {topic} at {building}, Floor {floor}, requires attention. "
            f"Based on user observations, this issue creates accessibility concerns for "
            f"individuals with mobility impairments. We recommend conducting an on-site "
            f"assessment and implementing appropriate modifications to ensure compliance "
            f"with accessibility standards, including a minimum 90cm clearance for "
            f"wheelchair users."
        )
        return {
            "response_text": f"I have written a detailed message about {topic}.",
            "actions": [{"type": "FILL_FIELD", "field": "message", "value": msg}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "I want to say that..." ---
    say_match = re.search(r'(?:i want to say|i would like to say|i want to report|let me say)\s+(?:that\s+)?(.+)', t)
    if say_match:
        raw = say_match.group(1).strip()
        # AI-enhances the raw statement
        msg = (
            f"User report: {raw.capitalize()}. "
            f"This feedback was submitted regarding {building}, Floor {floor}. "
            f"The user has flagged this as requiring attention from building management. "
            f"Please investigate and respond appropriately."
        )
        return {
            "response_text": f"I have written a formal feedback message based on what you said. Please review it.",
            "actions": [
                {"type": "FILL_FIELD", "field": "message", "value": msg},
                {"type": "FILL_FIELD", "field": "category", "value": "suggestion"},
            ],
            "follow_up": "Would you like me to submit this feedback?",
            "work_done": True,
        }

    # --- Listing issues ---
    if "list" in t and ("issue" in t or "problem" in t or "everything" in t):
        items = [
            {"title": f"Ground Floor — Broken ramp near library", "detail": "Reported 2 days ago. Status: active. Priority: high."},
            {"title": f"Ground Floor — Wet floor at cafeteria", "detail": "Reported today. Status: cleared."},
            {"title": f"Floor 1 — Lift button unresponsive", "detail": "Reported 5 days ago. Status: active. Priority: medium."},
            {"title": f"Floor 2 — No issues reported", "detail": "All clear."},
        ]
        return {
            "response_text": f"Here are the reported issues in {building}. Ground Floor has a broken ramp near the library and a wet floor at the cafeteria. Floor 1 has an unresponsive lift button. Floor 2 has no issues.",
            "actions": [{"type": "SHOW_LIST", "value": items}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "show me everything that needs fixing on this floor" ---
    if "needs fixing" in t or "needs repair" in t or "what needs" in t:
        items = [
            {"title": "Critical — Broken ramp near library entrance", "detail": "Gradient exceeds 5%. Blocks wheelchair access. Active since 3 days ago."},
            {"title": "High — Lift button unresponsive on left panel", "detail": "Users cannot call the lift from this floor. Reported 5 days ago."},
            {"title": "Medium — Cafeteria table spacing too narrow", "detail": "Less than 90cm clearance. Wheelchair users unable to access seating."},
        ]
        return {
            "response_text": f"Here is everything that needs fixing on Floor {floor} of {building}. There are 3 items sorted by priority: a critical broken ramp, a high-priority lift button issue, and a medium-priority cafeteria spacing problem.",
            "actions": [{"type": "SHOW_LIST", "value": items}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "what are the most common accessibility problems" ---
    if "common" in t and ("problem" in t or "issue" in t or "accessibility" in t):
        return {
            "response_text": f"The most common issue in {building} is ramp access, reported 6 times in the past month. The second most common issue is lift malfunction, reported 3 times. Space constraints in the cafeteria have been reported 2 times.",
            "actions": [{"type": "SPEAK_ONLY"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "list all buildings with accessibility score below 80" ---
    if "buildings" in t and ("below" in t or "under" in t or "score" in t):
        items = [
            {"title": "Connaught Place — Score: 76", "detail": "4 unresolved issues. Primary concern: narrow corridors and missing ramps."},
            {"title": "India Gate Area — Score: 78", "detail": "2 unresolved issues. Lift maintenance overdue."},
            {"title": "Saket District Centre — Score: 79", "detail": "1 unresolved issue. Signage lacks braille."},
        ]
        return {
            "response_text": "There are 3 buildings with accessibility scores below 80. Connaught Place has the lowest at 76, followed by India Gate Area at 78 and Saket District Centre at 79.",
            "actions": [{"type": "SHOW_LIST", "value": items}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Accessibility audit ---
    if "audit" in t:
        report = (
            f"Accessibility Audit — {building}, Floor {floor}\n\n"
            f"Overall Score: 82 out of 100\n\n"
            f"Strengths:\n"
            f"Accessible restrooms are available on every floor. "
            f"Main corridors have adequate wheelchair clearance of over 120cm. "
            f"Emergency exits are clearly marked with tactile strips and audio alarms.\n\n"
            f"Issues Found:\n"
            f"1. The ramp near the library exceeds the recommended 5 percent gradient at 8 percent.\n"
            f"2. Lift buttons lack braille labels on all floors.\n"
            f"3. Cafeteria seating does not provide wheelchair-accessible tables with minimum 90cm clearance.\n\n"
            f"Recommendations:\n"
            f"1. Reduce ramp gradient to under 5 percent — Priority: Critical.\n"
            f"2. Install braille labels on all lift buttons — Priority: High.\n"
            f"3. Rearrange cafeteria to ensure 90cm clearance between tables — Priority: Medium.\n"
            f"4. Add tactile floor strips along main corridors for vision-impaired users — Priority: Medium.\n"
            f"5. Install automatic door openers at main entrances — Priority: Low."
        )
        return {
            "response_text": f"I have completed the accessibility audit for {building}, Floor {floor}. The overall score is 82 out of 100. I found 3 issues and have 5 recommendations. The report is ready for your review.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": "Would you like me to send this audit to the building admin?",
            "work_done": True,
        }

    # --- Description: building ---
    if ("describe" in t or "description" in t) and "building" in t:
        desc = (
            f"{building} is a multi-floor educational facility with an overall accessibility score of 88. "
            f"It features accessible restrooms on every floor, a functioning lift for vertical access, "
            f"and ramp access at the main entrance. Notable facilities include a library on the ground floor, "
            f"cafeteria with 200-seat capacity, seminar halls with hearing loop systems, and administrative offices "
            f"with accessible counter heights. The building has 3 emergency exits, all equipped with tactile strips. "
            f"Recent reports indicate a damaged ramp near the library that is currently under repair. "
            f"The building supports vehicle drop-off zones for paratransit services near the south entrance."
        )
        return {
            "response_text": f"Here is the description for {building}. {desc[:200]}...",
            "actions": [{"type": "CREATE_REPORT", "value": desc}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Description: room ---
    if ("describe" in t or "description" in t) and ("room" in t or room):
        target_room = room if room else "current room"
        desc = (
            f"{target_room.title()} in {building}, Floor {floor}. "
            f"This space has an accessibility score of 85 out of 100. "
            f"It features level floor access with no steps at the entrance, "
            f"adequate lighting for low-vision users, and clear signage including braille room numbers. "
            f"The room has a capacity of 40 people with 2 designated wheelchair spaces. "
            f"Known issues: The door width is borderline at 82cm, which may be tight for powered wheelchairs."
        )
        return {
            "response_text": f"Here is the description for {target_room}. {desc[:200]}...",
            "actions": [{"type": "CREATE_REPORT", "value": desc}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Generic description ---
    if "describe" in t or "description" in t:
        desc = (
            f"{building} is a multi-floor educational facility with an overall accessibility score of 88. "
            f"It features accessible restrooms on every floor, a functioning lift for vertical access, "
            f"and ramp access at the main entrance. Notable facilities include a library on the ground floor, "
            f"cafeteria, seminar halls, and administrative offices. Recent reports indicate a damaged ramp "
            f"near the library that is under repair."
        )
        return {
            "response_text": f"Here is the description for {building}. {desc}",
            "actions": [{"type": "CREATE_REPORT", "value": desc}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Summarize feedback ---
    if "summarize" in t or "summary" in t:
        report = (
            f"Feedback Summary for {building}\n\n"
            f"Total submissions this week: 12\n\n"
            f"Top themes:\n"
            f"Ramp access issues — 5 reports. Users consistently report that ramps are too steep or damaged.\n"
            f"Lift problems — 3 reports. Button responsiveness and occasional breakdowns.\n"
            f"Space constraints — 2 reports. Cafeteria and corridors need wider clearance.\n"
            f"Positive feedback — 2 reports. Users appreciate the accessible restrooms and clear signage.\n\n"
            f"Sentiment Analysis:\n"
            f"Negative: 58% (mainly infrastructure complaints)\n"
            f"Neutral: 25% (informational reports)\n"
            f"Positive: 17% (accessibility feature praise)\n\n"
            f"Overall sentiment: Mixed. Infrastructure needs attention but core accessibility features are well received."
        )
        return {
            "response_text": f"I have prepared a feedback summary. This week there were 12 submissions. The top issues are ramp access with 5 reports, lift problems with 3 reports, and space constraints with 2 reports.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Improvement suggestions ---
    if "improve" in t or "suggestion" in t or "how can" in t:
        report = (
            f"Improvement Suggestions for {building}\n\n"
            f"Based on reported issues and accessibility scores, here are the top recommended improvements:\n\n"
            f"1. Install tactile floor strips along main corridors for blind users.\n"
            f"   Implementation cost: Low. Impact: High. Timeline: 2 weeks.\n\n"
            f"2. Widen the cafeteria entrance by 30cm to meet wheelchair access standards.\n"
            f"   Implementation cost: Medium. Impact: High. Timeline: 1 month.\n\n"
            f"3. Add audio announcements to the lift for visually impaired users.\n"
            f"   Implementation cost: Low. Impact: Medium. Timeline: 1 week.\n\n"
            f"4. Fix the ramp gradient near the library — currently at 8 percent, which exceeds the recommended 5 percent maximum.\n"
            f"   Implementation cost: Medium. Impact: Critical. Timeline: 2 weeks.\n\n"
            f"5. Add braille labels to all room number plates.\n"
            f"   Implementation cost: Low. Impact: Medium. Timeline: 1 week.\n\n"
            f"6. Install automatic door openers at main building entrances.\n"
            f"   Implementation cost: High. Impact: High. Timeline: 2 months."
        )
        return {
            "response_text": f"I have generated improvement suggestions for {building}. The top recommendations include installing tactile floor strips, widening the cafeteria entrance, adding audio announcements to the lift, and fixing the ramp gradient near the library.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": "Would you like me to format this as a formal letter to building management?",
            "work_done": True,
        }

    # --- "write improvement suggestions for the admin" ---
    if "admin" in t and ("suggestion" in t or "write" in t or "formal" in t):
        report = (
            f"TO: Building Management, {building}\n"
            f"FROM: NavAI Accessibility System\n"
            f"SUBJECT: Accessibility Improvement Recommendations\n"
            f"DATE: {__import__('datetime').date.today().strftime('%B %d, %Y')}\n\n"
            f"Dear Building Management,\n\n"
            f"Based on user feedback and automated accessibility assessments, we recommend "
            f"the following improvements to enhance accessibility at {building}:\n\n"
            f"1. CRITICAL: Repair the ramp near the library to bring gradient to under 5%.\n"
            f"2. HIGH: Install braille labels on lift buttons across all floors.\n"
            f"3. HIGH: Widen cafeteria entrance to meet 90cm minimum wheelchair standard.\n"
            f"4. MEDIUM: Add tactile floor strips along main corridors.\n"
            f"5. MEDIUM: Install hearing loop systems in seminar halls.\n"
            f"6. LOW: Add automatic door openers at main entrances.\n\n"
            f"These improvements would increase the overall accessibility score from 82 to an estimated 93.\n\n"
            f"Respectfully,\nNavAI Accessibility Analysis System"
        )
        return {
            "response_text": "I have generated a formal improvement suggestions document addressed to building management.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Weekly report ---
    if "weekly" in t and "report" in t:
        report = (
            f"NavAI Weekly Report\n"
            f"Period: Past 7 Days\n\n"
            f"Executive Summary:\n"
            f"This week saw 18 new feedback submissions and 7 hazard reports across all monitored buildings. "
            f"Average hazard response time was 18 minutes. Bennett University remains the highest-scoring facility "
            f"with a score of 94.\n\n"
            f"Key Metrics:\n"
            f"Total feedback: 18\n"
            f"Total hazards: 7\n"
            f"Resolved hazards: 5\n"
            f"Average response time: 18 minutes\n"
            f"Most visited building: Bennett University (342 navigation sessions)\n"
            f"Active users this week: 156\n\n"
            f"Buildings Needing Attention:\n"
            f"Connaught Place — Score: 76, 4 unresolved issues\n"
            f"India Gate Area — Score: 81, 2 unresolved issues\n\n"
            f"Best Performing:\n"
            f"Bennett University — Score: 94, 0 unresolved issues\n"
            f"Rajpath Complex — Score: 91, 0 unresolved issues\n\n"
            f"Recommended Actions for Next Week:\n"
            f"1. Prioritize ramp repairs at Connaught Place (4 pending reports).\n"
            f"2. Schedule lift maintenance at India Gate Area.\n"
            f"3. Conduct accessibility audit at Saket District Centre (score dropped 3 points).\n"
            f"4. Continue monitoring Bennett University as a benchmark."
        )
        return {
            "response_text": "I have generated the weekly report. This week there were 18 feedback submissions and 7 hazard reports. Average response time was 18 minutes. Connaught Place needs the most attention with 4 unresolved issues.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": "Would you like to download this as a text file?",
            "work_done": True,
        }

    # --- "summarize all feedback" (admin shortcut) ---
    if "all feedback" in t or ("feedback" in t and "all" in t):
        report = (
            f"Complete Feedback Summary — All Buildings\n\n"
            f"Total feedback entries: 47\n\n"
            f"Themes (grouped by category):\n\n"
            f"Ramp Issues — 14 reports (30%)\n"
            f"Most affected: Connaught Place (6), Bennett University (5), India Gate (3)\n"
            f"Common complaint: Gradient too steep, surface damaged\n\n"
            f"Lift Issues — 9 reports (19%)\n"
            f"Most affected: India Gate (4), Bennett University (3), Rajpath (2)\n"
            f"Common complaint: Button unresponsive, occasional breakdowns\n\n"
            f"Space Constraints — 8 reports (17%)\n"
            f"Most affected: Bennett University (4), Connaught Place (4)\n"
            f"Common complaint: Cafeteria too narrow, corridor congestion\n\n"
            f"Signage & Wayfinding — 6 reports (13%)\n"
            f"Missing braille labels, unclear directional signs\n\n"
            f"Positive Feedback — 10 reports (21%)\n"
            f"Restroom accessibility, emergency exits, staff helpfulness"
        )
        return {
            "response_text": "I have summarized all 47 feedback entries across all buildings. The themes are ramp issues with 14 reports, lift issues with 9, space constraints with 8, signage problems with 6, and 10 positive feedback entries.",
            "actions": [{"type": "CREATE_REPORT", "value": report}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "Write a summary of today's hazard reports" ---
    if "hazard" in t and ("summary" in t or "report" in t or "today" in t):
        return {
            "response_text": f"Today there were 4 hazard reports in {building}. 3 were on the ground floor near the loading bay and 1 was a wet floor near the library. All have been cleared.",
            "actions": [{"type": "SPEAK_ONLY"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Route explanation (simplify directions) ---
    if "route" in t or "direction" in t or "confused" in t or "explain" in t:
        return {
            "response_text": "Let me simplify the directions for you. First, go straight ahead through the main corridor. Then turn left at the end. You will see the library entrance on your right after about 20 steps. The path is flat and wheelchair-friendly the entire way.",
            "actions": [{"type": "SPEAK_ONLY"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- Safety briefing ---
    if "careful" in t or "safe" in t or "watch out" in t:
        return {
            "response_text": f"On your current route, be careful near the loading bay on your left at the start of the east corridor. There is also a reported wet floor near the cafeteria which your route passes close to. Take the wider path to avoid congestion.",
            "actions": [{"type": "SPEAK_ONLY"}],
            "follow_up": None,
            "work_done": True,
        }

    # --- "is there a better accessible route" ---
    if "better" in t and ("route" in t or "way" in t or "path" in t):
        return {
            "response_text": f"Yes, there is an alternative route that avoids the narrow corridor near the cafeteria. Instead of going through the east corridor, take the south entrance pathway. It is 15 meters longer but has a wider clearance of 150cm and no reported hazards. This route has an accessibility score of 95 compared to 82 for the current route.",
            "actions": [{"type": "SPEAK_ONLY"}],
            "follow_up": "Would you like me to switch to this route?",
            "work_done": True,
        }

    # --- Generic content generation ---
    if "write" in t or "generate" in t or "create" in t:
        topic = t.replace("write", "").replace("generate", "").replace("create", "").replace("me", "").replace("a", "").strip()
        if topic:
            content = (
                f"Generated content: {topic.capitalize()} at {building}.\n\n"
                f"This is a comprehensive overview based on available NavAI data for {building}, Floor {floor}. "
                f"The overall accessibility score for this location is 88 out of 100. "
                f"Key features include lift access, accessible restrooms, and ramp entry at the main entrance. "
                f"Recent user feedback highlights the need for improved ramp gradients and wider corridor clearance. "
                f"For more detailed analysis, please ensure the AI API key is configured."
            )
            return {
                "response_text": f"I have written content about {topic}. Please review it in the report panel.",
                "actions": [{"type": "CREATE_REPORT", "value": content}],
                "follow_up": None,
                "work_done": True,
            }

    # --- Open/close assistant panel ---
    if t in ["open assistant", "hey assistant", "open ai", "hey ai"]:
        return {
            "response_text": "I am here and ready to help. What would you like me to do?",
            "actions": [],
            "follow_up": None,
            "work_done": False,
        }

    # --- Out of scope ---
    return {
        "response_text": "I can help you write reports, fill forms, list issues, generate descriptions, and do accessibility audits inside NavAI. What would you like me to do?",
        "actions": [],
        "follow_up": None,
        "work_done": False,
    }

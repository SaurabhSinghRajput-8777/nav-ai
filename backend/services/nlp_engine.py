"""NLP Engine — High-speed intent classification using sentence-transformers, cosine similarity, and spaCy extraction."""

import spacy
from typing import Optional, Dict, Any, Tuple
import numpy as np
from functools import lru_cache

# Load spaCy model (small, fast)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None

# Initialize SentenceTransformer
try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
except Exception as e:
    print(f"Warning: Could not load sentence-transformers: {e}")
    model = None


# Intent predefined taxonomy - mapped exactly as user requested
INTENTS = [
    "NAVIGATION_OUTDOOR",
    "NAVIGATION_INDOOR",
    "FLOOR_CHANGE",
    "PAGE_NAVIGATION",
    "ACCESSIBILITY_QUERY",
    "FILTER_MAP",
    "FEEDBACK",
    "SETTINGS_CHANGE",
    "REPEAT_INSTRUCTION",
    "CURRENT_STATUS",
    "AUTH",
    "DEMO_MODE",
    "EMERGENCY"
]

# Provide training sentences for each intent (few-shot precomputed embeddings)
INTENT_EXAMPLES = {
    "NAVIGATION_OUTDOOR": [
        "I want to go to Connaught Place", "Take me to the nearest metro station", 
        "Navigate to IGI Airport", "How do I get to Lotus Temple", "Find me a route to Akshardham"
    ],
    "NAVIGATION_INDOOR": [
        "Take me to the library", "Where is the restroom on this floor", 
        "I need to find the cafeteria", "How do I get to the seminar hall", "Take me to the lift"
    ],
    "FLOOR_CHANGE": [
        "Go to floor 2", "I want to go upstairs", "Switch to the ground floor", 
        "Take me to the top floor", "Show me floor 3"
    ],
    "PAGE_NAVIGATION": [
        "Go to the home page", "Open the map", "Take me to settings", 
        "I want to give feedback", "Show me the admin dashboard", "Open indoor map", "Go back"
    ],
    "ACCESSIBILITY_QUERY": [
        "What is the accessibility score", "Is this place wheelchair friendly", 
        "Does this floor have a lift", "Are there any obstacles", "Nearest accessible restroom",
        "Is this route safe"
    ],
    "FILTER_MAP": [
        "Show me only accessible buildings", "Filter buildings with a score above 80", 
        "Show me buildings with lifts", "Hide inaccessible places", "Show all buildings"
    ],
    "FEEDBACK": [
        "I want to report an obstacle", "The ramp here is broken", "Leave a review", 
        "Report that this lift is not working", "Give feedback about the canteen", "Pathway is blocked"
    ],
    "SETTINGS_CHANGE": [
        "Turn on high contrast mode", "Switch to deaf mode", "Change my profile to wheelchair", 
        "Turn off vibration", "Make the text bigger", "Switch to blind mode", "Enable vibration"
    ],
    "REPEAT_INSTRUCTION": [
        "What did you say", "Say that again", "Repeat the last instruction", 
        "I didn't hear that", "Can you repeat"
    ],
    "CURRENT_STATUS": [
        "Where am I", "What floor am I on", "What building is this", 
        "How far is the exit", "What is the next turn", "Am I going the right way"
    ],
    "AUTH": [
        "Log me out", "Sign out", "Switch account"
    ],
    "DEMO_MODE": [
        "Start the demo", "Simulate navigation", "Show me how it works", "Give me a tour"
    ],
    "EMERGENCY": [
        "I need help", "Emergency", "I am lost", "Call for assistance"
    ]
}

# Pre-compute embeddings globally on startup
intent_embeddings_cache: dict[str, np.ndarray] = {}

def init_embeddings():
    global intent_embeddings_cache
    if not model: return
    for intent, examples in INTENT_EXAMPLES.items():
        # Encode all examples and take the mean to form an intent centroid vector
        embeddings = model.encode(examples)
        centroid = np.mean(embeddings, axis=0)
        # Normalize for fast cosine similarity via dot product
        centroid = centroid / np.linalg.norm(centroid)
        intent_embeddings_cache[intent] = centroid

if model:
    init_embeddings()

def classify_intent_fast(text: str) -> Tuple[str, float]:
    """Classify using cosine similarity under 50ms."""
    if not model or not intent_embeddings_cache:
        return "UNKNOWN", 0.0

    embed = model.encode(text)
    # Normalize query
    embed = embed / np.linalg.norm(embed)
    
    best_intent = "UNKNOWN"
    best_score = -1.0
    
    for intent, centroid in intent_embeddings_cache.items():
        score = float(np.dot(embed, centroid))
        if score > best_score:
            best_score = score
            best_intent = intent
            
    # Set threshold manually
    if best_score < 0.35:
        return "UNKNOWN", best_score
        
    return best_intent, best_score

def extract_entities(text: str) -> dict:
    """Extract entities primarily using spaCy."""
    entities = {
        "destination": None,
        "floor": None,
        "facility": None,
        "setting": None,
        "page": None,
        "filter": None,
        "category": None
    }
    
    text_lower = text.lower()
    
    # 1. SpaCy NER
    if nlp:
        doc = nlp(text)
        locations = []
        for ent in doc.ents:
            if ent.label_ in ("GPE", "LOC", "FAC", "ORG"):
                locations.append(ent.text)
        if locations:
            entities["destination"] = " ".join(locations)
            
    # Fallback / explicit regex patterns
    import re
    floor_match = re.search(r'floor\s*(\d+)', text_lower)
    if floor_match:
        entities["floor"] = int(floor_match.group(1))
    elif "ground floor" in text_lower:
        entities["floor"] = 0
    elif "top floor" in text_lower:
        entities["floor"] = "top"
        
    facilities = ["restroom", "bathroom", "elevator", "lift", "ramp", "exit",
                   "entrance", "parking", "cafe", "library", "pharmacy", "hospital",
                   "station", "metro", "bus stop", "building", "seminar hall", "cafeteria"]
    for f in facilities:
        if f in text_lower:
            entities["facility"] = f
            break
            
    if "high contrast" in text_lower:
        entities["setting"] = "high_contrast"
    elif "deaf" in text_lower:
        entities["setting"] = {"profile": "Deaf / Hard of Hearing"}
    elif "blind" in text_lower:
        entities["setting"] = {"profile": "Blind / Low Vision"}
    elif "wheelchair" in text_lower:
        entities["setting"] = {"profile": "Wheelchair / Mobility"}
    elif "vibration" in text_lower:
        entities["setting"] = "vibration"

    pages = {
        "home": "/home", "map": "/navigate", "settings": "/settings", 
        "feedback": "/feedback", "admin": "/admin", "dashboard": "/admin",
        "indoor": "/building", "profile": "/settings"
    }
    for p_word, p_path in pages.items():
        if p_word in text_lower:
            entities["page"] = p_path
            break
            
    if "accessible" in text_lower and "building" in text_lower:
        entities["filter"] = "highly_accessible"
    elif "lift" in text_lower:
        entities["filter"] = "lift_available"
    elif "score" in text_lower and "above" in text_lower:
        entities["filter"] = "score_80_plus"
    elif "hide" in text_lower and "inaccessible" in text_lower:
        entities["filter"] = "hide_inaccessible"
    elif "all" in text_lower:
        entities["filter"] = "all"
        
    if "ramp" in text_lower: entities["category"] = "ramp"
    elif "lift" in text_lower: entities["category"] = "lift"
    elif "path" in text_lower or "blocked" in text_lower: entities["category"] = "pathway"

    if not entities["destination"]:
        to_match = re.search(r'(?:to|at|near)\s+(?:the\s+)?(.+?)(?:\s*$|\s+(?:please|now|quickly))', text_lower)
        if to_match and to_match.group(1).strip() not in ["me", "it", "here"]:
            entities["destination"] = to_match.group(1).strip()

    if entities["facility"] and not entities["destination"]:
        entities["destination"] = entities["facility"]

    return entities


def determine_action_and_response(intent: str, entities: dict, text: str) -> tuple[dict, str]:
    """Map intent to frontend action type and generate spoken response."""
    if intent == "NAVIGATION_OUTDOOR":
        dest = entities["destination"]
        if dest:
            return {"type": "NAVIGATE_TO", "payload": {"destination": dest}}, f"Finding the most accessible route to {dest}."
        else:
            return {"type": "CLARIFY", "payload": {}}, "Where would you like to navigate to?"

    elif intent == "NAVIGATION_INDOOR":
        dest = entities["destination"] or entities["facility"]
        if dest:
            return {"type": "NAVIGATE_INDOOR", "payload": {"destination": dest}}, f"Finding indoor route to the {dest}."
        else:
            return {"type": "CLARIFY", "payload": {}}, "Which room or facility inside the building?"

    elif intent == "FLOOR_CHANGE":
        floor = entities["floor"]
        if floor is not None:
            return {"type": "CHANGE_FLOOR", "payload": {"floor": floor}}, f"Switching map to floor {floor}."
        else:
            return {"type": "CLARIFY", "payload": {}}, "Which floor would you like to go to?"

    elif intent == "PAGE_NAVIGATION":
        page = entities["page"]
        if page:
            return {"type": "GO_TO_PAGE", "payload": {"page": page}}, "Navigating page now."
        else:
            return {"type": "GO_TO_PAGE", "payload": {"page": "/home"}}, "Going to the home page."

    elif intent == "ACCESSIBILITY_QUERY":
        return {"type": "SPEAK_INFO", "payload": {"text": "Looking up the current area's accessibility score and features now."}}, "Looking up accessibility details for this area."

    elif intent == "FILTER_MAP":
        filt = entities["filter"] or "all"
        return {"type": "FILTER_MAP", "payload": {"filter": filt}}, f"Applying the map filter: {filt.replace('_', ' ')}."

    elif intent == "FEEDBACK":
        cat = entities["category"] or "general"
        return {"type": "OPEN_FEEDBACK", "payload": {"category": cat}}, "Opening the feedback form. Please submit your report."

    elif intent == "SETTINGS_CHANGE":
        if isinstance(entities["setting"], dict):
            return {"type": "CHANGE_SETTING", "payload": entities["setting"]}, f"Switching your accessibility profile."
        elif entities["setting"] == "high_contrast":
            return {"type": "CHANGE_SETTING", "payload": {"setting": "high_contrast"}}, "Toggling high contrast mode."
        else:
            return {"type": "GO_TO_PAGE", "payload": {"page": "/settings"}}, "Opening settings for you."

    elif intent == "REPEAT_INSTRUCTION":
        return {"type": "REPEAT_LAST", "payload": {}}, ""

    elif intent == "CURRENT_STATUS":
        return {"type": "SHOW_STATUS", "payload": {}}, "Fetching your current location status..."

    elif intent == "AUTH":
        return {"type": "SIGN_OUT", "payload": {}}, "Signing you out of NavAI."

    elif intent == "DEMO_MODE":
        return {"type": "START_DEMO", "payload": {}}, "Starting the NavAI demonstration mode."

    elif intent == "EMERGENCY":
        return {"type": "EMERGENCY_ALERT", "payload": {}}, "Activating emergency response sequence. Please stay calm, help is being notified."

    else:
        return {"type": "UNKNOWN", "payload": {}}, "I can help you navigate, find accessible places, change settings, or submit feedback. What would you like to do?"

@lru_cache(maxsize=128)
def cached_process_voice_input(text: str, context: Optional[str] = None) -> Any:
    """Internal cached processing loop."""
    # Hard rule: Out of scope
    out_of_scope_phrases = ["weather", "joke", "news", "play music", "sports"]
    if any(p in text.lower() for p in out_of_scope_phrases):
        return {
            "intent": "UNKNOWN",
            "confidence": 1.0,
            "entities": {},
            "action": {"type": "SPEAK_INFO", "payload": {}},
            "spoken_response": "I am NavAI, I can only help you with navigation and accessibility inside this app.",
            "requires_confirmation": False
        }

    intent, confidence = classify_intent_fast(text)
    entities = extract_entities(text)
    
    requires_confirmation = False
    action = {"type": "UNKNOWN", "payload": {}}
    spoken_res = ""
    
    if confidence < 0.60 and intent != "UNKNOWN":
        action = {"type": "CLARIFY", "payload": {}}
        action_desc = intent.replace("_", " ").lower()
        if "navigate" in action_desc and entities["destination"]:
            spoken_res = f"Did you mean you want to navigate to {entities['destination']}?"
        else:
            spoken_res = f"I'm not completely sure. Did you want to {action_desc}?"
        requires_confirmation = True
    else:
        action, spoken_res = determine_action_and_response(intent, entities, text)

    return {
        "intent": intent,
        "confidence": round(confidence, 2),
        "entities": entities,
        "action": action,
        "spoken_response": spoken_res,
        "requires_confirmation": requires_confirmation,
    }

def process_voice_input(text: str, context: Optional[str] = None) -> dict:
    """Entry point exposing cached processing dict explicitly via copying to avoid mutated cache state."""
    res = cached_process_voice_input(text, context)
    import copy
    return copy.deepcopy(res)

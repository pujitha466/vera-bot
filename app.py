from fastapi import FastAPI
from typing import Dict
from bot import compose

app = FastAPI()

# In-memory storage
store = {
    "category": {},
    "merchant": {},
    "customer": {},
    "trigger": {}
}

# ----------------------------
# 1. HEALTH CHECK
# ----------------------------
@app.get("/v1/healthz")
def health():
    return {
        "status": "ok",
        "contexts_loaded": {
            "category": len(store["category"]),
            "merchant": len(store["merchant"]),
            "customer": len(store["customer"]),
            "trigger": len(store["trigger"])
        }
    }

# ----------------------------
# 2. METADATA
# ----------------------------
@app.get("/v1/metadata")
def metadata():
    return {
        "team_name": "Your Name",
        "team_members": ["Your Name"],
        "model": "basic-rule-engine",
        "version": "1.0"
    }

# ----------------------------
# 3. CONTEXT STORAGE
# ----------------------------
@app.post("/v1/context")
def context(data: Dict):
    scope = data["scope"]
    context_id = data["context_id"]
    payload = data["payload"]

    store[scope][context_id] = payload

    return {
        "accepted": True,
        "stored": context_id
    }

# ----------------------------
# 4. TICK (MAIN LOGIC)
# ----------------------------
@app.post("/v1/tick")
def tick(data: Dict):
    actions = []

    for trigger_id in data.get("available_triggers", []):
        trigger = store["trigger"].get(trigger_id)

        if not trigger:
            continue

        merchant_id = trigger.get("merchant_id")
        merchant = store["merchant"].get(merchant_id)

        if not merchant:
            continue

        category_slug = merchant.get("category_slug")
        category = store["category"].get(category_slug)

        # call your AI logic
        result = compose(category, merchant, trigger, None)

        actions.append({
            "conversation_id": trigger_id,
            "merchant_id": merchant_id,
            "customer_id": None,
            "send_as": result["send_as"],
            "trigger_id": trigger_id,
            "body": result["body"],
            "cta": result["cta"],
            "suppression_key": result["suppression_key"],
            "rationale": result["rationale"]
        })

    return {"actions": actions}

# ----------------------------
# 5. REPLY HANDLER
# ----------------------------
@app.post("/v1/reply")
def reply(data: Dict):
    message = data.get("message", "").lower()

    # simple logic
    if "yes" in message:
        return {
            "action": "send",
            "body": "Great! I’ll prepare that for you.",
            "cta": "open_ended",
            "rationale": "User agreed"
        }

    elif "no" in message:
        return {
            "action": "end",
            "rationale": "User not interested"
        }

    else:
        return {
            "action": "send",
            "body": "Got it! Let me help you further.",
            "cta": "open_ended",
            "rationale": "Generic response"
        }
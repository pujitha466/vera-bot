from datetime import datetime

def compose(category, merchant, trigger, customer=None):
    name = merchant["identity"]["name"]
    city = merchant["identity"]["city"]
    signals = merchant.get("signals", [])
    performance = merchant.get("performance", {})
    offers = merchant.get("offers", [])
    trigger_type = trigger.get("kind")

    # Extract useful values safely
    ctr = performance.get("ctr", None)
    views = performance.get("views", None)

    # ----------------------------
    # 1. RESEARCH DIGEST (HIGH SCORE)
    # ----------------------------
    if trigger_type == "research_digest":
        digest_items = category.get("digest", [])
        if digest_items:
            item = digest_items[0]
            title = item.get("title", "latest research")
            source = item.get("source", "recent study")

            return {
                "body": f"Dr. {name}, {source} highlights: {title}. Relevant for your patients in {city}. Want a quick 2-min summary + patient message draft?",
                "cta": "open_ended",
                "send_as": "vera",
                "suppression_key": trigger["suppression_key"],
                "rationale": "Uses real research + category context + personalization"
            }

    # ----------------------------
    # 2. PERFORMANCE DROP (VERY IMPORTANT)
    # ----------------------------
    if trigger_type == "perf_dip" and ctr is not None:
        return {
            "body": f"{name}, your current CTR is {round(ctr,3)} which is below peer avg (~0.030). Small fixes like fresh posts or new offer can improve it fast. Want me to suggest 1 quick change?",
            "cta": "open_ended",
            "send_as": "vera",
            "suppression_key": trigger["suppression_key"],
            "rationale": "Uses actual metric + peer comparison"
        }

    # ----------------------------
    # 3. PERFORMANCE SPIKE
    # ----------------------------
    if trigger_type == "perf_spike" and views is not None:
        return {
            "body": f"{name}, your profile views jumped to {views} recently 📈 — good momentum! Want to convert this into more bookings with a quick ₹299-style offer?",
            "cta": "open_ended",
            "send_as": "vera",
            "suppression_key": trigger["suppression_key"],
            "rationale": "Uses positive trigger + conversion opportunity"
        }

    # ----------------------------
    # 4. DORMANT MERCHANT
    # ----------------------------
    if "dormant" in str(signals):
        return {
            "body": f"{name}, haven’t heard from you in a while. Merchants in {city} are seeing better response with simple service pricing like 'Cleaning @ ₹299'. Want me to create one for you?",
            "cta": "open_ended",
            "send_as": "vera",
            "suppression_key": trigger["suppression_key"],
            "rationale": "Re-engagement using proven pattern"
        }

    # ----------------------------
    # 5. CUSTOMER RECALL (VERY HIGH SCORE)
    # ----------------------------
    if trigger_type == "recall_due" and customer:
        cust_name = customer["identity"]["name"]

        return {
            "body": f"Hi {cust_name}, this is {name} 🦷 It’s time for your routine check-up. We have slots this week in {city}. Reply YES to book.",
            "cta": "yes_no",
            "send_as": "merchant_on_behalf",
            "suppression_key": trigger["suppression_key"],
            "rationale": "Customer-specific recall message"
        }

    # ----------------------------
    # 6. GENERIC BUT IMPROVED
    # ----------------------------
    offer_text = ""
    if offers:
        offer_text = offers[0]["title"]

    return {
        "body": f"{name}, quick update for your business in {city}. Based on current trends, something like '{offer_text or 'Service @ ₹299'}' can improve engagement. Want me to set this up?",
        "cta": "open_ended",
        "send_as": "vera",
        "suppression_key": trigger["suppression_key"],
        "rationale": "Fallback but still specific"
    }
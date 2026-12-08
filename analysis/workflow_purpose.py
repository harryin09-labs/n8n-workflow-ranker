"""Deterministic workflow purpose classification from available title evidence."""
import re

PATTERNS = {
    "appointment booking": r"\b(?:book|books|booking|reschedule|schedule|manage|create|cancel)\b.{0,32}\b(?:appointments?|bookings?|meetings?|reservations?|consultations?)\b|\bappointment bookings?\b",
    "calendar management": r"\b(?:calendar|availability|free.?busy|calendar events?|reminders?)\b",
    "inventory": r"\b(?:inventory|stock levels?|out.of.stock|dead stock|stockout|replenish)\b",
    "churn / CRM": r"\b(?:churn|crm|sales leads?|lead scoring|customer retention|hubspot|salesforce)\b",
    "compliance / security": r"\b(?:compliance|grc|audit documentation|vulnerabilit\w+|phishing|security alerts?)\b",
    "billing / finance": r"\b(?:invoices?|billing|payouts?|payment|receipt)\b",
    "reporting / analytics": r"\b(?:reports?|analytics|dashboards?|metrics|weekly summary|daily summary)\b",
    "monitoring": r"\b(?:monitor|monitoring|uptime|health check|incident|alerts?|track changes)\b",
    "data synchronization": r"\b(?:sync|synchronize|synchronization|transfer|backup|migrate|replicate)\b",
    "email automation": r"\b(?:email|mailbox|inbox|gmail|outlook)\b",
    "AI agents": r"\b(?:ai agents?|chatbots?|rag|knowledge retrieval|llm agents?)\b",
}
CORE = {"appointment booking","inventory","churn / CRM","compliance / security","billing / finance"}
OUTCOMES = {
    "appointment booking":"Manage appointment booking",
    "calendar management":"Manage calendar information or calendar reminders",
    "inventory":"Monitor or process inventory information",
    "churn / CRM":"Process customer, churn, or CRM information",
    "compliance / security":"Support compliance or security operations",
    "billing / finance":"Process billing or financial records",
    "reporting / analytics":"Prepare reporting or analytics information",
    "monitoring":"Monitor a condition or route alerts",
    "data synchronization":"Synchronize or transfer records",
    "email automation":"Process or send email",
    "AI agents":"Support an AI-assisted task",
}
def _describe_from_title(title, safe_description, triggers=(), services=()):
    """Return a purpose decision and independently retained evidence cues."""
    title = title or ""
    clean = re.sub(r"\b(?:on a schedule|scheduled trigger|schedule trigger)\b","",title,flags=re.I)
    hits = [key for key,pattern in PATTERNS.items() if re.search(pattern,clean,re.I)]
    dominant = [key for key in hits if key in CORE]
    if "calendar management" in hits and "appointment booking" in hits:
        hits.remove("calendar management")
    execution = sorted(set(triggers))
    named_services = sorted(set(services))
    if len(dominant)>1:
        return {"category":"abstain","secondary":None,"action":None,"description":"Multiple possible business purposes. Review required.",
                "triggers":execution,"services":named_services,"technical":None,"rule":"conflicting specific title purposes"}
    if dominant:
        category = dominant[0]
    else:
        if len(hits)>1 and "email automation" in hits:
            hits.remove("email automation")
        if len(hits)>1 and "AI agents" in hits:
            hits.remove("AI agents")
        if not hits:
            # Source text may include tutorials and examples. Never infer a purpose solely from a scheduling or service mention.
            return {"category":"abstain","secondary":None,"action":None,"description":"Business purpose needs review.",
                    "triggers":execution,"services":named_services,"technical":None,"rule":"insufficient title evidence"}
        if {"reporting / analytics","calendar management"} <= set(hits) and not re.search(r"\bcalendar (?:report|analytics)\b",clean,re.I):
            return {"category":"abstain","secondary":None,"action":None,"description":"Calendar and reporting purposes need review.",
                    "triggers":execution,"services":named_services,"technical":None,"rule":"conflicting calendar and reporting signals"}
        category = hits[0]
    secondary = next((k for k in hits if k!=category and k not in ("email automation","AI agents","calendar management")),None)
    action = OUTCOMES[category]
    return {"category":category,"secondary":secondary,"action":action,"description":action+".",
            "triggers":execution,"services":named_services,"technical":None,"rule":"specific title signal" if dominant else "bounded title fallback",
            "description_corroborates":bool(safe_description and re.search(PATTERNS[category],safe_description,re.I))}


_BOOK = re.compile(r"\b(?:appointment (?:scheduler|scheduling|booking)|(?:restaurant|table|service|consultation|appointment|meeting) (?:booking|reservations?)|(?:book|reserve|reschedule|cancel|schedule|create|manage|handle|automat\w+)\b.{0,30}\b(?:appointments?|reservations?|bookings?|consultations?|meetings?))\b",re.I)
_NEGATED = re.compile(r"\b(?:without|no|not|never|avoid|skip|exclud(?:e|ing)|rather than|instead of|disabl\w+)\s+(?:(?:a|an|any|the|using|use of|having|making|supporting|Google|Outlook|calendar|appointment)\s+){0,5}(?:calendar|appointments?|book(?:ing|ings)?|reservations?|schedul\w+|calendar metadata)\b|\b(?:calendar|appointments?|bookings?|reservations?)\s+(?:is |are |was )?(?:absent|disabled|unsupported|not (?:used|supported|required|available))\b",re.I)
_CONFIRM = re.compile(r"\b(?:send|email|forward|route|notify)\b.{0,44}\b(?:booking|reservation|appointment) confirmations?\b.{0,26}\b(?:emails?|messages?)\b",re.I)
_CALENDAR_ACTION = re.compile(r"\b(?:calendar|calendars)\b.{0,32}\b(?:availability|events?|reminders?|free.busy|lookups?)\b|\b(?:manage|read|check|sync|share|reminders?|availability|free.busy|create|list|update)\b.{0,36}\b(?:calendar|calendars)\b",re.I)
_GUARDS = {
    "inventory":r"\b(?:inventory|stock levels?|out.of.stock|dead stock|stockouts?)\b",
    "churn / CRM":r"\b(?:churn|customer retention|lead scoring|(?:capture|qualify|score|vet)\b.{0,24}\b(?:sales )?leads?|(?:manage|enrich)\b.{0,24}\b(?:CRM contacts?|customer records?))\b",
    "compliance / security":r"\b(?:compliance|grc|audit documentation|vulnerabilit\w+|phishing|security alerts?)\b",
    "billing / finance":r"\b(?:invoices?|billing|payouts?|payments?|receipts?)\b",
}
_SYNC_ACTION = re.compile(r"^\s*(?:automate )?(?:sync|synchroni[sz]e|transfer|migrate|replicate|back up|backup)\b",re.I)
_MONITOR_ACTION = re.compile(r"^\s*(?:automate )?(?:monitor|track|check)\b.+\b(?:alert\w*|changes|stalled deals|updates|status|uptime|health)\b",re.I)

def _refine_business_purpose(title, safe_description, triggers=(), services=()):
    """Keep primary purpose, trigger mechanism and inferred service identity separate."""
    title = title or ""
    previous = _describe_from_title(title,safe_description,triggers,services)
    def result(category,reason,secondary=None):
        payload={**previous,"category":category,"secondary":secondary,"rule":reason,"technical":None}
        if category=="abstain":
            return {**payload,"action":None,"description":"Business purpose needs review.","description_corroborates":False}
        action=OUTCOMES[category]
        return {**payload,"action":action,"description":action+".",
                "description_corroborates":bool(safe_description and re.search(PATTERNS[category],safe_description,re.I))}
    negated=bool(_NEGATED.search(title))
    clear_action=_BOOK.search(title)
    booking=bool(clear_action and not negated)
    if not negated and _CONFIRM.search(title):
        return result("email automation","confirmation delivery with an explicit email action")
    domains=[cat for cat,pattern in _GUARDS.items() if re.search(pattern,title,re.I)]
    if booking:
        competitors=[cat for cat in domains if cat!="billing / finance"]
        if competitors:
            return result("abstain","competing booking and business-purpose signals")
        return result("appointment booking","explicit booking action and object",domains[0] if domains else None)
    if len(domains)>1:
        return result("abstain","multiple specific business purposes")
    if domains and domains[0] in ("inventory","compliance / security"):
        return result(domains[0],"explicit specific business object")
    if _SYNC_ACTION.search(title) and "churn" not in title.lower():
        return result("data synchronization","explicit leading data movement action")
    if _MONITOR_ACTION.search(title) and "churn" not in title.lower():
        return result("monitoring","explicit leading monitoring action")
    if previous["category"] in ("appointment booking","calendar management"):
        other=re.sub(r"\b(?:google calendar|outlook calendar|calendar|appointments?|bookings?|scheduling)\b"," ",title,flags=re.I)
        if negated:
            alt=_describe_from_title(other,safe_description,triggers,services)
            if alt["category"] not in ("abstain","calendar management","appointment booking"):
                return result(alt["category"],"distinct non-calendar action with a negative calendar cue")
            return result("abstain","negated scheduling evidence")
        if _CALENDAR_ACTION.search(title) and not re.search(r"\b(?:reports?|analytics|dashboards?)\b",title,re.I):
            return result("calendar management","explicit calendar operation without booking")
        return result("abstain","weak or ambiguous calendar evidence")
    if previous["category"] in _GUARDS and previous["category"] not in domains:
        return result("abstain","only a weak service or domain cue")
    if previous["category"]=="email automation" and not re.search(
        r"\b(?:send|respond|route|parse|read|classif\w+|organi\w+|filter|forward|extract|summari\w+|monitor|process)\b.{0,45}\b(?:e-mails?|emails?|inbox|mailbox|gmail|outlook)\b|\bemail (?:automation|notifications?)\b",title,re.I):
        return result("abstain","email service without clear email action")
    return previous


# Distinguish communications about an appointment from booking or changing the appointment itself.
_REMINDER=re.compile(r"\b(?:reminders?|remind|notifications?)\b",re.I)
_EXPLICIT_BOOK_WHEN_REMINDER=re.compile(
    r"\b(?:book|reserve|reschedule|cancel|schedul(?:e|ing))\s+(?:(?:a|an|new|customer|client|medical|your|their)\s+){0,3}(?:appointments?|tables?|consultations?|reservations?)\b(?!\s+(?:reminders?|notifications?))",re.I)
_DIGEST=re.compile(r"\b(?:daily|weekly|monthly|hourly|scheduled)\b.{0,62}\b(?:digest|roundup|reports?)\b",re.I)
_DUAL_CRM=re.compile(r"^\s*(?:vet|qualify|score)\b.{0,52}\bleads?\b.{0,60}\band\s+(?:sync|transfer|upsert)\b",re.I)

def describe(title, safe_description, triggers=(), services=()):
    """Describe the business outcome while preserving separate trigger and service cues."""
    title=title or ""
    value=_refine_business_purpose(title,safe_description,triggers,services)
    replacement=None
    if value["category"]=="appointment booking" and _REMINDER.search(title) and not _EXPLICIT_BOOK_WHEN_REMINDER.search(title):
        replacement=("calendar management" if re.search(r"\bcalendar\b",title,re.I) else "abstain",
                     "appointment reminder without an explicit booking action")
    elif value["category"] in ("billing / finance","calendar management") and _REMINDER.search(title) and re.search(
        r"\b(?:payment|invoice|billing|due.date)\b",title,re.I) and re.search(r"\bcalendar\b",title,re.I):
        replacement=("abstain","competing billing and reminder purposes")
    elif value["category"] in ("abstain","email automation","AI agents") and _DIGEST.search(title):
        replacement=("reporting / analytics","explicit periodic digest or report; delivery is secondary")
    elif value["category"]=="churn / CRM" and _DUAL_CRM.search(title):
        replacement=("abstain","competing lead qualification and synchronization actions")
    if replacement is None:
        return value
    category,reason=replacement
    action=None if category=="abstain" else OUTCOMES[category]
    return {**value,"category":category,"action":action,"secondary":None,"rule":reason,
            "description":action+"." if action else "Business purpose needs review.",
            "description_corroborates":bool(action and safe_description and re.search(PATTERNS[category],safe_description,re.I))}

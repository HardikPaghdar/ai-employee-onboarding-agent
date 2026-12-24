"""Role-specific administrative onboarding checklist for fictional employees."""
from common import classify, choice, required, result

TRAINING = {
    "equipment": ["laptop equipment setup", "keyboard monitor workstation", "device delivery hardware", "computer setup desk"],
    "orientation": ["orientation welcome meeting", "team introduction office tour", "schedule kickoff first day", "meet manager introduction"],
    "training": ["training learning course", "security awareness training", "documentation learning resources", "training session handbook"],
}
ROLE_TASKS = {
    "Engineering": [("Review development setup checklist", "Engineering"), ("Review repository access request with owner", "IT")],
    "Sales": [("Review CRM training checklist", "Sales operations"), ("Schedule product walkthrough", "Manager")],
    "Operations": [("Review operations handbook", "Operations"), ("Schedule process walkthrough", "Manager")],
}
EXTRA_TASKS = {
    "equipment": ("Coordinate requested equipment setup", "IT"),
    "orientation": ("Coordinate requested welcome meeting", "People operations"),
    "training": ("Coordinate requested training session", "Learning team"),
}

def run(d):
    alias = required(d, "alias")
    if not alias.startswith("DEMO-") or len(alias) > 40:
        raise ValueError("Use a fictional employee alias beginning DEMO-")
    role = choice(d, "role", ROLE_TASKS)
    location = choice(d, "mode", ["Remote", "Office", "Hybrid"])
    packet = choice(d, "packet", ["Reviewed by HR", "Awaiting HR review"])
    notes = required(d, "notes")
    model = classify(notes, TRAINING)
    tasks = [("Review onboarding document checklist", "People operations"), ("Confirm approved starter account request", "IT"), ("Schedule manager introduction", "Manager")] + ROLE_TASKS[role]
    if location in {"Remote","Hybrid"}:
        tasks.append(("Review remote working setup checklist", "IT"))
    if model["label"] in EXTRA_TASKS and model["confidence"] >= .70:
        tasks.append(EXTRA_TASKS[model["label"]])
    else:
        tasks.append(("Review additional request manually", "People operations"))
    ready = packet == "Reviewed by HR"
    plan = [{"title":title,"owner":owner,"state":"Review pending"} for title,owner in tasks]
    return result("Onboarding checklist", "Review and approve the proposed checklist; no tasks are issued externally." if ready else "HR document review is required before checklist approval.",
        [["Checklist tasks",str(len(plan))],["Assigned teams",str(len({t['owner'] for t in plan}))],["Packet",packet]],
        [["Employee alias",alias],["Role",role],["Work mode",location],["Additional request",notes],["Account provisioning","No accounts created; all work remains local"]],
        ["Apply role template", "Classify support request", "Review checklist"],
        "Checklist ready" if ready else "HR review required", ["Approve onboarding plan"] if ready else [], model, tasks=plan)

def transition(r, action):
    if action != "Approve onboarding plan":
        raise ValueError("Unsupported action")
    r["status"] = "Plan approved (demo)"
    r["title"] = "Approved onboarding checklist"
    r["summary"] = "Task assignments recorded locally for review. No email, HRIS or account provisioning occurred."
    r["actions"] = []
    r["tasks"] = [dict(t, state="Assigned (demo)") for t in r["tasks"]]
    return r

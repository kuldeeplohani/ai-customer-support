from app.ai.schemas import Issue

# Steps where the customer must check something or provide information first.
CUSTOMER_STEPS = {"valve-check", "ask-details"}

# Internal fulfilment steps that can be routed to an automated workflow.
# These identify the required operation; they do not execute shipment themselves.
AUTOMATED_STEPS = {"ship-part", "ship-hardware-kit"}


def resolve_issue(issue: Issue) -> str:
    """Decide the next step for a reported problem. The model reports, Python decides."""
    step = next_step(issue)

    if step in CUSTOMER_STEPS or step == "escalate":
        return step

    if not issue.order_number:
        return "ask-details"

    return step


def next_step(issue: Issue) -> str:
    if issue.product == "paddle-board":
        if issue.problem == "missing-accessory":
            return "ship-part"
        if issue.problem == "slow-leak":
            if not issue.valve_checked:
                return "valve-check"
            if issue.days_since_delivery is None:
                return "ask-details"
            return "new-board" if issue.days_since_delivery <= 30 else "patch-kit"

    if issue.product == "shelving":
        if issue.problem == "missing-hardware":
            return "ship-hardware-kit"
        if issue.problem == "wrong-finish":
            return "exchange"
        if issue.problem == "damaged-frame":
            return "full-replacement"
        if issue.problem == "damaged-panels":
            if not issue.part_numbers:
                return "ask-details"
            return "ship-panels" if len(issue.part_numbers) <= 2 else "full-replacement"

    # Seam splits and anything unexpected go to a person.
    return "escalate"

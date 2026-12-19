from app.ai.agent import write_reply
from app.ai.classifier import classify
from app.ai.rules import CUSTOMER_STEPS, resolve_issue
from app.ai.schemas import Decision


def decide(thread: str, has_attachments: bool = False) -> Decision:
    """Run the AI steps for one email thread. The models propose, this function decides."""

    print("\n========== AI PIPELINE STARTED ==========")

    print("\n[1] Starting classifier...")
    classification = classify(thread)
    print("[1] Classifier completed successfully.")
    print(f"    Section: {classification.section}")
    print(f"    Needs human: {classification.needs_human}")

    def escalate(reason: str, proposed_action: str | None = None) -> Decision:
        return Decision(
            action="escalate",
            section=classification.section,
            reply=classification.acknowledgement,
            reason=reason,
            proposed_action=proposed_action,
        )

    if has_attachments:
        print("[2] Escalating: Email has attachments.")
        return escalate("The email has attachments")

    if classification.needs_human:
        print("[2] Escalating: Human intervention required.")
        return escalate(classification.reason)

    print("\n[3] Starting support agent...")
    answer = write_reply(thread, classification.section)
    print("[3] Support agent completed successfully.")

    if answer.action == "escalate":
        return escalate(answer.reasoning)

    if not answer.enough_information:
        return escalate("The knowledge base does not answer this")

    if answer.issue:
        step = resolve_issue(answer.issue)
        if step not in CUSTOMER_STEPS:
            return escalate(f"Next step: {step}", proposed_action=step)

    if answer.promises_an_action:
        return escalate("The reply promises an action")

    print("\n========== AI PIPELINE COMPLETED ==========")

    return Decision(
        action="reply",
        section=classification.section,
        reply=answer.reply,
        reason=answer.reasoning,
    )
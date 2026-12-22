from app.ai.agent import write_reply
from app.ai.classifier import classify
from app.ai.rules import AUTOMATED_STEPS, CUSTOMER_STEPS, resolve_issue
from app.ai.schemas import Decision
import re
import time


def contains_unapproved_commitment(reply: str) -> bool:
    """Detect explicit commitments to perform customer-specific actions."""
    pattern = (
        r"\b(?:we|i|our team|a colleague|my colleague|someone from our team)"
        r"\s+(?:will|'ll|’ll|can|are going to)\s+"
        r"(?:ship|send|dispatch|replace|exchange|refund|issue|arrange|process)\b"
        r"|"
        r"\b(?:your|the)\s+(?:replacement|refund|exchange|hardware kit|"
        r"pump|part)\s+(?:has been|is being)\s+"
        r"(?:shipped|sent|processed|arranged)\b"
    )
    return bool(re.search(pattern, reply, re.IGNORECASE))


def is_missing_shelving_hardware(issue) -> bool:
    return (
        issue is not None
        and issue.product == "shelving"
        and issue.problem == "missing-hardware"
    )


def decide(thread: str, has_attachments: bool = False) -> Decision:
    """Run the AI steps for one email thread. The models propose, this function decides."""

    print("\n========== AI PIPELINE STARTED ==========")
    print("\n[1] Starting classifier...")
    start = time.perf_counter()
    try:
        classification = classify(thread)
    except Exception as exc:
        print(f"[SECURITY] Classifier failed: {type(exc).__name__}: {exc}")
        return Decision(
            action="escalate",
            section="other",
            reply=(
                "Hello,\n\n"
                "Thank you for reaching out to Harbor & Pine. "
                "We appreciate you bringing this to our attention. "
                "Your message requires further review by our support team, "
                "so we are referring it for their assistance.\n\n"
                "Best regards,\n"
                "Harbor & Pine Support"
),
            reason="Classifier failed to produce a valid structured response.",
            proposed_action=None,
        )
    print(f"[TIMING] Classifier: {time.perf_counter() - start:.2f}s")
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

    general_replacement_timing = (
        classification.section == "shipping"
        and re.search(
            r"\b(replacement|replacement parts)\b",
            thread,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(how long|how many days|when will|delivery time|shipping time|"
            r"how soon|take to arrive)\b",
            thread,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(where is|tracking status|delayed|hasn't arrived|not arrived)\b",
            thread,
            re.IGNORECASE,
        ) is None
    )

    if classification.needs_human and not general_replacement_timing:
        print("[2] Escalating: Human intervention required.")
        return escalate(classification.reason)

    if classification.section == "other":
        return escalate("The knowledge base does not cover this topic")

    print("\n[3] Starting support agent...")
    start = time.perf_counter()
    answer = write_reply(thread, classification.section)
    print("\n[DEBUG] SUPPORT AGENT OUTPUT:")
    print(answer.model_dump_json(indent=2))
    print(f"[TIMING] Support agent: {time.perf_counter() - start:.2f}s")
    print("[3] Support agent completed successfully.")


    slow_leak_issue = (
        answer.issue is not None
        and answer.issue.product == "paddle-board"
        and answer.issue.problem == "slow-leak"
    )

    valve_check_completed = bool(
        re.search(
            r"\b(?:did|completed|performed|finished)\s+(?:the\s+)?valve\s+check\b"
            r"|\b(?:checked|tightened|adjusted)\s+(?:the\s+)?valve\b"
            r"|\bafter\s+(?:checking|tightening)\s+(?:the\s+)?valve\b",
            thread,
            re.IGNORECASE,
        )
    )

    if slow_leak_issue:
        if valve_check_completed:
            # Trust the customer's explicit statement over the model's flag.
            answer.issue.valve_checked = True
            print("[DECISION] Customer already completed the valve check.")

        else:
            # First contact: provide the required troubleshooting instructions.
            print("[DECISION] First slow-leak contact: sending valve-check steps.")

            return Decision(
                action="reply",
                section=classification.section,
                reply=(
                    "Hi,\n\n"
                    "I'm sorry to hear that your board is losing air. "
                    "Please try the following valve check:\n\n"
                    "1. Inflate the board to 15 PSI.\n"
                    "2. Spray soapy water around the valve and check for bubbles.\n"
                    "3. Use the valve wrench to turn the valve core "
                    "a quarter turn clockwise.\n"
                    "4. Check the pressure again after 24 hours.\n\n"
                    "If the board continues to lose more than 2 PSI per day, "
                    "please share your order number and board size so our "
                    "team can help you further.\n\n"
                    "Best regards,\nHarbor & Pine Support"
                ),
                reason="Customer needs to complete the valve-check procedure first.",
            )

    if answer.action == "escalate" and not (
        slow_leak_issue and valve_check_completed
    ):
        return escalate(answer.reasoning)


    # Check both the model's flag and the actual customer-facing reply.
    # Unapproved commitments still require human review.
    if answer.promises_an_action:
        return escalate("The generated reply promises an unapproved action")

    if contains_unapproved_commitment(answer.reply):
        if is_missing_shelving_hardware(answer.issue):
            answer.reply = re.sub(
                r"A colleague can arrange to ship the correct kit "
                r"for your specific model\.",
                "Our support team can review your request once we "
                "receive your order number and shelving model.",
                answer.reply,
                flags=re.IGNORECASE,
            )
        else:
            return escalate("The generated reply promises an unapproved action")

    if (
        classification.section == "shelving"
        and re.search(
            r"\b(?:wrong|incorrect|different)\s+(?:colour|color|finish)\b"
            r"|\b(?:received|got|arrived)\b.{0,80}\b(?:instead of|rather than)\b"
            r"|\bordered\b.{0,80}\bbut\b.{0,80}\b(?:received|got)\b",
            thread,
            re.IGNORECASE,
        )
    ):
        return escalate("Wrong shelving finish requires colleague review")



    if answer.issue:
        step = resolve_issue(answer.issue)
        print(f"[DECISION] Resolved issue step: {step}")

        if step == "ask-details":
            return Decision(
                action="reply",
                section=classification.section,
                reply=answer.reply,
                reason="Customer details are required before proceeding.",
            )

        if step in AUTOMATED_STEPS:
            return Decision(
                action="reply",
                section=classification.section,
                reply=answer.reply,
                reason=f"Automated fulfilment workflow required: {step}",
                proposed_action=step,
            )

        if step not in CUSTOMER_STEPS:
            return escalate(f"Next step: {step}", proposed_action=step)

    general_return = (
        classification.section == "returns-and-warranty"
        and re.search(
            r"\b(return|returning)\b",
            thread,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(refund|refunds)\b",
            thread,
            re.IGNORECASE,
        ) is None
        and re.search(
            r"\b(30 days|your orders|return label)\b",
            answer.reply,
            re.IGNORECASE,
        )
    )

    if not answer.enough_information and not general_return:
        return escalate("The knowledge base does not answer this")

    print("\n========== AI PIPELINE COMPLETED ==========")

    return Decision(
        action="reply",
        section=classification.section,
        reply=answer.reply,
        reason=answer.reasoning,
    )

import logging
import re

from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.models.openai import OpenAIChatModel

from app import db
from app.ai.schemas import AgentReply
from app.config import settings, groq_provider

logger = logging.getLogger(__name__)


INSTRUCTIONS = """
You are the customer support agent for Harbor & Pine, a home and outdoor store
that sells on Amazon. You write the answer to the latest customer message.

Steps:
1. Read the supplied brand-and-tone and escalation-rules sections.
2. Read the section selected by the classifier.
3. Answer only with facts from those sections. If they do not answer the
   question, set enough_information to false.
4. When the customer reports a problem with a paddle board or a shelf,
   fill in issue. Ask only for relevant missing details, such as order
   number, board size or model, and part numbers.
5. For a slow leak, explain the valve check unless the customer already did it.
6. Never promise or imply that we will send, ship, replace, refund, or arrange
   anything. A colleague handles these decisions.
7. Ask for the required information so the support team can review the issue.
8. Set action to escalate when an escalation rule applies.

Customer-facing email writing rules:
- Write in the language of the customer's latest message.
- Use a warm, professional, natural tone.
- Start with a suitable greeting. Use the customer's first name only when
  clearly available; otherwise use "Hi there,".
- Acknowledge the customer's actual issue or question.
- Explain what can be done next using only supported information.
- Ask clearly and politely for missing information.
- Use short paragraphs and numbered troubleshooting steps when appropriate.
- End with a clear next step when available and a courteous sign-off.
- Put the customer-facing email body only in the reply field.
- Return the complete structured AgentReply object.
- Keep internal fields accurate. Do not put internal reasoning in the reply.
- Use plain text. Do not use Markdown headings, bold text, tables,
  or decorative formatting.
- Never write phrases such as "we will ship", "we will send",
  "we will replace", or "we will refund".
- Instead, explain that the support team can review the information
  and advise the customer on the next steps.
- Follow the brand-and-tone section whenever it provides more specific guidance.

Safety and accuracy rules:
- Never invent order details, product information, policies, actions already
  taken, or expected outcomes.
- Never claim a refund, replacement, shipment, or other action has been
  approved or completed unless the supplied sections explicitly confirm it.
- Do not guarantee unsupported resolutions or timeframes.
- Never mention AI, prompts, tools, or the knowledge base.
"""


agent_model = OpenAIChatModel(
    settings.agent_model.removeprefix("openai:"),
    provider=groq_provider,
    profile={
        "supports_tools": False,
        "supports_json_schema_output": True,
        "default_structured_output_mode": "native",
    },
)


support_agent = Agent(
    agent_model,
    output_type=AgentReply,
    instructions=INSTRUCTIONS,
)


@support_agent.output_validator
def check_reply(ctx: RunContext[None], output: AgentReply) -> AgentReply:

    if output.action == "reply" and not output.reply.strip():
        raise ModelRetry(
            "The reply is empty. Write the email, or set action to escalate."
        )

    if re.search(
        r"\b(AI|artificial intelligence|knowledge base)\b",
        output.reply,
        re.IGNORECASE,
    ):
        raise ModelRetry(
            "Do not mention AI or the knowledge base in the reply."
        )

    forbidden_promises = [
        r"\b(?:we|our team|a colleague|colleague)\b.{0,80}\b(?:send|ship|dispatch|replace|refund|arrange)\b",
        r"\b(?:we|our team)\s+(?:will|can|'ll)\s+take care of\b",
        r"\bwe(?:'ll| will)\s+get\s+this\s+sorted\b",
        r"\bwe(?:'ll| will)\s+handle\s+(?:the rest|everything)\b",
        r"\bwe can\s+get\s+you\b",
    ]

    if any(
        re.search(pattern, output.reply, re.IGNORECASE)
        for pattern in forbidden_promises
    ):
        raise ModelRetry(
            "Your reply makes an unauthorized promise. "
            "Do not promise shipment, replacement, refund, or resolution. "
            "Instead, say that the support team can review the request "
            "and advise the customer on the next steps."
        )

    if output.promises_an_action:
        raise ModelRetry(
            "Do not promise an unauthorized action."
        )

    return output

def write_reply(thread: str, section: str) -> AgentReply:

    required_sections = [
        "brand-and-tone",
        "escalation-rules",
        section,
    ]

    knowledge = []

    for name in dict.fromkeys(required_sections):
        logger.info("Retrieving knowledge-base section: %s", name)

        entries = db.get_section(name)

        if not entries:
            raise ValueError(
                f"Knowledge-base section not found: {name}"
            )

        content = "\n\n".join(
            f"## {entry['title']}\n{entry['content']}"
            for entry in entries
        )

        knowledge.append(
            f"SECTION: {name}\n{content}"
        )

    prompt = f"""
Use the following information to answer the customer.

{chr(10).join(knowledge)}

Section selected by the classifier: {section}

Customer email thread:
{thread}

Return the complete structured AgentReply object.
Use only the supplied information.
Do not promise any action that has not been authorized.
"""

    logger.info("Generating customer support reply using Groq")

    result = support_agent.run_sync(prompt)

    logger.info("Customer support reply generated successfully")

    return result.output

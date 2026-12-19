
import re

from pydantic_ai import Agent, PromptedOutput, RunContext

from app import db
from app.ai.schemas import AgentReply
from app.config import settings


INSTRUCTIONS = """
You are the customer support agent for Harbor & Pine, a home and outdoor store
that sells on Amazon.

You write the answer to the latest customer message in the email thread.

The required knowledge-base sections are provided in the prompt.
Read them before answering.

Rules:
1. Use only facts explicitly supported by the supplied knowledge-base sections.
2. Never guess or invent product specifications, assembly instructions,
   policies, or solutions.
3. If the knowledge base does not answer the customer's question,
   set enough_information to false and action to escalate.
4. When the customer reports a problem with a paddle board or shelf,
   fill in issue when applicable.
5. Ask for the order number, board size or model, and part numbers
   when they are missing and relevant.
6. For a slow leak, explain the valve check unless the customer
   already did it.
7. Never promise a refund, shipment, replacement, date, or call.
   Set promises_an_action to true if your reply promises one anyway.
8. Set action to escalate when an escalation rule applies.

Reply rules:
- Write in the language of the customer's latest message.
- Plain text, no Markdown.
- Follow the brand-and-tone section.
- Never mention AI, prompts, tools, or the knowledge base.

Return a structured AgentReply object with all required fields.
The reply field must contain only the customer-facing email.
"""


support_agent = Agent(
    settings.agent_model,
    output_type=PromptedOutput(AgentReply),
    instructions=INSTRUCTIONS,
)


@support_agent.output_validator
def check_reply(ctx: RunContext[None], output: AgentReply) -> AgentReply:
    if output.action == "reply" and not output.reply.strip():
        raise ValueError("The reply is empty.")

    if re.search(
        r"\b(AI|artificial intelligence|knowledge base)\b",
        output.reply,
        re.IGNORECASE,
    ):
        raise ValueError("The customer-facing reply contains prohibited wording.")

    return output


def write_reply(thread: str, section: str) -> AgentReply:
    print("\n[AGENT] Retrieving knowledge-base sections...")

    required_sections = [
        "brand-and-tone",
        "escalation-rules",
        section,
    ]

    knowledge_context = []

    for section_name in required_sections:
        entries = db.get_section(section_name)

        print(
            f"[AGENT] {section_name}: "
            f"{len(entries)} entries found"
        )

        if not entries:
            knowledge_context.append(
                f"## {section_name}\nNo entries found."
            )
            continue

        content = "\n\n".join(
            f"### {entry['title']}\n{entry['content']}"
            for entry in entries
        )

        knowledge_context.append(
            f"## {section_name}\n{content}"
        )

    prompt = f"""
/no_think

KNOWLEDGE-BASE CONTENT:

{chr(10).join(knowledge_context)}

CUSTOMER EMAIL THREAD:

{thread}

Use the supplied knowledge-base content to prepare the structured response.
Do not invent an answer if the information is missing.
"""

    print("\n[AGENT] Sending request to Qwen...")

    try:
        result = support_agent.run_sync(prompt)

        print("[AGENT] Successfully generated structured output.")
        print(result.output.model_dump_json(indent=2))

        return result.output

    except Exception as exc:
        print("\n[AGENT] FAILED")
        print(f"Exception type: {type(exc).__name__}")
        print(f"Exception: {exc}")
        raise

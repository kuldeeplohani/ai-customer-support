# AI Customer Support Automation

An LLM-powered customer support automation system that processes customer emails, understands their intent, generates context-aware responses, and intelligently escalates cases that require human intervention.

Built using Python, Pydantic AI, Gmail API, Supabase, and locally hosted LLMs.

## Overview

Customer support teams handle a large volume of repetitive emails involving product queries, shipping issues, returns, warranties, and technical problems.

This project automates the initial handling of customer support emails through a structured AI pipeline. Instead of allowing an LLM to independently decide every action, the system combines AI-generated outputs with deterministic business rules to ensure that responses remain relevant, controlled, and safe.

The application is designed around a fictional home and outdoor retail business, **Harbor & Pine**.

## Key Features

- **Intelligent Email Classification:** Automatically categorizes incoming customer emails into predefined support categories.
- **AI-Powered Response Generation:** Generates contextual responses using an LLM and relevant business documentation.
- **Knowledge Base Integration:** Retrieves product information, shipping policies, warranty details, and escalation guidelines from a structured knowledge base.
- **Human-in-the-Loop Escalation:** Routes sensitive, unsupported, or high-risk customer queries to human support.
- **Business Rule Validation:** Prevents unauthorized promises involving refunds, replacements, shipments, or other actions.
- **Gmail Integration:** Connects with Gmail using OAuth 2.0 for email-related workflows.
- **Persistent Storage:** Uses PostgreSQL through Supabase to store and retrieve knowledge base information.
- **LLM Evaluation:** Evaluates classification and decision-making against a collection of predefined customer email scenarios.

## System Architecture

The application follows a modular, multi-stage processing architecture.

```text
              Incoming Customer Email
                        |
                        v
                 Gmail Integration
                        |
                        v
                 Email Processing
                        |
                        v
                AI Classification
                        |
             +----------+----------+
             |                     |
             v                     v
       Human Escalation       Support Agent
             |                     |
             |                     v
             |              Knowledge Retrieval
             |                     |
             |                     v
             |              Response Generation
             |                     |
             |                     v
             |             Output Validation
             |                     |
             |                     v
             |              Business Rules
             |                     |
             +----------+----------+
                        |
                        v
                 Final Decision
                        |
              +---------+---------+
              |                   |
              v                   v
         Send/Prepare         Human Review
          Response             Required
```

## How It Works

### 1. Email Classification

The classification agent analyzes the latest customer message and assigns it to one of the following categories:

- `paddle-boards`
- `shelving`
- `returns-and-warranty`
- `shipping`
- `other`

It also identifies the language, determines whether human intervention is required, and generates an acknowledgement when escalation is necessary.

### 2. Knowledge-Based Response Generation

The support agent retrieves relevant information from the knowledge base before generating a response.

It uses the following resources:

- Brand and communication guidelines
- Escalation policies
- Paddle board product documentation
- Shelving and assembly instructions
- Returns and warranty policies
- Shipping information

The agent is instructed to answer using documented information rather than inventing product details or policies.

### 3. Business Rule Validation

The system applies deterministic checks to the agent's proposed response.

It escalates a case when:

- The customer requests a refund or chargeback.
- The customer is angry or threatens a negative review.
- The customer requests a manager or human representative.
- The email involves an injury or safety concern.
- The email contains attachments.
- The knowledge base cannot answer the question.
- The generated response promises an unauthorized business action.

This ensures that the LLM proposes a response while the application retains control over the final decision.

### 4. Human Escalation

Cases that require human intervention are routed for review instead of being handled through an unsupported automated response.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Framework | Pydantic AI |
| LLM | Ollama / Qwen |
| Email Integration | Gmail API |
| Authentication | Google OAuth 2.0 |
| Database | PostgreSQL |
| Database Platform | Supabase |
| Dependency Management | uv |
| Evaluation Framework | Pydantic Evals |
| Version Control | Git and GitHub |

## Project Structure

```text
ai-customer-support/
│
├── app/
│   ├── ai/
│   │   ├── agent.py
│   │   ├── classifier.py
│   │   ├── decide.py
│   │   ├── rules.py
│   │   └── schemas.py
│   │
│   ├── config.py
│   ├── db.py
│   ├── gmail.py
│   ├── guards.py
│   ├── main.py
│   ├── pipeline.py
│   └── poller.py
│
├── evals/
│   ├── golden_emails.py
│   └── run_evals.py
│
├── knowledge_base/
│   ├── brand-and-tone.md
│   ├── escalation-rules.md
│   ├── paddle-boards.md
│   ├── returns-and-warranty.md
│   ├── shelving.md
│   └── shipping.md
│
├── playground/
│   └── try_pipeline.py
│
├── scripts/
│   ├── get_refresh_token.py
│   ├── gmail_check.py
│   └── seed_knowledge_base.py
│
├── supabase/
│   └── migrations/
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- uv package manager
- Docker
- Supabase CLI
- Ollama (if using a locally hosted model)
- Google Cloud project with Gmail API enabled

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-customer-support.git

cd ai-customer-support
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Configure the required credentials and application settings:

```env
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REFRESH_TOKEN=

DATABASE_URL=

CLASSIFIER_MODEL=
AGENT_MODEL=

POLL_INTERVAL_SECONDS=30

DASHBOARD_USERNAME=admin
DASHBOARD_PASSWORD=
```

Add the appropriate model provider credentials or local Ollama endpoint configuration required by your selected models.

**Important:** Never commit your `.env` file or expose OAuth tokens and database credentials.

### 4. Configure the database

Start your local Supabase environment:

```bash
supabase start
```

Apply database migrations:

```bash
supabase db push
```

Seed the knowledge base:

```bash
uv run python -m scripts.seed_knowledge_base
```

### 5. Configure Gmail OAuth

Set up Gmail API credentials through Google Cloud Console and configure the OAuth credentials in your `.env` file.

The project includes scripts for obtaining a refresh token and checking Gmail connectivity.

## Running Evaluations

The project includes a collection of predefined customer email scenarios to evaluate the classification and decision-making pipeline.

Run:

```bash
uv run python -m evals.run_evals
```

The evaluation framework checks:

- Whether the email is assigned to the correct support category.
- Whether the system makes the correct reply or escalation decision.

The evaluation cases are maintained in `evals/golden_emails.py`.

## Design Principles

**1. AI proposes, application decides**

The LLM generates classifications and response suggestions, while deterministic business rules control the final decision.

**2. Knowledge-grounded responses**

Customer responses must be supported by the available business documentation.

**3. Human oversight**

Sensitive cases and situations requiring business authorization are escalated rather than handled autonomously.

**4. Modular architecture**

Classification, response generation, validation, database operations, and email integration are separated into independent modules.

## Future Improvements

- Add more comprehensive evaluation metrics for response quality and escalation accuracy.
- Introduce automated regression testing for LLM outputs.
- Improve structured output reliability across different local and hosted models.
- Add monitoring and analytics for email classification and escalation trends.
- Expand support for additional product categories and languages.
- Improve retry handling and resilience for external API failures.

## Author

**Kuldeep Lohani**

MCA – Data Science & Informatics  
National Institute of Technology Patna

[GitHub](https://github.com/kuldeeplohani)

---

*An ongoing project exploring practical applications of LLMs, agentic workflows, structured outputs, and rule-based decision systems in customer support automation.*

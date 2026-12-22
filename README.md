# AI-Powered Customer Support Automation

An intelligent customer support automation system that processes incoming customer emails, classifies issues, retrieves relevant information from a knowledge base, and generates context-aware responses. It also supports ticket management, human escalation, and monitoring through a web dashboard.

**Live Demo:** https://ai-customer-support-e67p.onrender.com  
**GitHub Repository:** https://github.com/kuldeeplohani/ai-customer-support

---

## Overview

This project automates customer support workflows for a fictional e-commerce company, **Harbor & Pine**.

The system monitors a Gmail inbox, identifies customer queries, determines the appropriate support category, and generates responses using an AI-powered workflow. It uses a knowledge base to ground responses in available information and can escalate cases that require human intervention.

A React-based dashboard provides visibility into incoming emails, support tickets, generated responses, and knowledge-base information.

## Key Features

- **Automated Email Monitoring:** Monitors a Gmail inbox for new customer messages.
- **AI-Powered Classification:** Identifies the category and intent of incoming support requests.
- **Knowledge Base Retrieval:** Retrieves relevant information to ground AI-generated responses.
- **Context-Aware Responses:** Generates customer-specific replies based on the email and retrieved information.
- **Human Escalation:** Routes cases requiring additional attention for manual review.
- **Ticket Management:** Maintains records of customer interactions and support activities.
- **Admin Dashboard:** Provides a centralized interface to monitor emails, tickets, messages, events, and knowledge-base content.
- **Containerized Deployment:** Uses Docker to package the frontend and backend application for deployment.

## System Architecture

The system follows this workflow:

```text
       CUSTOMER EMAIL
              |
              v
          GMAIL API
              |
              v
        EMAIL POLLER
              |
              v
        FASTAPI BACKEND
              |
              v
        AI CLASSIFIER
              |
              v
    KNOWLEDGE BASE RETRIEVAL
              |
              v
      AI RESPONSE AGENT
              |
              v
       DECISION MAKING
              |
        +-----+-----+
        |           |
        v           v
   AUTO REPLY    ESCALATION
        |           |
        v           v
     GMAIL       HUMAN REVIEW
        |           |
        +-----+-----+
              |
              v
      SUPABASE DATABASE
              |
              v
     REACT ADMIN DASHBOARD
```

## AI Processing Workflow

The application follows a multi-stage AI workflow:

1. **Email Ingestion:** The Gmail poller checks the configured inbox for new customer emails.
2. **Classification:** The AI classifier determines the relevant support category and identifies the customer's issue.
3. **Knowledge Retrieval:** Relevant knowledge-base information is retrieved to provide context for response generation.
4. **Response Generation:** The AI agent uses the customer email and retrieved information to prepare an appropriate response.
5. **Decision Making:** The system determines whether the issue can be handled automatically or requires human intervention.
6. **Execution:** The application sends an appropriate email response or records the case for escalation.
7. **Monitoring:** Email processing events, tickets, and messages are stored and made available through the dashboard.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| AI Framework | Pydantic AI |
| LLM Provider | Groq |
| Frontend | React, TypeScript, Vite |
| Database | Supabase, PostgreSQL |
| Email Integration | Gmail API |
| Containerization | Docker |
| Process Management | Supervisor |
| Deployment | Render |

## Dashboard

The application includes a web-based administration dashboard for monitoring the support workflow.

**Dashboard modules:**

- **Events:** View application activity and processing events.
- **Tickets:** Monitor customer support tickets.
- **Messages:** Review incoming customer messages and generated replies.
- **Knowledge Base:** View the information used by the AI agent when preparing responses.

## Docker and Deployment

The application is containerized using a **multi-stage Docker build**.

- The frontend is built separately using Node.js.
- The Python backend and compiled frontend are packaged into the final Docker image.
- Supervisor manages the FastAPI application and Gmail polling process within the container.
- The application is deployed on Render.

Deployment configuration and credentials are maintained separately from the public source code.

## Evaluation

The project includes an evaluation workflow for testing the AI classification and response-generation pipeline against predefined customer-support scenarios.

Evaluation focuses on:

- Correct identification of customer-support categories.
- Appropriate handling of customer requests.
- Consistency with knowledge-base information.
- Correct reply or escalation decisions.
- Quality and relevance of generated responses.

## Security and Configuration

The application uses environment variables to manage sensitive configuration, including:

- Gmail API credentials and refresh token.
- Database connection details.
- LLM API configuration.
- Dashboard authentication credentials.

Sensitive credentials and environment-specific configuration are not included in the public repository.

## Future Improvements

- Improve classification and response-generation accuracy.
- Expand the knowledge base with additional support scenarios.
- Strengthen evaluation with more comprehensive test cases.
- Introduce advanced analytics for support performance.
- Improve human-in-the-loop review and escalation workflows.

## Author

**Kuldeep Lohani**

MCA – Data Science & Informatics  
National Institute of Technology Patna

- [GitHub](https://github.com/kuldeeplohani)
- [LinkedIn](https://www.linkedin.com/in/kuldeeplohani)

---

*Developed as an AI-powered customer support automation project integrating LLMs, email automation, knowledge retrieval, and full-stack application development.*

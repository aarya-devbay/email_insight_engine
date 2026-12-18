# InfoJoy Email Intelligence Engine - Project Summary

## Purpose

InfoJoy is an email-intelligence engine that converts customer emails into structured, reusable business insights.

The long-term goal is to create an engine **already trained on millions of emails and their insights**, which **any LLM can use** to understand customer context without repeatedly processing or relearning raw email data.

This information can help sales and support teams identify requirements, pricing discussions, objections, competitor mentions, buying signals, and recurring customer patterns.

> **Current status:** The repository is a local CPU proof of concept. It demonstrates the required pipeline, but it is not yet trained or deployed at the scale of millions of emails.

## What We Used and Why

| Technology | Purpose | Why it is used |
|---|---|---|
| **FastAPI** | API and request handling | Provides a simple interface for email analysis and insight retrieval |
| **Python** | Processing and integration | Coordinates models and business-logic workflows |
| **GLiNER** | Entity extraction | Finds people, companies, products, competitors, prices, dates, durations, requirements, and problems |
| **BGE Embeddings** | Semantic text representation | Converts email text into a 384-dimensional vector for similarity and future retrieval |
| **PyTorch CPU** | Local model inference | Runs the models locally without external AI inference services |
| **Qwen3-0.6B** | Insight summarization | Generates short summaries from supplied evidence |
| **JSONL storage** | Prototype persistence | Stores processed email records and supports recurring-insight discovery |

The project also includes the Hugging Face Transformers library and NumPy. Pandas and scikit-learn are installed, but the current source code does not use them in the email workflow.

## How It Works

1. FastAPI receives an email containing an email ID, customer ID, subject, sender, and body.
2. The email subject and body are combined.
3. **GLiNER** extracts configured business entities and confidence scores.
4. **BGE** generates a normalized 384-value email embedding.
5. Python creates a structured record with email details, entities, embedding, and processing status.
6. The record is appended to `data/processed_emails.jsonl`.
7. Python insight discovery reads stored records and groups entities by label and value.
8. The insights endpoint returns repeated entities, email counts, and supporting evidence.
9. Qwen3 can summarize selected findings using only the provided evidence.

## Architecture

```mermaid
flowchart LR
    Client[API or Application] --> API[FastAPI]
    API --> Processor[Python Email Processor]
    Processor --> GLiNER[GLiNER<br/>Entity Extraction]
    Processor --> BGE[BGE<br/>384-Dimensional Embeddings]
    GLiNER --> Record[Structured Email Record]
    BGE --> Record
    Record --> Store[JSONL Data Store]
    Store --> Discovery[Python Insight Discovery]
    Discovery --> Insights[Recurring Entities and Evidence]
    Insights --> Qwen[Qwen3-0.6B]
    Qwen --> API
```

All model inference currently runs locally on CPU. GLiNER and BGE load local model files at startup. Qwen3 loads local model files when a summary is requested and does not use an external AI inference API.

## Processing Pipeline

```mermaid
flowchart TD
    A[Receive Email] --> B[Validate Email Body]
    B --> C[Combine Subject and Body]
    C --> D[Extract Entities with GLiNER]
    C --> E[Generate Embedding with BGE]
    D --> F[Build Structured Record]
    E --> F
    F --> G[Store Email and Results]
    G --> H[Aggregate Recurring Entities]
    H --> I[Attach Supporting Evidence]
    I --> J[Generate Qwen3 Summary]
    J --> K[Return Insight API Response]
```

## Core Functionalities

- Extract entity types and text spans from emails.
- Identify products, competitors, organizations, locations, prices, dates, durations, and contact details.
- Detect business requirements and problems when expressed as text recognized by GLiNER.
- Generate and store normalized semantic embeddings.
- Find recurring entity values across processed emails.
- Return source-email references and evidence.
- Generate evidence-grounded summaries with Qwen3.
- Exclude full embeddings from the email-analysis API response.

The current insight engine is entity-based. It does **not** yet contain dedicated models or rules for classifying sentiment, intent, buying stage, objection type, or competitor strategy.

## API Endpoints

| Endpoint | Function |
|---|---|
| `GET /` | Confirms that the API is running |
| `GET /health` | Reports service health |
| `POST /api/v1/email/analyze` | Processes and stores an email; returns entities and metadata |
| `GET /api/v1/insights` | Returns recurring entities and supporting evidence |
| `POST /api/v1/insights/summary` | Uses Qwen3 to summarize selected insights |

## Current and Future Scale

**Working today:**

- Local CPU model loading and entity extraction.
- 384-dimensional BGE embeddings.
- JSONL email storage.
- Recurring-entity discovery.
- Evidence-backed insight API responses.
- Local Qwen3 summary generation.

**Not yet developed:**

- Training or fine-tuning on millions of emails.
- Production mailbox ingestion or live email connectors.
- Authentication and tenant isolation.
- A database or vector database.
- Semantic search and customer trend tracking.
- Email sending and AI sales-assistant actions.
- Automated endpoint test coverage.

The engine can be extended to millions of emails by training and evaluating on a large historical email corpus, moving storage to a database and vector index, processing email in batch and live pipelines, and exposing structured insights through APIs that **any LLM** can retrieve.

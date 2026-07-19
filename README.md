# EduPath — Personalised AI Learning Platform

> Upload any PDF course material and get AI-generated quizzes, a knowledge graph, a personalised study plan, and a RAG-powered Q&A assistant — all running on a ~$1-3/month AWS stack.

---

## Features

| Feature | Details |
|---|---|
| **PDF Ingestion** | Upload PDF → chunked → embedded → FAISS index + BART summary |
| **Quiz Generation** | T5-based MCQ generation from your course content |
| **Adaptive Scoring** | Per-topic scoring, gap detection, retake support |
| **Knowledge Graph** | spaCy NER + NetworkX + K-Means topic clustering |
| **Study Plan** | LangGraph pipeline → Claude Haiku → personalised plan based on quiz gaps |
| **Ask AI** | FAISS retrieval + Claude Haiku for grounded Q&A |
| **React Frontend** | Next.js 14 App Router, TanStack Query, Tailwind CSS |

---

## Architecture

```
Frontend (Next.js 14)
       │
       ▼
FastAPI (REST API)
       │
       ├── Ingestion Worker  (SQS → PDF → FAISS → DynamoDB)
       ├── Quiz Service      (T5 model, DynamoDB)
       ├── Graph Service     (spaCy + NetworkX + K-Means, cached in DynamoDB)
       ├── Study Plan Service (LangGraph: assess → retrieve → Claude Haiku)
       └── Ask Service       (FAISS retrieval + Claude Haiku)
       │
       ▼
AWS: DynamoDB · S3 · SQS · Bedrock (Claude Haiku 4.5)
HuggingFace: T5 · BART · sentence-transformers (local CPU)
```

---

## Tech Stack

**Backend** — Python 3.11 · FastAPI · Pydantic v2 · LangGraph · HuggingFace Transformers · spaCy · NetworkX · scikit-learn · FAISS · boto3 · structlog

**Frontend** — Next.js 14 (App Router) · TypeScript · Tailwind CSS · TanStack Query v5 · Zod

**AWS** — DynamoDB · S3 · SQS · Bedrock (Claude Haiku 4.5)

**Infrastructure** — Terraform (modules: dynamodb, s3, sqs, cognito)

---

## Estimated AWS Cost

~$1–3/month for light usage. No OpenSearch, no ECS Fargate — all HuggingFace models run locally on CPU.

---

## Quick Start

### Prerequisites
- Python 3.11+ · Node.js 18+ · Terraform 1.5+
- AWS account with Bedrock model access enabled for **Claude Haiku 4.5**

### 1. Clone & configure

```bash
git clone https://github.com/priyanshuagarkar/edupath.git
cd edupath

python -m venv venv
.\venv\Scripts\Activate.ps1      # Windows
# source venv/bin/activate       # macOS/Linux

pip install -r requirements.txt
cp .env.example .env             # fill in your AWS credentials
```

### 2. Provision AWS infrastructure

```bash
cd infrastructure/terraform
terraform init
terraform workspace new dev
terraform apply -var="environment=dev"
cd ../..
```

### 3. Start the API

```bash
uvicorn app.main:app --reload --port 8000
```

### 4. Start the ingestion worker (separate terminal)

```bash
python -m app.workers.ingestion_worker
```

### 5. Start the frontend

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
# Open http://localhost:3000
```

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/courses/upload` | Upload a PDF course |
| `GET` | `/api/v1/courses` | List all courses |
| `GET` | `/api/v1/courses/{id}` | Get course details |
| `GET` | `/api/v1/courses/{id}/quiz` | Generate a quiz |
| `POST` | `/api/v1/courses/{id}/quiz/{qid}/submit` | Submit answers |
| `GET` | `/api/v1/graph/{id}` | Get knowledge graph |
| `GET` | `/api/v1/graph/{id}/topics` | Get topic clusters |
| `POST` | `/api/v1/plans/{id}` | Generate study plan |
| `GET` | `/api/v1/plans/{id}` | Get existing plan |
| `POST` | `/api/v1/ask` | Ask a question (RAG) |

Interactive docs at `http://localhost:8000/docs`

---

## Project Structure

```
edupath/
├── app/                     # FastAPI application
│   ├── api/v1/              # Route handlers
│   ├── core/                # Config, logging, exceptions, dependencies
│   ├── repositories/        # DynamoDB + S3 data access
│   ├── schemas/             # Pydantic request/response models
│   ├── services/            # Business logic
│   └── workers/             # SQS ingestion worker
├── ai/                      # AI/ML components
│   ├── clients/             # Bedrock client (with retry + token logging)
│   ├── graph/               # LangGraph state + study plan graph
│   ├── knowledge_graph/     # spaCy extractor, NetworkX builder, K-Means
│   ├── models/              # HuggingFace wrappers (T5, BART, embedder)
│   ├── nodes/               # LangGraph nodes (assess, retrieve, plan)
│   └── rag/                 # FAISS store, PDF chunker, retriever
├── infrastructure/
│   └── terraform/           # AWS infrastructure as code
└── frontend/                # Next.js 14 frontend
    ├── app/                 # Pages (dashboard, course detail)
    ├── components/          # UI components and tab views
    └── lib/                 # API client, TanStack Query hooks, Zod schemas
```

---

## Environment Variables

See [`.env.example`](.env.example) for all required variables.

Key variables:
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` — IAM credentials
- `BEDROCK_MODEL_ID` — `us.anthropic.claude-haiku-4-5-20251001-v1:0`
- `SQS_INGESTION_QUEUE_URL` — Queue URL for async PDF processing
- `HF_CACHE_DIR` — Local directory for HuggingFace model cache

---

## License

MIT

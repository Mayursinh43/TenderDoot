# TenderDoot

AI-powered Government Tender Navigator for India

## Overview

TenderDoot is an intelligent platform that helps businesses discover and win government contracts in India. It uses AI/ML techniques including RAG (Retrieval-Augmented Generation) to match business profiles with relevant tender opportunities based on NIC codes (National Industrial Classification).

### Key Features

- **Smart Search**: Natural language search powered by AI to find relevant tenders
- **NIC Code Matching**: Automatic classification and matching based on India's National Industrial Classification system
- **AI-Powered Analysis**: Deep analysis of tender requirements, eligibility, and competition
- **Personalization**: Business profile-based recommendations and saved opportunities
- **Multi-Source Aggregation**: Data from GeM, eProcure, and state government portals

## Product Roadmap

### Phase 1: AI-Powered Search (Current)
- Natural language search with RAG
- NIC code-based filtering
- Business profile matching
- Basic tender discovery

### Phase 2: Deep Research (Future)
- Document AI for requirement analysis
- Incumbent matching and competitive analysis
- Advanced eligibility checking

### Phase 3: Proposal Generation (Future)
- AI-assisted proposal drafting
- Template generation
- Compliance checking

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL with pgvector extension
- **Vector Search**: Sentence Transformers + pgvector
- **LLM**: Anthropic Claude API

### Frontend
- **Framework**: Next.js 14 with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand + React Query
- **Forms**: React Hook Form + Zod

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ with pgvector extension
- Anthropic API key (for AI features)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Set up the database:
```bash
# Create database
createdb tenderdoot

# Enable pgvector extension
psql tenderdoot -c "CREATE EXTENSION vector;"
```

6. Run the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser.

### Using Docker

```bash
docker-compose up -d
```

## API Documentation

Once the backend is running, access the API documentation at:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Project Structure

```
TenderDoot/
├── backend/
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Configuration
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Business logic
│   ├── data/               # Sample data
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/            # Next.js pages
│   │   ├── components/     # React components
│   │   ├── lib/            # API client & stores
│   │   └── hooks/          # Custom hooks
│   └── package.json
└── docker-compose.yml
```

## Key Concepts

### NIC Codes
India uses the National Industrial Classification (NIC) system for categorizing economic activities. TenderDoot uses these codes to:
- Classify business profiles
- Categorize tender opportunities
- Match businesses with relevant tenders

### RAG (Retrieval-Augmented Generation)
TenderDoot uses RAG to:
- Generate vector embeddings for tenders and business profiles
- Perform semantic similarity search
- Provide relevant context to LLM for analysis

### Match Scoring
Tenders are scored based on:
- Semantic similarity with search query (50%)
- Business profile match (30%)
- NIC code alignment (15%)
- Location proximity (5%)

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| DATABASE_URL | PostgreSQL connection string | Yes |
| ANTHROPIC_API_KEY | Anthropic API key for Claude | Yes |
| SECRET_KEY | JWT secret key | Yes |
| EMBEDDING_MODEL | Sentence Transformer model | No |
| LLM_MODEL | Claude model to use | No |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details.

## Support

For questions or issues, please open a GitHub issue or contact support.

---

Built with AI to help Indian businesses navigate government contracting.

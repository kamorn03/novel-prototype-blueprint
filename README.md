# Prompten - AI Novel Generator

An AI-powered novel writing assistant that helps authors create structured novels using retrieval-augmented generation and style analysis.

## Features

- **Corpus Indexing**: Analyze existing writing samples to learn author style
- **Project Management**: Create and manage novel projects with chapter blueprints
- **AI Generation**: Generate chapters using contextual prompts and style matching
- **Anti-Plagiarism**: Built-in similarity checking to ensure originality
- **Vector Search**: Semantic search capabilities for content retrieval

## Quick Start

### 1. Prerequisites

- Python 3.8+
- PostgreSQL 12+ with pgvector extension
- OpenAI API key (for embeddings, optional)

### 2. Database Setup

```bash
# Create database
createdb prompten_db

# Install pgvector extension
psql -d prompten_db -c "CREATE EXTENSION vector;"

# Initialize database with schema
python init_db.py
```

Or manually:
```bash
psql -d prompten_db -f schema_postgres.sql
```

### 3. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your database URL and API keys
nano .env
```

### 4. Installation

```bash
# Install dependencies
pip install -e .

# Run tests
pytest tests/ -v
```

### 5. Start the Server

```bash
# Development mode
uvicorn main:app --reload

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 6. API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

## API Usage

### Index a Corpus
```bash
curl -X POST "http://localhost:8000/corpus/index" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "/path/to/your/writing/samples",
    "exclude_nc": true
  }'
```

### Create a Project
```bash
curl -X POST "http://localhost:8000/projects/bootstrap-from-corpus" \
  -H "Content-Type: application/json" \
  -d '{
    "corpus_id": "your_corpus_id",
    "preset_id": "novel_preset",
    "project_title": "My Epic Novel",
    "chapter_count": 20
  }'
```

### Generate a Chapter
```bash
curl -X POST "http://localhost:8000/agent/generate-chapter" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "your_project_id",
    "chapter_order": 1,
    "target_words": 1500
  }'
```

## Project Structure

```
prompten-prototype-01/
├── prompten/              # Core package
│   ├── models.py         # Pydantic models
│   ├── storage.py        # Data structures
│   ├── presets.py        # Built-in presets
│   └── ...
├── routes/               # API routes
├── tests/               # Test suite
├── database.py          # Database layer
├── config.py            # Configuration
├── main.py              # FastAPI app
├── schema_postgres.sql  # Database schema
└── pyproject.toml       # Project metadata
```

## Development

### Running Tests
```bash
pytest tests/ -v
```

### Code Quality
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

### Database Migrations
When updating the schema:
1. Update `schema_postgres.sql`
2. Create migration scripts for existing databases
3. Update the `DatabaseStorage` class if needed

## Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- `DEBUG`: Enable debug mode
- `OPENAI_API_KEY`: For embedding generation
- `LOG_LEVEL`: Logging verbosity

## Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

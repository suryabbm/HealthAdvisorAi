# Agentic AI Workflow System

A FastAPI-based agentic AI workflow system that orchestrates multiple AI agents to fetch data from Supabase, analyze it based on multiple criteria, build context, generate markdown reports, and incorporate human feedback.

## Architecture Overview

The system consists of several specialized agents:

1. **Data Fetcher Agent**: Retrieves data from Supabase
2. **Analysis Agent**: Analyzes data based on multiple criteria (uses GPT-4)
3. **Context Builder Agent**: Summarizes analysis with rich details (uses GPT-4)
4. **Memory Agent**: Stores and retrieves information from Supabase
5. **Markdown Generator Agent**: Creates formatted markdown documents
6. **Feedback Agent**: Handles human-in-the-loop feedback
7. **Workflow Orchestrator**: Coordinates all agents

## Features

- Multi-agent orchestration
- Supabase integration for data storage and retrieval
- Human-in-the-loop feedback system
- Memory persistence across sessions
- Markdown report generation
- RESTful API endpoints

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Set up Supabase:
   - Create a Supabase project
   - Run the schema SQL in `supabase_schema.sql`
   - Add your Supabase URL and key to `.env`

## Configuration

Edit `.env` file with:
```
OPENAI_API_KEY=your_openai_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
```

## Running the Application

```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Execute Workflow
```
POST /api/v1/workflow/execute
{
    "user_id": "user123",
    "session_id": "session456",
    "query_context": "Analyze user health data",
    "analysis_criteria": ["trends", "anomalies", "recommendations"],
    "tables": ["user_data"],
    "include_feedback": true
}
```

### Submit Feedback
```
POST /api/v1/feedback/submit
{
    "feedback_request_id": "request_id",
    "feedback": "The analysis looks good but needs more focus on X",
    "approved": true,
    "modifications": "Add more detail about Y"
}
```

### Query Memory
```
POST /api/v1/memory/query
{
    "user_id": "user123",
    "session_id": "session456",
    "memory_types": ["analysis", "context"],
    "limit": 10
}
```

### Get User History
```
GET /api/v1/memory/history/{user_id}?limit=5
```

### Health Check
```
GET /api/v1/health
```

## Workflow Process

1. **Data Fetching**: System fetches relevant data from Supabase
2. **Analysis**: Data is analyzed based on specified criteria
3. **Context Building**: Rich context is built from analysis results
4. **Markdown Generation**: Formatted report is generated
5. **Feedback Request**: Human feedback is requested (optional)
6. **Final Context**: Feedback is incorporated into final context
7. **Memory Storage**: All results are stored in Supabase

## Project Structure

```
agentic_ai_workflow/
├── agents/                 # Individual agent implementations
│   ├── data_fetcher/
│   ├── analysis/
│   ├── context_builder/
│   ├── memory/
│   ├── markdown_generator/
│   └── feedback/
├── api/                    # API endpoints
├── config/                 # Configuration
├── core/                   # Base classes
├── models/                 # Data models
├── orchestrator/          # Workflow orchestrator
├── utils/                 # Utilities
└── main.py                # Application entry point
```

## Development

This is an MVP implementation. For production use, consider:
- Implementing proper authentication
- Adding rate limiting
- Implementing async feedback handling
- Adding comprehensive error handling
- Setting up proper logging and monitoring
- Adding tests
- Implementing caching
- Optimizing agent prompts

## License

MIT
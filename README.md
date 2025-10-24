# FastAPI + Celery + Next.js Demo

A distributed background computation demo using FastAPI, Celery, Redis, and Next.js. The application counts prime numbers up to a given limit using parallel Celery workers.

## Features

- **FastAPI Backend**: RESTful API with async endpoints
- **Celery Workers**: Distributed prime counting tasks
- **Redis**: Message broker and result backend
- **Next.js Frontend**: Modern React interface with real-time progress tracking
- **Docker Compose**: Easy local deployment with scaling support
- **Input Validation**: Frontend input fields with number-only validation and range checking
- **Hot Reloading**: Automatic frontend updates during development

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   FastAPI   │    │   Redis     │
│  (Next.js)  │───▶│    API      │───▶│   Broker    │
│   Port 3000 │    │  Port 8000  │    │  Port 6379  │
└─────────────┘    └─────────────┘    └─────────────┘
                           │                   │
                           ▼                   ▼
                   ┌─────────────┐    ┌─────────────┐
                   │   Celery    │    │   Celery    │
                   │   Worker 1  │    │   Worker 2  │
                   └─────────────┘    └─────────────┘
                           │
                           ▼
                   ┌─────────────┐
                   │   Celery    │
                   │   Worker 3  │
                   └─────────────┘
```

## Quick Start

1. **Clone and navigate to the project**:
   ```bash
   git clone <repository-url>
   cd fastapi-celery-demo
   ```

2. **Start all services with Docker Compose**:
   ```bash
   docker compose up --build --scale worker=3
   ```

3. **Access the application**:
   - Frontend: http://localhost:3000
   - API Documentation: http://localhost:8000/docs
   - API Health Check: http://localhost:8000/health

## API Endpoints

### POST /api/count-primes
Submit a prime counting job.

**Request**:
```json
{
  "n": 200000,
  "chunks": 16
}
```

**Response** (202):
```json
{
  "job_id": "prime_job_1703123456_1234"
}
```

### GET /api/jobs/{job_id}
Get job status and results.

**Response** (200):
```json
{
  "state": "SUCCESS",
  "progress": {
    "completed": 16,
    "total": 16
  },
  "result": {
    "prime_count": 17984,
    "n": 200000,
    "duration_sec": 2.4
  }
}
```

## Example Usage

### Using curl

1. **Submit a job**:
   ```bash
   curl -X POST "http://localhost:8000/api/count-primes" \
        -H "Content-Type: application/json" \
        -d '{"n": 100000, "chunks": 8}'
   ```

2. **Check job status**:
   ```bash
   curl "http://localhost:8000/api/jobs/prime_job_1703123456_1234"
   ```

### Using the Frontend

1. Open http://localhost:3000
2. Enter the maximum number (n) and number of chunks
   - **n**: Range 10,000 to 10,000,000 (only numbers allowed)
   - **chunks**: Range 1 to 128 (only numbers allowed)
3. Click "Submit Job"
4. Watch the real-time progress and results

**Note**: The input fields only accept numeric values and will filter out any non-numeric characters automatically.

## Development

### Hot Reloading

The frontend is configured with hot reloading for development. Any changes to the frontend code will automatically be reflected in the browser without needing to restart the container.

### Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

### Local Development (without Docker)

1. **Start Redis**:
   ```bash
   docker run -d -p 6379:6379 redis:7-alpine
   ```

2. **Start FastAPI**:
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Start Celery Worker**:
   ```bash
   cd backend
   celery -A app.celery_app worker --loglevel=info --concurrency=2
   ```

4. **Start Next.js**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Configuration

### Environment Variables

- `REDIS_URL`: Redis connection URL (default: `redis://localhost:6379/0`)
- `CELERY_BROKER_URL`: Celery broker URL (default: `redis://localhost:6379/0`)
- `CELERY_RESULT_BACKEND`: Celery result backend URL (default: `redis://localhost:6379/0`)
- `NEXT_PUBLIC_API_BASE_URL`: Frontend API base URL (default: `http://localhost:8000`)

### Scaling Workers

To scale the number of Celery workers:

```bash
docker compose up --scale worker=5
```

This will start 5 worker instances for better parallel processing.

## Prime Counting Algorithm

The application uses a simple trial division algorithm to check for primes:

1. **Range Splitting**: The range [1, n] is divided into chunks
2. **Parallel Processing**: Each chunk is processed by a separate Celery worker
3. **Aggregation**: Results from all chunks are combined to get the total count

### Performance Notes

- **Chunk Size**: Smaller chunks provide better load balancing but increase overhead
- **Worker Count**: More workers improve parallelism but require more resources
- **Range Size**: Larger ranges take longer but provide better parallelization benefits

### Example Performance

For n=200,000 with 16 chunks:
- **Sequential**: ~2.4 seconds
- **Parallel (3 workers)**: ~0.8 seconds
- **Parallel (8 workers)**: ~0.3 seconds

## Troubleshooting

### Common Issues

1. **Redis Connection Error**:
   - Ensure Redis is running: `docker ps | grep redis`
   - Check Redis logs: `docker logs fastapi-celery-demo-redis-1`

2. **Celery Workers Not Processing**:
   - Check worker logs: `docker logs fastapi-celery-demo-worker-1`
   - Verify Redis connection in worker logs

3. **Frontend Not Loading**:
   - Check if API is accessible: `curl http://localhost:8000/health`
   - Verify CORS settings in FastAPI

### Logs

View logs for specific services:

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f api
docker compose logs -f worker
docker compose logs -f web
docker compose logs -f redis
```

## Project Structure

```
fastapi-celery-demo/
├── docker-compose.yml          # Docker Compose configuration
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI application
│   │   ├── celery_app.py      # Celery configuration
│   │   ├── tasks.py           # Celery tasks
│   │   └── prime_utils.py     # Prime counting utilities
│   ├── tests/                 # Unit tests
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile            # Backend Docker image
├── frontend/                  # Next.js frontend
│   ├── app/
│   │   ├── layout.tsx        # App layout
│   │   ├── page.tsx          # Main page component
│   │   └── globals.css       # Global styles
│   ├── package.json          # Node.js dependencies
│   ├── tsconfig.json         # TypeScript configuration
│   └── Dockerfile           # Frontend Docker image
└── README.md                 # This file
```

## License

MIT License - feel free to use this project for learning and development purposes.

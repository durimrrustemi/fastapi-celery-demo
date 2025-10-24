# FastAPI + Celery + Frontend + Docker Compose - Requirements Document

## Project Overview

**Goal**: Build a tiny demo app for distributed background computation. A FastAPI endpoint kicks off a Celery job split into parallel tasks, results can be polled by ID, and a simple frontend form submits jobs and displays progress/results. Everything runs locally via Docker Compose.

**Use Case**: Count primes up to N with distributed processing across multiple Celery workers.

## Functional Requirements

### Core Functionality
- **Prime Counting**: Count primes up to a given number N
- **Distributed Processing**: Split computation into parallel chunks across multiple Celery workers
- **Job Management**: Submit jobs and track progress via polling
- **Result Aggregation**: Combine results from parallel tasks

### API Contract

#### POST /api/count-primes
**Purpose**: Submit a prime counting job

**Request**:
```json
{
  "n": 200000,
  "chunks": 16
}
```

**Parameters**:
- `n`: int (≥ 10,000) - Maximum number to check for primes
- `chunks`: int (1..128) - Number of parallel subtasks

**Response** (202 Accepted):
```json
{
  "job_id": "<string>"
}
```

#### GET /api/jobs/{job_id}
**Purpose**: Get job status and results

**Response** (200 OK):
```json
{
  "state": "PENDING|STARTED|PROGRESS|SUCCESS|FAILURE",
  "progress": {
    "completed": 5,
    "total": 16
  },
  "result": {
    "prime_count": 17984,
    "n": 200000,
    "duration_sec": 2.4
  }
}
```

**Fields**:
- `state`: Current job state
- `progress`: Progress tracking (completed/total chunks)
- `result`: Final results (only present on SUCCESS)

### Frontend Requirements

#### Single Page Application
- **Form Inputs**:
  - `n`: Default 200,000
  - `chunks`: Default 16
- **Submit Process**:
  1. Submit form → POST /api/count-primes
  2. Display job_id
  3. Poll /api/jobs/{job_id} every 1 second
- **Display Elements**:
  - Job state
  - Progress bar
  - Final prime_count and duration

#### Configuration
- API base URL via environment variable: `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`

## Technical Requirements

### Backend Stack
- **Framework**: FastAPI (Python 3.11)
- **Task Queue**: Celery 5.x
- **Message Broker**: Redis 7
- **Language**: Python 3.11

### Frontend Stack
- **Framework**: Next.js (React)
- **Language**: TypeScript
- **Styling**: CSS/Modern UI

### Infrastructure
- **Orchestration**: Docker & Docker Compose
- **Containerization**: All services containerized

### Docker Compose Services

#### Required Services
1. **redis**: Redis server
   - Expose port: 6379
   - Purpose: Message broker and result backend

2. **api**: FastAPI application
   - Expose port: 8000
   - Purpose: REST API endpoints

3. **worker**: Celery worker(s)
   - Scale to ≥2 instances
   - Purpose: Background task processing

4. **web**: Next.js frontend
   - Expose port: 3000
   - Purpose: User interface

#### Startup Command
```bash
docker compose up --build --scale worker=3
```

## Non-Functional Requirements

### Performance
- **Scalability**: Support scaling workers via Docker Compose
- **Parallelism**: Distribute work across multiple Celery workers
- **Efficiency**: Optimize for distributed computation

### Reliability
- **Error Handling**: Proper error responses (400 for bad inputs)
- **Logging**: Clear logging for API and workers
- **Validation**: Input validation and error handling

### Security
- **CORS**: Allow http://localhost:3000 for frontend access
- **Input Validation**: Validate all input parameters

### Usability
- **Documentation**: OpenAPI documentation at http://localhost:8000/docs
- **User Experience**: Intuitive frontend interface with progress tracking

### Development
- **Testing**: Small unit test for prime checker
- **Code Quality**: Typed code where feasible
- **Hot Reloading**: Development-friendly setup

## Deliverables

### Repository Structure
```
fastapi-celery-demo/
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── FastAPI application
│   ├── Celery setup and tasks
│   ├── requirements.txt
│   ├── Dockerfile
│   └── tests/
├── frontend/
│   ├── Next.js application
│   ├── Dockerfile
│   └── package.json
└── README.md
```

### Documentation Requirements
- **README.md** with:
  - Setup & run instructions
  - Example curl commands
  - Progress calculation notes
  - Troubleshooting guide

## Acceptance Criteria

### Functional Acceptance
1. **Job Submission**: Submitting the form triggers a job and returns a job_id
2. **Parallel Processing**: Parallel Celery workers execute chunked work (verified by scaling workers)
3. **Progress Tracking**: Polling shows PENDING/STARTED/PROGRESS/SUCCESS states and progress counts
4. **Result Consistency**: Result is consistent for the same n value
5. **Local Deployment**: Entire stack runs locally via Docker Compose with no manual installs beyond Docker

### Technical Acceptance
1. **API Contract**: All endpoints follow the specified contract
2. **Error Handling**: Proper error responses and validation
3. **Documentation**: OpenAPI docs accessible and comprehensive
4. **Testing**: Unit tests pass and cover core functionality
5. **Scalability**: Workers can be scaled up/down via Docker Compose

### User Experience Acceptance
1. **Frontend Functionality**: Form submission and progress display work correctly
2. **Real-time Updates**: Progress updates in real-time via polling
3. **Error Display**: Clear error messages for invalid inputs
4. **Responsive Design**: Interface works on different screen sizes

## Implementation Notes

### Prime Counting Algorithm
- Use trial division or sieve algorithm
- Split range [1, N] into chunks
- Process chunks in parallel
- Aggregate results

### Progress Calculation
- Track completed chunks vs total chunks
- Update progress in real-time
- Handle edge cases (empty ranges, single chunk)

### Error Scenarios
- Invalid input ranges
- Worker failures
- Network timeouts
- Redis connection issues

## Success Metrics

- **Performance**: Demonstrate parallel processing benefits
- **Reliability**: Handle errors gracefully
- **Usability**: Intuitive user interface
- **Maintainability**: Clean, documented code
- **Scalability**: Easy worker scaling

---

*This requirements document serves as the definitive specification for the FastAPI + Celery + Frontend + Docker Compose demo application.*

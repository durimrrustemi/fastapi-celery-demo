"""
FastAPI application for prime counting with Celery
"""
import time
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app.celery_app import celery_app
from app.prime_utils import create_chunks
from app.tasks import count_primes_chunk, aggregate_prime_results


app = FastAPI(
    title="Prime Counter API",
    description="Distributed prime counting with Celery",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models
class CountPrimesRequest(BaseModel):
    n: int = Field(ge=10000, le=10000000, description="Maximum number to check for primes")
    chunks: int = Field(ge=1, le=128, description="Number of parallel chunks")


class JobResponse(BaseModel):
    job_id: str


class JobStatus(BaseModel):
    state: str
    progress: Optional[Dict[str, int]] = None
    result: Optional[Dict[str, Any]] = None


# In-memory storage for job tracking (in production, use Redis or database)
job_storage: Dict[str, Dict[str, Any]] = {}


@app.post("/api/count-primes", response_model=JobResponse, status_code=202)
async def count_primes(request: CountPrimesRequest):
    """
    Start a prime counting job.
    """
    try:
        # Create chunks
        chunk_ranges = create_chunks(request.n, request.chunks)
        
        # Start chunk tasks
        chunk_tasks = []
        for i, (start, end) in enumerate(chunk_ranges):
            task = count_primes_chunk.delay(start, end, i)
            chunk_tasks.append(task)
        
        # Create job ID (using timestamp + hash of parameters)
        job_id = f"prime_job_{int(time.time())}_{hash((request.n, request.chunks)) % 10000}"
        
        # Store job information
        job_storage[job_id] = {
            "n": request.n,
            "chunks": request.chunks,
            "chunk_tasks": chunk_tasks,
            "start_time": time.time(),
            "completed_chunks": 0,
            "total_chunks": len(chunk_tasks),
            "results": []
        }
        
        return JobResponse(job_id=job_id)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start job: {str(e)}")


@app.get("/api/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the status of a prime counting job.
    """
    if job_id not in job_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_info = job_storage[job_id]
    chunk_tasks = job_info["chunk_tasks"]
    
    # Check status of all chunk tasks
    completed_count = 0
    failed_count = 0
    results = []
    
    for task in chunk_tasks:
        task_state = task.state
        if task_state == "SUCCESS":
            completed_count += 1
            results.append(task.result)
        elif task_state == "FAILURE":
            failed_count += 1
    
    # Update job info
    job_info["completed_chunks"] = completed_count
    job_info["results"] = results
    
    # Determine overall job state
    total_chunks = job_info["total_chunks"]
    
    if failed_count > 0:
        state = "FAILURE"
        progress = {"completed": completed_count, "total": total_chunks}
        result = {"error": "Some chunks failed"}
    elif completed_count == total_chunks:
        state = "SUCCESS"
        progress = {"completed": completed_count, "total": total_chunks}
        
        # Calculate total primes and duration
        total_primes = sum(r["prime_count"] for r in results)
        duration = time.time() - job_info["start_time"]
        
        result = {
            "prime_count": total_primes,
            "n": job_info["n"],
            "duration_sec": round(duration, 2)
        }
    elif completed_count > 0:
        state = "PROGRESS"
        progress = {"completed": completed_count, "total": total_chunks}
        result = None
    else:
        state = "PENDING"
        progress = {"completed": completed_count, "total": total_chunks}
        result = None
    
    return JobStatus(state=state, progress=progress, result=result)


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

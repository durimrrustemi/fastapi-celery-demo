"""
Celery tasks for prime counting
"""
import time
from typing import Dict, Any
from celery import current_task
from app.celery_app import celery_app
from app.prime_utils import count_primes_in_range


@celery_app.task(bind=True)
def count_primes_chunk(self, start: int, end: int, chunk_id: int) -> Dict[str, Any]:
    """
    Count primes in a specific chunk.
    
    Args:
        start: Start of range (inclusive)
        end: End of range (exclusive)
        chunk_id: ID of this chunk
        
    Returns:
        Dictionary with chunk results
    """
    try:
        # Update task state to indicate progress
        self.update_state(
            state="PROGRESS",
            meta={
                "chunk_id": chunk_id,
                "start": start,
                "end": end,
                "status": "counting_primes"
            }
        )
        
        # Count primes in this chunk
        prime_count = count_primes_in_range(start, end)
        
        return {
            "chunk_id": chunk_id,
            "start": start,
            "end": end,
            "prime_count": prime_count,
            "status": "completed"
        }
        
    except Exception as exc:
        # Update task state to indicate failure
        self.update_state(
            state="FAILURE",
            meta={
                "chunk_id": chunk_id,
                "error": str(exc),
                "status": "failed"
            }
        )
        raise exc


@celery_app.task(bind=True)
def aggregate_prime_results(self, job_id: str, chunk_results: list) -> Dict[str, Any]:
    """
    Aggregate results from all chunks.
    
    Args:
        job_id: Job ID for tracking
        chunk_results: List of chunk results
        
    Returns:
        Aggregated results
    """
    try:
        total_primes = sum(result["prime_count"] for result in chunk_results)
        
        return {
            "job_id": job_id,
            "total_primes": total_primes,
            "chunk_count": len(chunk_results),
            "chunks": chunk_results,
            "status": "completed"
        }
        
    except Exception as exc:
        self.update_state(
            state="FAILURE",
            meta={
                "job_id": job_id,
                "error": str(exc),
                "status": "failed"
            }
        )
        raise exc

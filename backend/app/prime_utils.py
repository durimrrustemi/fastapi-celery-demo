"""
Prime counting utilities
"""
import math
from typing import List


def is_prime(n: int) -> bool:
    """
    Check if a number is prime.
    
    Args:
        n: Number to check
        
    Returns:
        True if prime, False otherwise
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True


def count_primes_in_range(start: int, end: int) -> int:
    """
    Count primes in a given range [start, end).
    
    Args:
        start: Start of range (inclusive)
        end: End of range (exclusive)
        
    Returns:
        Number of primes in the range
    """
    count = 0
    for num in range(start, end):
        if is_prime(num):
            count += 1
    return count


def create_chunks(n: int, chunks: int) -> List[tuple]:
    """
    Split range [1, n] into chunks.
    
    Args:
        n: Maximum number
        chunks: Number of chunks to create
        
    Returns:
        List of (start, end) tuples for each chunk
    """
    chunk_size = n // chunks
    remainder = n % chunks
    
    chunk_ranges = []
    current = 1
    
    for i in range(chunks):
        if i < remainder:
            # Distribute remainder among first chunks
            end = current + chunk_size + 1
        else:
            end = current + chunk_size
            
        chunk_ranges.append((current, end))
        current = end
    
    return chunk_ranges

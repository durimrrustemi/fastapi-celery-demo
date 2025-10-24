"""
Unit tests for prime counting utilities
"""
import pytest
from app.prime_utils import is_prime, count_primes_in_range, create_chunks


class TestIsPrime:
    """Test cases for is_prime function"""
    
    def test_is_prime_small_numbers(self):
        """Test prime detection for small numbers"""
        assert is_prime(2) == True
        assert is_prime(3) == True
        assert is_prime(5) == True
        assert is_prime(7) == True
        assert is_prime(11) == True
        assert is_prime(13) == True
        
    def test_is_prime_non_prime_numbers(self):
        """Test prime detection for non-prime numbers"""
        assert is_prime(1) == False
        assert is_prime(4) == False
        assert is_prime(6) == False
        assert is_prime(8) == False
        assert is_prime(9) == False
        assert is_prime(10) == False
        assert is_prime(12) == False
        
    def test_is_prime_even_numbers(self):
        """Test prime detection for even numbers"""
        assert is_prime(2) == True  # Only even prime
        assert is_prime(4) == False
        assert is_prime(6) == False
        assert is_prime(8) == False
        assert is_prime(10) == False
        
    def test_is_prime_large_numbers(self):
        """Test prime detection for larger numbers"""
        assert is_prime(97) == True
        assert is_prime(101) == True
        assert is_prime(103) == True
        assert is_prime(107) == True
        assert is_prime(109) == True
        assert is_prime(113) == True


class TestCountPrimesInRange:
    """Test cases for count_primes_in_range function"""
    
    def test_count_primes_small_range(self):
        """Test prime counting in small ranges"""
        assert count_primes_in_range(1, 10) == 4  # 2, 3, 5, 7
        assert count_primes_in_range(1, 20) == 8  # 2, 3, 5, 7, 11, 13, 17, 19
        assert count_primes_in_range(10, 20) == 4  # 11, 13, 17, 19
        
    def test_count_primes_empty_range(self):
        """Test prime counting in empty ranges"""
        assert count_primes_in_range(10, 10) == 0
        assert count_primes_in_range(5, 3) == 0
        
    def test_count_primes_single_number(self):
        """Test prime counting for single numbers"""
        assert count_primes_in_range(2, 3) == 1  # Only 2
        assert count_primes_in_range(4, 5) == 0  # No primes


class TestCreateChunks:
    """Test cases for create_chunks function"""
    
    def test_create_chunks_exact_division(self):
        """Test chunk creation when n is exactly divisible by chunks"""
        chunks = create_chunks(100, 4)
        expected = [(1, 26), (26, 51), (51, 76), (76, 101)]
        assert chunks == expected
        
    def test_create_chunks_with_remainder(self):
        """Test chunk creation when n has remainder"""
        chunks = create_chunks(100, 3)
        expected = [(1, 34), (34, 67), (67, 101)]
        assert chunks == expected
        
    def test_create_chunks_single_chunk(self):
        """Test chunk creation with single chunk"""
        chunks = create_chunks(100, 1)
        expected = [(1, 101)]
        assert chunks == expected
        
    def test_create_chunks_more_chunks_than_numbers(self):
        """Test chunk creation when chunks > n"""
        chunks = create_chunks(5, 10)
        assert len(chunks) == 10
        # Each chunk should have at most 1 number
        for start, end in chunks:
            assert end - start <= 1
            
    def test_create_chunks_cover_all_numbers(self):
        """Test that chunks cover all numbers from 1 to n"""
        n = 1000
        chunks = create_chunks(n, 17)
        
        # Check that all chunks together cover 1 to n
        covered = set()
        for start, end in chunks:
            for num in range(start, end):
                covered.add(num)
                
        expected = set(range(1, n + 1))
        assert covered == expected
        
    def test_create_chunks_no_overlap(self):
        """Test that chunks don't overlap"""
        chunks = create_chunks(100, 5)
        for i in range(len(chunks) - 1):
            assert chunks[i][1] == chunks[i + 1][0]


if __name__ == "__main__":
    pytest.main([__file__])

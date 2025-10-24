'use client'

import { useState, useEffect } from 'react'

interface JobResponse {
  job_id: string
}

interface JobStatus {
  state: 'PENDING' | 'STARTED' | 'PROGRESS' | 'SUCCESS' | 'FAILURE'
  progress?: {
    completed: number
    total: number
  }
  result?: {
    prime_count: number
    n: number
    duration_sec: number
  }
}

export default function Home() {
  const [n, setN] = useState(200000)
  const [chunks, setChunks] = useState(16)
  const [jobId, setJobId] = useState<string | null>(null)
  const [jobStatus, setJobStatus] = useState<JobStatus | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

  const submitJob = async () => {
    setLoading(true)
    setError(null)
    setJobStatus(null)

    // Client-side validation before submitting
    if (n < 10000 || n > 10000000) {
      setError(`Maximum Number (n) must be between 10,000 and 10,000,000. You entered: ${n}`)
      setLoading(false)
      return
    }
    
    if (chunks < 1 || chunks > 128) {
      setError(`Number of Chunks must be between 1 and 128. You entered: ${chunks}`)
      setLoading(false)
      return
    }

    try {
      const response = await fetch(`${apiBaseUrl}/api/count-primes`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ n, chunks }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        
        // Handle validation errors from FastAPI
        if (errorData.detail && Array.isArray(errorData.detail)) {
          // Format validation errors nicely
          const validationErrors = errorData.detail.map((err: any) => {
            const field = err.loc ? err.loc[err.loc.length - 1] : 'field'
            const message = err.msg || 'Invalid value'
            return `${field}: ${message}`
          }).join(', ')
          throw new Error(`Validation Error: ${validationErrors}`)
        }
        
        // Handle single error message
        if (typeof errorData.detail === 'string') {
          throw new Error(errorData.detail)
        }
        
        // Fallback
        throw new Error('Failed to submit job')
      }

      const data: JobResponse = await response.json()
      setJobId(data.job_id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const pollJobStatus = async (jobId: string) => {
    try {
      const response = await fetch(`${apiBaseUrl}/api/jobs/${jobId}`)
      if (!response.ok) {
        throw new Error('Failed to fetch job status')
      }
      const status: JobStatus = await response.json()
      setJobStatus(status)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to poll job status')
    }
  }

  useEffect(() => {
    if (jobId && jobStatus?.state !== 'SUCCESS' && jobStatus?.state !== 'FAILURE') {
      const interval = setInterval(() => {
        pollJobStatus(jobId)
      }, 1000)

      return () => clearInterval(interval)
    }
  }, [jobId, jobStatus?.state])

  const getProgressPercentage = () => {
    if (!jobStatus?.progress) return 0
    return (jobStatus.progress.completed / jobStatus.progress.total) * 100
  }

  const getStatusColor = (state: string) => {
    switch (state) {
      case 'PENDING':
        return 'pending'
      case 'STARTED':
      case 'PROGRESS':
        return 'progress'
      case 'SUCCESS':
        return 'success'
      case 'FAILURE':
        return 'failure'
      default:
        return 'pending'
    }
  }

  return (
    <div className="container">
      <h1>Prime Counter Demo</h1>
      <p>Distributed prime counting with FastAPI and Celery</p>

      <div className="card">
        <h2>Submit Job</h2>
        <div className="form-group">
          <label htmlFor="n">Maximum Number (n):</label>
          <input
            id="n"
            type="text"
            defaultValue="200000"
            onChange={(e) => {
              // No validation during typing - just update the value
              const value = e.target.value;
              setN(parseInt(value) || 0);
            }}
            placeholder="10000 - 10000000"
          />
          <small style={{ color: '#666', fontSize: '0.9em' }}>
            Range: 10,000 to 10,000,000
          </small>
        </div>
        <div className="form-group">
          <label htmlFor="chunks">Number of Chunks:</label>
          <input
            id="chunks"
            type="text"
            defaultValue="16"
            onChange={(e) => {
              // No validation during typing - just update the value
              const value = e.target.value;
              setChunks(parseInt(value) || 0);
            }}
            placeholder="1 - 128"
          />
          <small style={{ color: '#666', fontSize: '0.9em' }}>
            Range: 1 to 128 (more chunks = more parallel processing)
          </small>
        </div>
        <button onClick={submitJob} disabled={loading}>
          {loading ? 'Submitting...' : 'Submit Job'}
        </button>
      </div>

      {error && (
        <div className="card" style={{ backgroundColor: '#fee2e2', color: '#991b1b' }}>
          <h3>Error</h3>
          <p>{error}</p>
        </div>
      )}

      {jobId && (
        <div className="card">
          <h2>Job Status</h2>
          <p><strong>Job ID:</strong> {jobId}</p>
          
          {jobStatus && (
            <>
              <div className={`status ${getStatusColor(jobStatus.state)}`}>
                Status: {jobStatus.state}
              </div>

              {jobStatus.progress && (
                <div>
                  <p>Progress: {jobStatus.progress.completed} / {jobStatus.progress.total} chunks completed</p>
                  <div className="progress-bar">
                    <div 
                      className="progress-fill" 
                      style={{ width: `${getProgressPercentage()}%` }}
                    />
                  </div>
                </div>
              )}

              {jobStatus.result && (
                <div className="result">
                  <h3>Results</h3>
                  <p><strong>Total Primes Found:</strong> {jobStatus.result.prime_count.toLocaleString()}</p>
                  <p><strong>Range:</strong> 1 to {jobStatus.result.n.toLocaleString()}</p>
                  <p><strong>Duration:</strong> {jobStatus.result.duration_sec} seconds</p>
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}

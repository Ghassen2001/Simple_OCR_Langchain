import { useState, useRef, useCallback } from 'react'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000'

/* ───────────────────────── Home Page ───────────────────────── */
function HomePage({ onGetStarted }) {
  return (
    <section className="home">
      <div className="hero">
        <h1>OCR Transcripts → JSON</h1>
        <p className="hero-tagline">
          Instantly extract structured data from French student transcripts
          using OCR and AI.
        </p>
        <button className="btn btn-primary btn-large" onClick={onGetStarted}>
          Get Started →
        </button>
      </div>

      <div className="features">
        <div className="feature-card">
          <span className="feature-icon">📄</span>
          <h3>Multi-format Upload</h3>
          <p>
            Upload transcripts as <strong>PDF, JPG, JPEG, or PNG</strong>.
            Drag &amp; drop multiple files at once.
          </p>
        </div>
        <div className="feature-card">
          <span className="feature-icon">🔍</span>
          <h3>EasyOCR Text Extraction</h3>
          <p>
            Each document is processed with <strong>EasyOCR</strong> (French +
            English) to extract raw text — no native PDF text required.
          </p>
        </div>
        <div className="feature-card">
          <span className="feature-icon">🤖</span>
          <h3>Groq LLM Analysis</h3>
          <p>
            The OCR text is sent to <strong>Groq's LLaMA 3.3 70B</strong> via
            LangChain to intelligently parse transcript fields.
          </p>
        </div>
        <div className="feature-card">
          <span className="feature-icon">📋</span>
          <h3>Structured JSON Output</h3>
          <p>
            Get a clean JSON object per transcript with: student name, academic
            year, ECTS credits, general average, and school year.
          </p>
        </div>
      </div>

      <div className="how-it-works">
        <h2>How It Works</h2>
        <div className="steps">
          <div className="step">
            <div className="step-number">1</div>
            <h4>Upload</h4>
            <p>Drag &amp; drop or select your transcript files (PDF / images).</p>
          </div>
          <div className="step-arrow">→</div>
          <div className="step">
            <div className="step-number">2</div>
            <h4>OCR</h4>
            <p>EasyOCR extracts all visible text from every page.</p>
          </div>
          <div className="step-arrow">→</div>
          <div className="step">
            <div className="step-number">3</div>
            <h4>AI Extraction</h4>
            <p>Groq LLM parses the text into structured fields via Pydantic.</p>
          </div>
          <div className="step-arrow">→</div>
          <div className="step">
            <div className="step-number">4</div>
            <h4>Download</h4>
            <p>Review results and download the combined JSON file.</p>
          </div>
        </div>
      </div>

      <div className="output-preview">
        <h2>Example Output</h2>
        <pre>{JSON.stringify({
          student_name: "Jean Dupont",
          academic_year_label: "3ème licence",
          ects_credits: 60,
          general_average: 14.25,
          school_year: "2024-2025"
        }, null, 2)}</pre>
      </div>

      <div className="tech-stack">
        <h2>Tech Stack</h2>
        <div className="tech-badges">
          <span className="badge">Flask</span>
          <span className="badge">React</span>
          <span className="badge">EasyOCR</span>
          <span className="badge">LangChain</span>
          <span className="badge">Groq LLM</span>
          <span className="badge">Pydantic</span>
        </div>
      </div>
    </section>
  )
}

/* ───────────────────────── Pipeline Page ───────────────────────── */
function PipelinePage() {
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState([])
  const [errors, setErrors] = useState([])
  const [dragOver, setDragOver] = useState(false)
  const fileInputRef = useRef(null)

  const addFiles = useCallback((newFiles) => {
    const allowed = ['pdf', 'jpg', 'jpeg', 'png']
    const filtered = Array.from(newFiles).filter((f) => {
      const ext = f.name.split('.').pop().toLowerCase()
      return allowed.includes(ext)
    })
    setFiles((prev) => [...prev, ...filtered])
  }, [])

  const removeFile = (index) => {
    setFiles((prev) => prev.filter((_, i) => i !== index))
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    if (e.dataTransfer.files.length) {
      addFiles(e.dataTransfer.files)
    }
  }

  const handleProcess = async () => {
    if (!files.length) return
    setLoading(true)
    setResults([])
    setErrors([])

    const formData = new FormData()
    files.forEach((f) => formData.append('files', f))

    try {
      const res = await axios.post(`${API_BASE}/api/process`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResults(res.data.results || [])
      setErrors(res.data.errors || [])
    } catch (err) {
      const msg = err.response?.data?.error || err.message
      setErrors([{ file: 'Request', error: msg }])
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    const jsonDocs = results.map((r) => r.data)
    const blob = new Blob(
      [JSON.stringify(jsonDocs, null, 2)],
      { type: 'application/json' }
    )
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'releves_notes.json'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="page">
      <h2>OCR + LLM Pipeline</h2>
      <p className="subtitle">
        Upload French student transcripts (PDF / JPG / PNG), extract structured
        data with OCR + Groq LLM.
      </p>

      {/* Upload zone */}
      <div
        className={`upload-area ${dragOver ? 'drag-over' : ''}`}
        onDragOver={(e) => {
          e.preventDefault()
          setDragOver(true)
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <label className="upload-label">📄 Click or drag files here</label>
        <p>PDF, JPG, JPEG, PNG — multiple files accepted</p>
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={(e) => addFiles(e.target.files)}
        />
      </div>

      {/* Selected files */}
      {files.length > 0 && (
        <div className="file-list">
          {files.map((f, i) => (
            <span className="file-chip" key={`${f.name}-${i}`}>
              {f.name}
              <button onClick={(e) => { e.stopPropagation(); removeFile(i) }}>
                ×
              </button>
            </span>
          ))}
        </div>
      )}

      {/* Run button */}
      <button
        className="btn btn-primary"
        disabled={!files.length || loading}
        onClick={handleProcess}
      >
        {loading ? (
          <>
            <span className="spinner" /> Processing…
          </>
        ) : (
          'Run OCR + LLM Pipeline'
        )}
      </button>

      {/* Errors */}
      {errors.length > 0 && (
        <div className="errors">
          {errors.map((e, i) => (
            <div className="error-card" key={i}>
              <strong>{e.file}:</strong> {e.error}
            </div>
          ))}
        </div>
      )}

      {/* Results */}
      {results.length > 0 && (
        <div className="results">
          <h2>Results</h2>
          {results.map((r, i) => (
            <ResultCard key={i} result={r} />
          ))}

          <button className="btn btn-download" onClick={handleDownload}>
            ⬇ Download All as JSON
          </button>

          <div className="result-card" style={{ marginTop: '1.25rem' }}>
            <h3>All Results (combined JSON)</h3>
            <pre>{JSON.stringify(results.map((r) => r.data), null, 2)}</pre>
          </div>
        </div>
      )}
    </div>
  )
}

/* ───────────────────────── Result Card ───────────────────────── */
function ResultCard({ result }) {
  const [showOcr, setShowOcr] = useState(false)

  return (
    <div className="result-card">
      <h3>📄 {result.file}</h3>

      <div className="section-label">Extracted Data</div>
      <pre>{JSON.stringify(result.data, null, 2)}</pre>

      <button className="toggle-btn" onClick={() => setShowOcr(!showOcr)}>
        {showOcr ? 'Hide OCR text ▲' : 'Show OCR text ▼'}
      </button>
      {showOcr && (
        <>
          <div className="section-label">OCR Text (preview)</div>
          <pre className="ocr-text">{result.ocr_text}</pre>
        </>
      )}
    </div>
  )
}

/* ───────────────────────── Main App ───────────────────────── */
function App() {
  const [page, setPage] = useState('home') // 'home' | 'pipeline'

  return (
    <div className="app">
      <nav className="navbar">
        <span className="nav-brand" onClick={() => setPage('home')}>
          🎓 OCR Transcripts
        </span>
        <div className="nav-links">
          <button
            className={`nav-link ${page === 'home' ? 'active' : ''}`}
            onClick={() => setPage('home')}
          >
            Home
          </button>
          <button
            className={`nav-link ${page === 'pipeline' ? 'active' : ''}`}
            onClick={() => setPage('pipeline')}
          >
            Pipeline
          </button>
        </div>
      </nav>

      <main className="main-content">
        {page === 'home' ? (
          <HomePage onGetStarted={() => setPage('pipeline')} />
        ) : (
          <PipelinePage />
        )}
      </main>
    </div>
  )
}

export default App

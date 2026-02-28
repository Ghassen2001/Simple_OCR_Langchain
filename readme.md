# 🎓 OCR Transcripts → JSON

A full-stack **Flask + React** application that extracts structured data from French student transcripts (*relevés de notes*) using **OCR** and **AI**.

Upload a PDF or image of a transcript, and the app returns a clean JSON object with the student's name, academic year, ECTS credits, general average, and school year — all extracted automatically.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Reference](#api-reference)
- [Frontend Pages](#frontend-pages)
- [Data Model](#data-model)
- [Pipeline Details](#pipeline-details)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features

- **Multi-format upload** — supports PDF, JPG, JPEG, and PNG files
- **Batch processing** — upload and process multiple transcripts in one go
- **Drag & drop** — intuitive drag-and-drop file upload interface
- **OCR via EasyOCR** — text extraction from scanned documents (French + English)
- **AI-powered parsing** — Groq LLaMA 3.3 70B via LangChain extracts structured fields
- **Pydantic validation** — output is strictly validated against a defined schema
- **Downloadable results** — export all extracted data as a single JSON file
- **Responsive UI** — clean, modern React frontend with home page and pipeline page

---

## Architecture

```
┌─────────────────┐        HTTP (REST)        ┌─────────────────────┐
│                 │  ──── POST /api/process ──→│                     │
│  React Frontend │                            │   Flask Backend     │
│  (Vite, :3000)  │  ←── JSON response ──────  │   (:5000)           │
│                 │                            │                     │
└─────────────────┘                            └────────┬────────────┘
                                                        │
                                               ┌────────▼────────────┐
                                               │   Processing Flow   │
                                               │                     │
                                               │  1. File received   │
                                               │  2. EasyOCR → text  │
                                               │  3. LangChain +     │
                                               │     Groq LLM →      │
                                               │     structured data │
                                               │  4. Pydantic        │
                                               │     validation      │
                                               │  5. JSON response   │
                                               └─────────────────────┘
```

The frontend communicates with the backend through a REST API. The backend handles all heavy processing: OCR, LLM inference, and data validation.

---

## Project Structure

```
Simple_OCR_Langchain/
│
├── backend/
│   ├── app.py                  # Flask API server (routes, OCR, LLM chain)
│   └── requirements.txt        # Python dependencies
│
├── frontend/
│   ├── public/                  # Static assets (if any)
│   ├── src/
│   │   ├── App.jsx             # Main React app (HomePage, PipelinePage, navigation)
│   │   ├── main.jsx            # React entry point (renders <App />)
│   │   └── index.css           # All styles (layout, components, home page)
│   ├── index.html              # HTML shell
│   ├── vite.config.js          # Vite config (port, proxy)
│   └── package.json            # Node.js dependencies & scripts
│
└── readme.md                   # This file
```

---

## Tech Stack

### Backend

| Technology        | Role                                                 |
|-------------------|------------------------------------------------------|
| **Flask**         | Lightweight Python web framework for the REST API    |
| **Flask-CORS**    | Handles Cross-Origin Resource Sharing for dev        |
| **EasyOCR**       | OCR engine — extracts text from images (FR + EN)     |
| **pdf2image**     | Converts PDF pages to PIL images for OCR             |
| **LangChain**     | Orchestrates the LLM prompt → parse → validate flow  |
| **Groq**          | Ultra-fast LLM inference (LLaMA 3.3 70B)            |
| **Pydantic**      | Schema definition and output validation              |
| **Pillow**        | Image handling (open, convert)                       |
| **NumPy**         | Array conversion for EasyOCR input                   |

### Frontend

| Technology          | Role                                         |
|---------------------|----------------------------------------------|
| **React 18**        | Component-based UI framework                 |
| **Vite 6**          | Fast dev server with HMR and build tool      |
| **Axios**           | HTTP client for API calls                    |

---

## Prerequisites

### 1. Python 3.9+

Verify with:

```bash
python --version
```

### 2. Node.js 18+

Verify with:

```bash
node --version
npm --version
```

### 3. Poppler (required by `pdf2image`)

Poppler is a system-level dependency that converts PDF pages to images.

| OS             | Install Command                                                                 |
|----------------|---------------------------------------------------------------------------------|
| Ubuntu/Debian  | `sudo apt-get install poppler-utils`                                            |
| macOS          | `brew install poppler`                                                          |
| Windows        | Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases), extract, and add the `bin/` folder to your system PATH |

### 4. Groq API Key

Sign up at [console.groq.com](https://console.groq.com) and create an API key.

---

## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
```

**Dependencies installed:**

- `flask` + `flask-cors` — web server
- `pydantic` — data validation
- `langchain-core` + `langchain-groq` — LLM orchestration
- `pdf2image` — PDF → image conversion
- `easyocr` — OCR engine
- `numpy` + `pillow` — image processing

> **Note:** The first run will download EasyOCR model files (~100 MB). This is cached for subsequent runs.

### Frontend

```bash
cd frontend
npm install
```

---

## Configuration

### Environment Variables

| Variable         | Required | Default                  | Description                              |
|------------------|----------|--------------------------|------------------------------------------|
| `GROQ_API_KEY`   | **Yes**  | —                        | Your Groq API key for LLM access         |
| `PORT`           | No       | `5000`                   | Flask server port                        |
| `VITE_API_URL`   | No       | `http://localhost:5000`  | Backend URL (set in frontend `.env`)     |

### Setting the Groq API Key

**Linux / macOS:**

```bash
export GROQ_API_KEY="gsk_your_key_here"
```

**Windows (PowerShell):**

```powershell
$env:GROQ_API_KEY="gsk_your_key_here"
```

**Windows (CMD):**

```cmd
set GROQ_API_KEY=gsk_your_key_here
```

You can also create a `.env` file in the `backend/` directory (requires `python-dotenv`), but the current setup reads directly from `os.environ`.

---

## Running the Application

You need **two terminals** — one for the backend, one for the frontend.

### Terminal 1 — Backend

```bash
cd backend
python app.py
```

Output:

```
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

### Terminal 2 — Frontend

```bash
cd frontend
npm run dev
```

Output:

```
  VITE v6.x.x  ready in 500 ms
  ➜  Local:   http://localhost:3000/
```

### Open the App

Navigate to **http://localhost:3000** in your browser.

---

## API Reference

### `GET /api/health`

Health check endpoint.

**Response** `200 OK`:

```json
{
  "status": "ok"
}
```

---

### `POST /api/process`

Process one or more transcript files through the OCR + LLM pipeline.

**Content-Type:** `multipart/form-data`

**Form field:** `files` (one or more files)

**Accepted file types:** `.pdf`, `.jpg`, `.jpeg`, `.png`

#### Request Example (cURL)

```bash
curl -X POST http://localhost:5000/api/process \
  -F "files=@transcript1.pdf" \
  -F "files=@transcript2.jpg"
```

#### Request Example (PowerShell)

```powershell
$form = @{
    files = Get-Item ".\transcript.pdf"
}
Invoke-RestMethod -Uri http://localhost:5000/api/process -Method Post -Form $form
```

#### Success Response `200 OK`

```json
{
  "results": [
    {
      "file": "transcript1.pdf",
      "ocr_text": "Université de ... (first 8000 chars of OCR text)",
      "data": {
        "student_name": "Jean Dupont",
        "academic_year_label": "3ème licence",
        "ects_credits": 60,
        "general_average": 14.25,
        "school_year": "2024-2025"
      }
    }
  ],
  "errors": []
}
```

#### Error Cases

| Scenario                  | HTTP Code | Response                                                    |
|---------------------------|-----------|-------------------------------------------------------------|
| No files provided         | 400       | `{"error": "No files provided. Use the 'files' form field."}` |
| Unsupported file type     | 200       | Error entry in `errors` array                               |
| OCR returns empty text    | 200       | Error entry in `errors` array                               |
| LLM extraction failure    | 200       | Error entry in `errors` array with exception message        |

**Error entry format:**

```json
{
  "file": "document.docx",
  "error": "Unsupported file type. Allowed: pdf, jpg, jpeg, png"
}
```

---

## Frontend Pages

### Home Page (`/`)

An informational landing page that explains the application:

- **Hero section** — title, tagline, and "Get Started" call-to-action
- **Feature cards** — 4 cards explaining multi-format upload, EasyOCR, Groq LLM, and JSON output
- **How It Works** — 4-step visual pipeline: Upload → OCR → AI Extraction → Download
- **Example Output** — preview of the JSON structure returned
- **Tech Stack** — badges showing all technologies used

### Pipeline Page

The main processing interface:

- **Upload zone** — drag & drop or click to select files (PDF/JPG/JPEG/PNG)
- **File list** — shows selected files as removable chips
- **Process button** — triggers the OCR + LLM pipeline via the API
- **Loading indicator** — spinner while processing
- **Results** — per-file cards showing extracted JSON data
- **OCR preview** — expandable section showing raw OCR text per file
- **Combined JSON** — all results merged into a single JSON view
- **Download button** — exports `releves_notes.json`

---

## Data Model

The `TranscriptInfo` Pydantic model defines the output schema:

| Field                  | Type    | Constraints     | Description                                          |
|------------------------|---------|-----------------|------------------------------------------------------|
| `student_name`         | `str`   | required        | Full student name as shown on the transcript         |
| `academic_year_label`  | `str`   | required        | Academic year label (e.g., "3ème licence")            |
| `ects_credits`         | `int`   | 0–60            | Total validated ECTS credits (max 60)                |
| `general_average`      | `float` | 0.0–20.0        | General average score out of 20                      |
| `school_year`          | `str`   | required        | School year in "YYYY-YYYY" format (e.g., "2024-2025")|

### Example Output

```json
{
  "student_name": "Marie Martin",
  "academic_year_label": "1ère année préparatoire",
  "ects_credits": 54,
  "general_average": 13.75,
  "school_year": "2023-2024"
}
```

---

## Pipeline Details

### Step 1 — File Upload

The React frontend accepts files via drag-and-drop or file picker. Files are sent as `multipart/form-data` to `POST /api/process`.

### Step 2 — OCR (EasyOCR)

- **PDF files**: Converted page-by-page to images using `pdf2image` (via Poppler), then each page is processed by EasyOCR.
- **Image files**: Opened with Pillow, converted to RGB, then processed by EasyOCR.
- **Languages**: French (`fr`) and English (`en`).
- **GPU**: Disabled by default (`gpu=False`). Set to `True` in `get_easyocr_reader()` if you have a CUDA-compatible GPU.

The EasyOCR reader is lazily initialized as a **singleton** to avoid reloading models on every request.

### Step 3 — LLM Extraction (LangChain + Groq)

The OCR text is injected into a **LangChain prompt template** with:

- A **system prompt** in French that instructs the LLM to extract specific fields
- **Pydantic format instructions** auto-generated from the `TranscriptInfo` schema
- The **OCR text** as user input

The chain: `ChatPromptTemplate → ChatGroq (LLaMA 3.3 70B) → PydanticOutputParser`

The LLM is configured with:
- `temperature=0` for deterministic output
- `max_retries=2` for resilience

The chain is also **lazily initialized as a singleton**.

### Step 4 — Validation & Response

The LLM output is parsed and validated by Pydantic. If validation succeeds, the data is returned as JSON. If parsing fails, an error is returned for that specific file without affecting others.

---

## Environment Variables

Create a `.env` file or set in your shell before running:

```bash
# Required
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx

# Optional
PORT=5000                           # Flask port (default: 5000)
VITE_API_URL=http://localhost:5000  # Backend URL for frontend (default: http://localhost:5000)
```

---

## Troubleshooting

### "GROQ_API_KEY not set"

Make sure the environment variable is set in the **same terminal** where you run `python app.py`:

```powershell
$env:GROQ_API_KEY="gsk_your_key_here"
python app.py
```

### OCR returns empty text

- Ensure the image/PDF is **not blank** and contains readable text.
- Check that **Poppler** is installed and on PATH (for PDFs).
- Try a higher-resolution scan.

### 404 error on `/api/process`

- Make sure the **Flask backend is running** on port 5000.
- If accessing via the React app, ensure you're visiting `http://localhost:3000` (not 5000).
- The frontend calls `http://localhost:5000` directly via the `API_BASE` constant.

### CORS errors

The backend has `flask-cors` enabled (`CORS(app)`), which allows all origins in development. If you see CORS issues, verify the backend is actually running.

### EasyOCR model download hangs

The first run downloads ~100 MB of model files. Ensure you have a stable internet connection. Models are cached in `~/.EasyOCR/`.

### Frontend not hot-reloading

Make sure you're running `npm run dev` (not `npm run build`). Vite HMR requires the dev server.

### PDF processing is slow

PDF → image conversion + OCR is CPU-intensive. Estimated: ~5–15s per page. To speed up:
- Enable GPU: change `gpu=False` to `gpu=True` in `get_easyocr_reader()`
- Use smaller/lower-DPI PDFs

---

## Scripts Reference

### Backend

| Command              | Description                          |
|----------------------|--------------------------------------|
| `python app.py`      | Start Flask dev server (port 5000)   |

### Frontend

| Command              | Description                              |
|----------------------|------------------------------------------|
| `npm run dev`        | Start Vite dev server (port 3000)        |
| `npm run build`      | Build production bundle to `dist/`       |
| `npm run preview`    | Preview production build locally         |

---

## License

This project is provided as-is for educational and personal use.

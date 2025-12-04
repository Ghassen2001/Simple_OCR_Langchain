# OCR Relevés de Notes → JSON

Small Streamlit app to extract structured data from **French transcripts** (*relevés de notes*) using:

- **EasyOCR** (PDF + JPG/JPEG/PNG)
- **Groq LLM** via LangChain
- **Pydantic** (simple types: `str`, `int`, `float`)

Output: **list of JSON objects**, one per transcript.

---

## Install

```bash
pip install \
  streamlit \
  pydantic \
  langchain-core \
  langchain-groq \
  pdf2image \
  easyocr \
  numpy \
  pillow
```

System dep for `pdf2image`:

- Ubuntu/Debian: `sudo apt-get install poppler-utils`
- macOS: `brew install poppler`

Set your Groq key:

```bash
export GROQ_API_KEY="your_groq_api_key_here"
```

(Use `$env:GROQ_API_KEY="..."` on Windows/PowerShell.)

---

## Run

```bash
streamlit run app.py
```

Open the URL (usually `http://localhost:8501`).

---

## Usage

1. Upload **PDF / JPG / JPEG / PNG** transcripts.
2. Click **“Lancer le pipeline OCR + LLM”**.
3. See:
   - OCR text preview
   - JSON for each file
4. Download all results as `releves_notes.json` (list of JSON documents).

Example JSON object:

```json
{
  "student_name": "name",
  "academic_year_label": "3ème licence",
  "ects_credits": 60,
  "general_average": 12.5,
  "school_year": "2023-2024"
}
```

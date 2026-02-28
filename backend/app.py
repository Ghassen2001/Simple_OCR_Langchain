# backend/app.py
# Flask API: OCR -> Groq LLM (via LangChain) -> Pydantic -> JSON
# Multi-file support: PDF + images (JPEG/PNG)
# OCR done with EasyOCR only

import io
import json
import os
from typing import List

from flask import Flask, request, jsonify
from flask_cors import CORS
from pydantic import BaseModel, Field
from werkzeug.utils import secure_filename

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from pdf2image import convert_from_bytes
import easyocr
import numpy as np
from PIL import Image

# -----------------------------
# Flask app
# -----------------------------
app = Flask(__name__)
CORS(app)

ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

# -----------------------------
# Pydantic model
# -----------------------------

class TranscriptInfo(BaseModel):
    student_name: str = Field(
        ...,
        description="Nom complet de l'étudiant tel qu'il apparaît sur le relevé de notes."
    )
    academic_year_label: str = Field(
        ...,
        description='Intitulé de l\'année académique, ex: "1ère année préparatoire", "3ème licence".'
    )
    ects_credits: int = Field(
        ...,
        ge=0,
        le=60,
        description="Nombre total de crédits ECTS validés, au maximum 60."
    )
    general_average: float = Field(
        ...,
        ge=0.0,
        le=20.0,
        description="Moyenne générale sur 20."
    )
    school_year: str = Field(
        ...,
        description='Année scolaire au format "AAAA-AAAA", ex: "2023-2024".'
    )


# -----------------------------
# Globals (lazy-loaded)
# -----------------------------
_ocr_reader = None
_chain = None


def get_easyocr_reader():
    """Create or retrieve an EasyOCR reader (singleton)."""
    global _ocr_reader
    if _ocr_reader is None:
        _ocr_reader = easyocr.Reader(["fr", "en"], gpu=False)
    return _ocr_reader


def get_transcript_chain():
    """Build or retrieve the LangChain chain (singleton)."""
    global _chain
    if _chain is None:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            max_retries=2,
        )

        parser = PydanticOutputParser(pydantic_object=TranscriptInfo)

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """Tu es un assistant qui extrait des informations structurées à partir de relevés de notes d'étudiants.
Tu reçois le texte OCR complet d'un relevé de notes français ou francophone (provenant d'un PDF ou d'une image).

Tu dois retourner UNIQUEMENT un objet JSON qui respecte STRICTEMENT le schéma suivant :
{format_instructions}

Règles :
- "student_name" : nom complet tel qu'il apparaît sur le relevé (respecter l'ordre et les majuscules).
- "academic_year_label" : intitulé de l'année (ex: "1ère année préparatoire", "3ème licence", "2ème année licence").
- "ects_credits" : nombre total de crédits ECTS (max 60). Si plusieurs semestres, additionner.
- "general_average" : moyenne générale /20. Si plusieurs moyennes, prendre la moyenne générale annuelle si elle existe.
- "school_year" : année scolaire au format "AAAA-AAAA" (ex: "2023-2024").
- Si une info manque vraiment, fais la meilleure inférence possible, sinon mets une valeur raisonnable (ex: 0 pour les crédits)."""
                ),
                (
                    "human",
                    """Texte OCR du relevé de notes :
--------------------
{transcript_text}
--------------------"""
                ),
            ]
        ).partial(format_instructions=parser.get_format_instructions())

        _chain = prompt | llm | parser
    return _chain


# -----------------------------
# OCR helpers
# -----------------------------

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Convert each PDF page to image, then apply EasyOCR."""
    images = convert_from_bytes(file_bytes)
    reader = get_easyocr_reader()
    all_lines = []
    for img in images:
        img_np = np.array(img)
        lines = reader.readtext(img_np, detail=0)
        all_lines.extend(lines)
    return "\n".join(all_lines)


def extract_text_from_image(file_bytes: bytes) -> str:
    """Apply EasyOCR on a JPEG/PNG image."""
    reader = get_easyocr_reader()
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    img_np = np.array(img)
    lines = reader.readtext(img_np, detail=0)
    return "\n".join(lines)


def extract_text_from_file(file_name: str, file_bytes: bytes) -> str:
    """Route to the correct OCR function based on file extension."""
    ext = file_name.lower().rsplit(".", 1)[-1]
    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in ("jpg", "jpeg", "png"):
        return extract_text_from_image(file_bytes)
    return ""


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# -----------------------------
# API routes
# -----------------------------

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/process", methods=["POST"])
def process_files():
    """
    Accepts multipart/form-data with one or more files under the key 'files'.
    Returns a JSON array of extracted transcript info objects, one per file.
    """
    if "files" not in request.files:
        return jsonify({"error": "No files provided. Use the 'files' form field."}), 400

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "No files provided."}), 400

    chain = get_transcript_chain()
    results = []
    errors = []

    for f in files:
        filename = secure_filename(f.filename)
        if not filename or not allowed_file(filename):
            errors.append({
                "file": f.filename,
                "error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            })
            continue

        file_bytes = f.read()

        # OCR
        text = extract_text_from_file(filename, file_bytes)
        if not text.strip():
            errors.append({
                "file": f.filename,
                "error": "OCR returned no text for this file."
            })
            continue

        # LLM extraction
        try:
            transcript_info: TranscriptInfo = chain.invoke({"transcript_text": text})
            results.append({
                "file": f.filename,
                "ocr_text": text[:8000],
                "data": transcript_info.model_dump(),
            })
        except Exception as e:
            errors.append({
                "file": f.filename,
                "error": f"LLM extraction failed: {str(e)}"
            })

    return jsonify({
        "results": results,
        "errors": errors,
    })


# -----------------------------
# Run
# -----------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

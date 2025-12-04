# app.py
# Pipeline OCR -> Groq LLM (via LangChain) -> Pydantic -> JSON
# Multi-fichiers : PDF + images (JPEG/PNG)
# OCR fait UNIQUEMENT avec EasyOCR

import io
import json
import os
from typing import List

import streamlit as st
from pydantic import BaseModel, Field, conint, confloat

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from pdf2image import convert_from_bytes
import easyocr
import numpy as np
from PIL import Image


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
        description='Intitulé de l’année académique, ex: "1ère année préparatoire", "3ème licence".'
    )
    ects_credits: conint(ge=0, le=60) = Field(
        ...,
        description="Nombre total de crédits ECTS validés, au maximum 60."
    )
    general_average: confloat(ge=0.0, le=20.0) = Field(
        ...,
        description="Moyenne générale sur 20."
    )
    school_year: str = Field(
        ...,
        description='Année scolaire au format "AAAA-AAAA", ex: "2023-2024".'
    )


# -----------------------------
# EasyOCR
# -----------------------------

def get_easyocr_reader():
    """
    Crée ou récupère un reader EasyOCR stocké dans la session Streamlit.
    Langues: français + anglais (adapter si besoin).
    """
    if "ocr_reader" not in st.session_state:
        st.session_state["ocr_reader"] = easyocr.Reader(["fr", "en"], gpu=False)
    return st.session_state["ocr_reader"]


# -----------------------------
# OCR sur PDF
# -----------------------------

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Convertit chaque page du PDF en image, puis applique EasyOCR pour extraire le texte.
    Pas d'extraction texte native, uniquement OCR.
    """
    images = convert_from_bytes(file_bytes)
    reader = get_easyocr_reader()

    all_lines = []

    for img in images:
        img_np = np.array(img)
        lines = reader.readtext(img_np, detail=0)
        all_lines.extend(lines)

    return "\n".join(all_lines)


# -----------------------------
# OCR sur image (jpg/jpeg/png)
# -----------------------------

def extract_text_from_image(file_bytes: bytes) -> str:
    """
    Applique EasyOCR sur une image (JPEG/PNG).
    """
    reader = get_easyocr_reader()
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    img_np = np.array(img)
    lines = reader.readtext(img_np, detail=0)
    return "\n".join(lines)


# -----------------------------
# Wrapper générique : PDF ou image
# -----------------------------

def extract_text_from_file(file_name: str, file_bytes: bytes) -> str:
    """
    Route vers la bonne fonction OCR selon l'extension.
    """
    ext = file_name.lower().split(".")[-1]

    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in ["jpg", "jpeg", "png"]:
        return extract_text_from_image(file_bytes)
    else:
        # Cas imprévu : on renvoie une chaîne vide + message dans l'UI
        return ""


# -----------------------------
# Chaîne LangChain + Groq
# -----------------------------

def build_transcript_chain():
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",  # changer le modèle si besoin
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

    chain = prompt | llm | parser
    return chain


# -----------------------------
# App Streamlit
# -----------------------------

def main():
    st.set_page_config(page_title="OCR Relevés de notes → JSON", layout="wide")
    st.title("Pipeline OCR Relevés de notes → JSON (Groq + LangChain, EasyOCR)")

    st.markdown(
        """
        Étapes :
        1. Upload plusieurs relevés de notes en **PDF ou images (JPG/JPEG/PNG)**.
        2. OCR via EasyOCR.
        3. LLM Groq + Pydantic pour générer des JSON structurés.
        """
    )

    if "GROQ_API_KEY" not in os.environ:
        st.warning(
            "La variable d'environnement GROQ_API_KEY n'est pas définie. "
            "Définis-la avant d'utiliser l'application."
        )

    uploaded_files = st.file_uploader(
        "Uploader un ou plusieurs relevés de notes (PDF / JPG / JPEG / PNG)",
        type=["pdf", "jpg", "jpeg", "png"],
        accept_multiple_files=True,
    )

    if "chain" not in st.session_state:
        st.session_state["chain"] = build_transcript_chain()

    if uploaded_files and st.button("Lancer le pipeline OCR + LLM"):
        chain = st.session_state["chain"]
        results: List[TranscriptInfo] = []

        for f in uploaded_files:
            st.subheader(f"Fichier : {f.name}")

            file_bytes = f.read()
            text = extract_text_from_file(f.name, file_bytes)

            if not text.strip():
                st.error("Impossible d'extraire du texte pour ce fichier (extension non gérée ou OCR vide).")
                continue

            with st.expander("Texte OCR (aperçu)"):
                st.text(text[:8000])  # tronqué pour l'affichage

            with st.spinner(f"Extraction des métadonnées pour {f.name}..."):
                transcript_info: TranscriptInfo = chain.invoke({"transcript_text": text})
                results.append(transcript_info)

            st.markdown("**JSON pour ce relevé :**")
            st.json(transcript_info.model_dump())

        if results:
            # Liste de JSON pour tous les relevés
            json_docs = [r.model_dump() for r in results]

            st.subheader("Liste complète de documents JSON (tous les relevés)")
            st.code(json.dumps(json_docs, ensure_ascii=False, indent=2), language="json")

            st.download_button(
                label="Télécharger le JSON",
                data=json.dumps(json_docs, ensure_ascii=False, indent=2),
                file_name="releves_notes.json",
                mime="application/json",
            )
        else:
            st.info("Aucun JSON généré (aucun texte OCR exploitable ou erreurs sur tous les fichiers).")


if __name__ == "__main__":
    main()

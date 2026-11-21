
from pypdf import PdfReader


def extract_text_from_pdf(uploaded_file):
    """Extract text from an uploaded PDF."""

    try:
        reader = PdfReader(uploaded_file)

        extracted_text = ""

        for page in reader.pages:
            text = page.extract_text()

            if text:
                extracted_text += text + "\n"

        return extracted_text

    except Exception as error:
        return f"Error reading PDF: {error}"

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-3.8-flash")


def analyze_compliance(text):
    prompt = f"""
    Analyze the following document for Indian business
    law and regulatory compliance.

    Document:
    {text}

    Provide a structured report containing:

    1. Compliance Requirements
    2. Missing Information
    3. Potential Risks
    4. Violations and Warnings
    5. Recommendations

    Give clear and simple explanations.
    """

    
    try:
        response = model.generate_content(prompt)
        return response.text

    except Exception as error:
        error_message = str(error)

        if "429" in error_message:
            return "API quota exceeded. Please wait and try again."

        elif "404" in error_message:
            return "Model not found. Check the model name."

        else:
            return f"Gemini API Error: {error_message}"


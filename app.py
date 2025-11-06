#!/usr/bin/env python3
"""
Doc2HPO - Document to Human Phenotype Ontology Converter
A Flask application that processes documents and extracts HPO terms
"""

import os
import logging
from flask import Flask, request, jsonify, render_template_string, redirect, url_for
from werkzeug.utils import secure_filename
import docx
import PyPDF2
import io
import nltk
import re
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = '/app/uploads'

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'doc'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            # Check if PDF has pages
            if len(pdf_reader.pages) == 0:
                logger.warning(f"PDF file has no pages: {file_path}")
                return ""
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num} in {file_path}: {e}")
                    continue
            
            if not text.strip():
                logger.warning(f"No text could be extracted from PDF: {file_path}")
                
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text from PDF {file_path}: {e}")
        return ""

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file_path)
        text = ""
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + " "
                text += "\n"
        
        if not text.strip():
            logger.warning(f"No text could be extracted from DOCX: {file_path}")
            
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text from DOCX {file_path}: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extract text from TXT file"""
    try:
        # Try multiple encodings to handle Spanish and other international text
        encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    text = file.read()
                    if text.strip():
                        logger.info(f"Successfully read TXT file with {encoding} encoding: {file_path}")
                        return text.strip()
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        # If no encoding worked, try with error handling
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as file:
                text = file.read()
                logger.warning(f"Read TXT file with character replacement for {file_path}")
                return text.strip()
        except Exception as e:
            logger.error(f"Failed to read TXT file with any encoding: {file_path}, error: {e}")
            return ""
            
    except Exception as e:
        logger.error(f"Error extracting text from TXT {file_path}: {e}")
        return ""

def process_document(file_path):
    """Process document and extract potential HPO terms"""
    filename = os.path.basename(file_path)
    
    # Better filename extension handling
    if '.' not in filename:
        logger.error(f"No file extension found in filename: {filename}")
        return {"error": "File must have a valid extension"}
    
    extension = filename.rsplit('.', 1)[1].lower()
    logger.info(f"Processing file: {filename} with extension: {extension}")
    
    # Extract text based on file type
    if extension == 'pdf':
        text = extract_text_from_pdf(file_path)
    elif extension in ['docx', 'doc']:
        text = extract_text_from_docx(file_path)
    elif extension == 'txt':
        text = extract_text_from_txt(file_path)
    else:
        logger.error(f"Unsupported file format: {extension}")
        return {"error": f"Unsupported file format: {extension}"}
    
    # Validate extracted text
    if not text:
        logger.error(f"Could not extract text from document: {filename}")
        return {"error": "Could not extract text from document"}
    
    if not text.strip():
        logger.warning(f"Extracted text is empty or only whitespace for: {filename}")
        return {"error": "Document appears to be empty"}
    
    logger.info(f"Successfully extracted {len(text)} characters from {filename}")
    
    # Basic HPO term extraction (simplified version)
    # In a real implementation, this would use the HPO ontology database
    try:
        medical_terms = extract_medical_terms(text)
        logger.info(f"Successfully extracted {len(medical_terms)} medical terms from {filename}")
    except Exception as e:
        logger.error(f"Error extracting medical terms from {filename}: {e}")
        return {"error": "Error processing medical terms from document"}
    
    return {
        "filename": filename,
        "text_length": len(text),
        "extracted_terms": medical_terms,
        "sample_text": text[:500] + "..." if len(text) > 500 else text
    }

def extract_medical_terms(text):
    """Extract potential medical/phenotype terms from text (English and Spanish)"""
    if not text or not text.strip():
        logger.warning("Empty text provided for medical term extraction")
        return []
    
    try:
        # English medical patterns - existing functionality
        english_patterns = [
            r'\b(?:abnormal|atypical)\s+(?:heart|brain|lung|liver|kidney|development|growth|structure|function|rhythm)\b',
            r'\b(?:hyper|hypo)(?:tension|tonia|plasia|trophy|calcemia|glycemia|natremia|kalemia)\b',
            r'\b\w*(?:emia|uria|pathy|trophy|plasia)(?:\s|$)',
            r'\b(?:syndrome|disorder|disease|condition)(?:\s|$)',
            r'\b(?:intellectual disability|developmental delay|mental retardation)\b',
            r'\b(?:seizure|epilepsy|convulsion)s?\b',
            r'\b(?:cardiac|heart|pulmonary|respiratory)\s+(?:abnormality|abnormalities|dysfunction|distress|failure|defect)\b',
            r'\b(?:congenital|genetic|hereditary)\s+(?:disorder|condition|syndrome|abnormality)\b',
        ]
        
        # Spanish medical patterns - new functionality for Spanish text
        spanish_patterns = [
            # Abnormal/atypical conditions in Spanish
            r'\b(?:anormal|atípic[oa])\s+(?:corazón|cerebro|pulmón|hígado|riñón|desarrollo|crecimiento|estructura|función|ritmo)\b',
            
            # Hyper/Hypo conditions in Spanish
            r'\b(?:hiper|hipo)(?:tensión|tonía|plasia|trofia|calcemia|glucemia|natremia|kalemia)\b',
            
            # Medical suffixes in Spanish
            r'\b\w*(?:emia|uria|patía|trofia|plasia)(?:\s|$)',
            
            # Syndromes, disorders, diseases, conditions in Spanish
            r'\b(?:síndrome|trastorno|enfermedad|condición)(?:\s|$)',
            
            # Intellectual and developmental conditions in Spanish
            r'\b(?:discapacidad intelectual|retraso del desarrollo|retraso mental)\b',
            
            # Seizures and epilepsy in Spanish
            r'\b(?:convulsión|convulsiones|epilepsia|crisis convulsiva)s?\b',
            
            # Cardiac, pulmonary, respiratory issues in Spanish
            r'\b(?:cardíac[oa]|corazón|pulmonar|respiratori[oa])\s+(?:anormalidad|anormalidades|disfunción|distrés|insuficiencia|defecto)\b',
            
            # Congenital, genetic, hereditary conditions in Spanish
            r'\b(?:congénit[oa]|genétic[oa]|hereditari[oa])\s+(?:trastorno|condición|síndrome|anormalidad)\b',
            
            # Common Spanish medical terms
            r'\b(?:arritmia|taquicardia|bradicardia|fibrilación)\b',
            r'\b(?:insuficiencia|deficiencia)\s+(?:cardíaca|renal|hepática|respiratoria)\b',
            r'\b(?:malformación|malformaciones)\b',
            r'\b(?:displasia|hipoplasia|hiperplasia)\b',
            r'\b(?:microcefalia|macrocefalia|hidrocefalia)\b',
            r'\b(?:atrofia|hipertrofia)\b',
            
            # Pain and symptoms in Spanish
            r'\b(?:dolor|cefalea|migraña|náusea|vómito|fiebre|fatiga)\b',
            
            # Organ-specific conditions in Spanish
            r'\b(?:cardiomiopatía|nefropatía|hepatopatía|encefalopatía)\b',
        ]
        
        # Combine all patterns (English and Spanish)
        all_patterns = english_patterns + spanish_patterns
        
        terms = []
        text_lower = text.lower()
        
        for pattern in all_patterns:
            try:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                terms.extend(matches)
            except re.error as e:
                logger.warning(f"Regex pattern error: {pattern}, error: {e}")
                continue
        
        # Filter out common false positives in English and Spanish
        exclude_terms = [
            'normal text', 'normal document', 'normal activities', 'condition appears',
            'texto normal', 'documento normal', 'actividades normales', 'condición aparece'
        ]
        filtered_terms = [term for term in terms if term.lower() not in exclude_terms]
        
        # Clean up terms (remove extra spaces and duplicates)
        cleaned_terms = []
        for term in filtered_terms:
            clean_term = term.strip()
            if clean_term and len(clean_term) > 1:
                cleaned_terms.append(clean_term)
        
        # Remove duplicates and return first 20 terms
        unique_terms = list(set(cleaned_terms))
        result = unique_terms[:20]
        
        logger.info(f"Extracted {len(result)} unique medical terms from text of length {len(text)}")
        return result
        
    except Exception as e:
        logger.error(f"Error in medical term extraction: {e}")
        return []

# HTML template for the web interface - Twenty Nineteen WordPress Theme Style
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doc2HPO - Document to HPO Converter</title>
    <style>
        * {
            box-sizing: border-box;
        }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
            font-size: 22px;
            line-height: 1.8;
            max-width: 1168px; 
            margin: 0 auto; 
            padding: 2rem 1rem;
            background-color: #fff;
            color: #111;
        }
        .container {
            background-color: #fff;
            padding: 0;
        }
        .header {
            text-align: center;
            color: #111;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid #ddd;
        }
        h1 {
            font-size: 2.25rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0 0 1rem;
            color: #111;
        }
        h3 {
            font-size: 1.5rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 2rem 0 1rem;
            color: #111;
        }
        p {
            margin: 0 0 1.5rem;
        }
        .header p {
            font-size: 1.125rem;
            color: #767676;
            margin: 0.5rem 0;
        }
        .header small {
            font-size: 0.875rem;
            color: #767676;
        }
        .upload-area {
            border: 2px solid #ddd;
            padding: 3rem 2rem;
            text-align: center;
            margin: 2rem 0;
            background-color: #fafafa;
            transition: all 0.2s ease;
        }
        .upload-area:hover {
            border-color: #0073aa;
            background-color: #f0f0f0;
        }
        .upload-area h3 {
            margin-top: 0;
        }
        input[type="file"] {
            font-family: inherit;
            font-size: 1rem;
            padding: 0.5rem;
            margin: 1rem 0;
        }
        .btn {
            background-color: #0073aa;
            color: white;
            padding: 0.76rem 1.5rem;
            border: none;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 700;
            font-family: inherit;
            line-height: 1.2;
            transition: background-color 0.2s ease;
        }
        .btn:hover { 
            background-color: #005177;
        }
        .btn:focus {
            outline: 2px solid #0073aa;
            outline-offset: 2px;
        }
        .info-section {
            margin-top: 3rem;
            padding-top: 2rem;
            border-top: 1px solid #ddd;
        }
        ul {
            list-style: none;
            padding: 0;
            margin: 1rem 0 2rem;
        }
        ul li {
            padding: 0.5rem 0 0.5rem 1.5rem;
            position: relative;
        }
        ul li:before {
            content: "—";
            position: absolute;
            left: 0;
            color: #0073aa;
        }
        .footer-info {
            margin-top: 3rem;
            padding-top: 2rem;
            text-align: center;
            color: #767676;
            font-size: 0.875rem;
            border-top: 1px solid #ddd;
        }
        @media (max-width: 768px) {
            body {
                font-size: 18px;
                padding: 1rem;
            }
            h1 {
                font-size: 1.75rem;
            }
            h3 {
                font-size: 1.25rem;
            }
            .upload-area {
                padding: 2rem 1rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🏥 Doc2HPO</h1>
            <p>Convert documents to Human Phenotype Ontology terms</p>
            <p><small>Optimized for Raspberry Pi 5 | English & Spanish Support 🇪🇸</small></p>
        </header>
        
        <main>
            <form action="/upload" method="post" enctype="multipart/form-data">
                <div class="upload-area">
                    <h3>Upload Document</h3>
                    <input type="file" name="file" accept=".txt,.pdf,.docx,.doc" required>
                    <br><br>
                    <button type="submit" class="btn">Process Document</button>
                </div>
            </form>
            
            <section class="info-section">
                <h3>Supported Formats:</h3>
                <ul>
                    <li>PDF (.pdf)</li>
                    <li>Microsoft Word (.docx, .doc)</li>
                    <li>Text files (.txt)</li>
                </ul>
                <h3>Language Support:</h3>
                <ul>
                    <li>English medical terminology</li>
                    <li>Spanish medical terminology (Terminología médica en español)</li>
                </ul>
            </section>
        </main>
        
        <footer class="footer-info">
            <p>Running on Docker 🐳 | Raspberry Pi 5 Ready 🍓</p>
        </footer>
    </div>
</body>
</html>
"""

RESULT_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doc2HPO - Results</title>
    <style>
        * {
            box-sizing: border-box;
        }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
            font-size: 22px;
            line-height: 1.8;
            max-width: 1168px; 
            margin: 0 auto; 
            padding: 2rem 1rem;
            background-color: #fff;
            color: #111;
        }
        .container {
            background-color: #fff;
            padding: 0;
        }
        .header {
            text-align: center;
            color: #111;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid #ddd;
        }
        h1 {
            font-size: 2.25rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0 0 1rem;
            color: #111;
        }
        h3 {
            font-size: 1.5rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 2rem 0 1rem;
            color: #111;
        }
        h4 {
            font-size: 1.25rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 2rem 0 1rem;
            color: #111;
        }
        p {
            margin: 0 0 1.5rem;
        }
        strong {
            font-weight: 700;
        }
        em {
            font-style: italic;
            color: #767676;
        }
        .result {
            margin-top: 2rem;
            padding: 2rem;
            background-color: #f0f0f0;
            border-left: 4px solid #0073aa;
        }
        .error {
            background-color: #fff5f5;
            border-left-color: #d63638;
            color: #111;
        }
        .error h3 {
            color: #d63638;
        }
        .terms-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            margin-top: 1.5rem;
        }
        .term-tag {
            background-color: #0073aa;
            color: white;
            padding: 0.5rem 1rem;
            font-size: 0.875rem;
            font-weight: 600;
            line-height: 1.2;
        }
        .btn {
            background-color: #0073aa;
            color: white;
            padding: 0.76rem 1.5rem;
            border: none;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 700;
            font-family: inherit;
            line-height: 1.2;
            text-decoration: none;
            display: inline-block;
            margin: 2rem 0 1rem;
            transition: background-color 0.2s ease;
        }
        .btn:hover { 
            background-color: #005177;
        }
        .btn:focus {
            outline: 2px solid #0073aa;
            outline-offset: 2px;
        }
        .sample-text {
            background-color: #fff;
            padding: 1.5rem;
            border: 1px solid #ddd;
            border-left: 4px solid #0073aa;
            margin: 1.5rem 0;
            font-family: "Courier New", Courier, monospace;
            font-size: 0.875rem;
            line-height: 1.6;
            max-height: 300px;
            overflow-y: auto;
            color: #111;
        }
        @media (max-width: 768px) {
            body {
                font-size: 18px;
                padding: 1rem;
            }
            h1 {
                font-size: 1.75rem;
            }
            h3 {
                font-size: 1.25rem;
            }
            h4 {
                font-size: 1.125rem;
            }
            .result {
                padding: 1.5rem;
            }
            .sample-text {
                font-size: 0.8rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🏥 Doc2HPO - Results</h1>
        </header>
        
        <main>
            {% if error %}
            <div class="result error">
                <h3>Error</h3>
                <p>{{ error }}</p>
            </div>
            {% else %}
            <div class="result">
                <h3>📄 Document: {{ filename }}</h3>
                <p><strong>Text length:</strong> {{ text_length }} characters</p>
                
                <h4>🔍 Extracted Medical Terms ({{ extracted_terms|length }} found):</h4>
                {% if extracted_terms %}
                <div class="terms-list">
                    {% for term in extracted_terms %}
                    <span class="term-tag">{{ term }}</span>
                    {% endfor %}
                </div>
                {% else %}
                <p><em>No medical terms detected in the document.</em></p>
                {% endif %}
                
                <h4>📝 Sample Text:</h4>
                <div class="sample-text">{{ sample_text }}</div>
            </div>
            {% endif %}
            
            <a href="/" class="btn">Process Another Document</a>
        </main>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page with upload form"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    if 'file' not in request.files:
        logger.warning("Upload attempt without file")
        return render_template_string(RESULT_TEMPLATE, error="No file selected")
    
    file = request.files['file']
    if file.filename == '':
        logger.warning("Upload attempt with empty filename")
        return render_template_string(RESULT_TEMPLATE, error="No file selected")
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Ensure upload folder exists
        if not os.path.exists(app.config['UPLOAD_FOLDER']):
            logger.error(f"Upload folder does not exist: {app.config['UPLOAD_FOLDER']}")
            return render_template_string(RESULT_TEMPLATE, error="Server configuration error")
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Ensure we can write to the upload folder
        try:
            file.save(file_path)
            logger.info(f"Successfully saved uploaded file: {filename}")
        except Exception as e:
            logger.error(f"Error saving uploaded file {filename}: {e}")
            return render_template_string(RESULT_TEMPLATE, error="Error saving uploaded file")
        
        try:
            result = process_document(file_path)
            
            # Clean up uploaded file
            try:
                os.remove(file_path)
                logger.info(f"Cleaned up uploaded file: {filename}")
            except Exception as e:
                logger.warning(f"Could not remove uploaded file {filename}: {e}")
            
            if 'error' in result:
                logger.warning(f"Document processing returned error for {filename}: {result['error']}")
                return render_template_string(RESULT_TEMPLATE, error=result['error'])
            else:
                logger.info(f"Successfully processed document {filename}")
                return render_template_string(RESULT_TEMPLATE, **result)
                
        except Exception as e:
            logger.error(f"Error processing document {filename}: {e}")
            
            # Clean up uploaded file on error
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as cleanup_error:
                logger.error(f"Error cleaning up file {file_path}: {cleanup_error}")
                
            return render_template_string(RESULT_TEMPLATE, error=f"Error processing document: {str(e)}")
    
    logger.warning(f"Invalid file format attempted: {file.filename if file else 'None'}")
    return render_template_string(RESULT_TEMPLATE, error="Invalid file format")

@app.route('/api/process', methods=['POST'])
def api_process():
    """API endpoint for document processing"""
    if 'file' not in request.files:
        logger.warning("API upload attempt without file")
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        logger.warning("API upload attempt with empty filename")
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        logger.warning(f"API upload with invalid file format: {file.filename}")
        return jsonify({"error": "Invalid file format"}), 400
    
    filename = secure_filename(file.filename)
    
    # Ensure upload folder exists
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        logger.error(f"Upload folder does not exist: {app.config['UPLOAD_FOLDER']}")
        return jsonify({"error": "Server configuration error"}), 500
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    # Save uploaded file
    try:
        file.save(file_path)
        logger.info(f"API: Successfully saved uploaded file: {filename}")
    except Exception as e:
        logger.error(f"API: Error saving uploaded file {filename}: {e}")
        return jsonify({"error": "Error saving uploaded file"}), 500
    
    try:
        result = process_document(file_path)
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
            logger.info(f"API: Cleaned up uploaded file: {filename}")
        except Exception as e:
            logger.warning(f"API: Could not remove uploaded file {filename}: {e}")
        
        if 'error' in result:
            logger.warning(f"API: Document processing returned error for {filename}: {result['error']}")
            return jsonify(result), 400
        else:
            logger.info(f"API: Successfully processed document {filename}")
            return jsonify(result)
        
    except Exception as e:
        logger.error(f"API: Error processing document {filename}: {e}")
        
        # Clean up uploaded file on error
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as cleanup_error:
            logger.error(f"API: Error cleaning up file {file_path}: {cleanup_error}")
        
        return jsonify({"error": f"Error processing document: {str(e)}"}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "doc2hpo"})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
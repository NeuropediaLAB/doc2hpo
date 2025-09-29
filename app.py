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
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        return ""

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error extracting text from DOCX: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        logger.error(f"Error extracting text from TXT: {e}")
        return ""

def process_document(file_path):
    """Process document and extract potential HPO terms"""
    filename = os.path.basename(file_path)
    extension = filename.rsplit('.', 1)[1].lower()
    
    # Extract text based on file type
    if extension == 'pdf':
        text = extract_text_from_pdf(file_path)
    elif extension == 'docx':
        text = extract_text_from_docx(file_path)
    elif extension == 'txt':
        text = extract_text_from_txt(file_path)
    else:
        return {"error": "Unsupported file format"}
    
    if not text:
        return {"error": "Could not extract text from document"}
    
    # Basic HPO term extraction (simplified version)
    # In a real implementation, this would use the HPO ontology database
    medical_terms = extract_medical_terms(text)
    
    return {
        "filename": filename,
        "text_length": len(text),
        "extracted_terms": medical_terms,
        "sample_text": text[:500] + "..." if len(text) > 500 else text
    }

def extract_medical_terms(text):
    """Extract potential medical/phenotype terms from text (English and Spanish)"""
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
        matches = re.findall(pattern, text_lower, re.IGNORECASE)
        terms.extend(matches)
    
    # Filter out common false positives in English and Spanish
    exclude_terms = [
        'normal text', 'normal document', 'normal activities', 'condition appears',
        'texto normal', 'documento normal', 'actividades normales', 'condición aparece'
    ]
    filtered_terms = [term for term in terms if term.lower() not in exclude_terms]
    
    # Remove duplicates and return first 20 terms
    unique_terms = list(set(filtered_terms))
    return unique_terms[:20]

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Doc2HPO - Document to HPO Converter</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            max-width: 800px; 
            margin: 0 auto; 
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }
        .upload-area {
            border: 2px dashed #ccc;
            padding: 40px;
            text-align: center;
            margin: 20px 0;
            border-radius: 10px;
        }
        .upload-area:hover {
            border-color: #007bff;
            background-color: #f8f9fa;
        }
        .btn {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        .btn:hover { background-color: #0056b3; }
        .result {
            margin-top: 20px;
            padding: 20px;
            background-color: #e8f5e8;
            border-radius: 5px;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
        }
        .terms-list {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }
        .term-tag {
            background-color: #007bff;
            color: white;
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 Doc2HPO</h1>
            <p>Convert documents to Human Phenotype Ontology terms</p>
            <p><small>Optimized for Raspberry Pi 5 | English & Spanish Support 🇪🇸</small></p>
        </div>
        
        <form action="/upload" method="post" enctype="multipart/form-data">
            <div class="upload-area">
                <h3>Upload Document</h3>
                <input type="file" name="file" accept=".txt,.pdf,.docx,.doc" required>
                <br><br>
                <button type="submit" class="btn">Process Document</button>
            </div>
        </form>
        
        <div style="margin-top: 30px;">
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
        </div>
        
        <div style="margin-top: 30px; text-align: center; color: #666;">
            <p>Running on Docker 🐳 | Raspberry Pi 5 Ready 🍓</p>
        </div>
    </div>
</body>
</html>
"""

RESULT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Doc2HPO - Results</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            max-width: 1000px; 
            margin: 0 auto; 
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }
        .result {
            margin-top: 20px;
            padding: 20px;
            background-color: #e8f5e8;
            border-radius: 5px;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
        }
        .terms-list {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }
        .term-tag {
            background-color: #007bff;
            color: white;
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 12px;
        }
        .btn {
            background-color: #28a745;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            text-decoration: none;
            display: inline-block;
            margin: 10px 0;
        }
        .btn:hover { background-color: #218838; }
        .sample-text {
            background-color: #f8f9fa;
            padding: 15px;
            border-left: 4px solid #007bff;
            margin: 15px 0;
            font-family: monospace;
            max-height: 200px;
            overflow-y: auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 Doc2HPO - Results</h1>
        </div>
        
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
        return render_template_string(RESULT_TEMPLATE, error="No file selected")
    
    file = request.files['file']
    if file.filename == '':
        return render_template_string(RESULT_TEMPLATE, error="No file selected")
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            result = process_document(file_path)
            os.remove(file_path)  # Clean up uploaded file
            
            if 'error' in result:
                return render_template_string(RESULT_TEMPLATE, error=result['error'])
            else:
                return render_template_string(RESULT_TEMPLATE, **result)
                
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            if os.path.exists(file_path):
                os.remove(file_path)
            return render_template_string(RESULT_TEMPLATE, error="Error processing document")
    
    return render_template_string(RESULT_TEMPLATE, error="Invalid file format")

@app.route('/api/process', methods=['POST'])
def api_process():
    """API endpoint for document processing"""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file format"}), 400
    
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    try:
        result = process_document(file_path)
        os.remove(file_path)  # Clean up uploaded file
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error processing document: {e}")
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({"error": "Error processing document"}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "doc2hpo"})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
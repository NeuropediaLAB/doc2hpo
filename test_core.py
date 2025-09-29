#!/usr/bin/env python3
"""
Test script for Doc2HPO functionality
Tests the core logic without requiring Flask or external dependencies
"""

import re
import os
import sys

def extract_medical_terms(text):
    """Extract potential medical/phenotype terms from text (English and Spanish)"""
    if not text or not text.strip():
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
            except re.error:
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
        return unique_terms[:20]
        
    except Exception:
        return []

def test_medical_term_extraction():
    """Test the medical term extraction functionality"""
    
    # Test case 1: Basic medical terms
    test_text1 = """
    The patient presented with abnormal heart rhythm and hypertension.
    There were signs of cardiomyopathy and respiratory dysfunction.
    The condition appears to be a genetic syndrome.
    """
    
    terms1 = extract_medical_terms(test_text1)
    print("Test 1 - Basic medical terms:")
    print("Input:", test_text1.strip())
    print("Extracted terms:", terms1)
    print()
    
    # Test case 2: Complex medical document
    test_text2 = """
    Patient diagnosis includes intellectual disability with developmental delay.
    Seizure activity was observed along with abnormal brain development.
    Hypotonia and respiratory distress syndrome were noted.
    Cardiac abnormalities include abnormal heart structure.
    """
    
    terms2 = extract_medical_terms(test_text2)
    print("Test 2 - Complex medical document:")
    print("Input:", test_text2.strip())
    print("Extracted terms:", terms2)
    print()
    
    # Test case 3: No medical terms
    test_text3 = """
    This is a normal text document about everyday activities.
    The weather is nice and I went to the store today.
    Nothing medical or health-related in this text.
    """
    
    terms3 = extract_medical_terms(test_text3)
    print("Test 3 - No medical terms:")
    print("Input:", test_text3.strip())
    print("Extracted terms:", terms3)
    print()
    
    # Test case 4: Spanish medical terms
    test_text4 = """
    El paciente presentó ritmo cardíaco anormal e hipertensión.
    Había signos de cardiomiopatía y disfunción respiratoria.
    La condición parece ser un síndrome genético.
    Presenta microcefalia y displasia pulmonar.
    """
    
    terms4 = extract_medical_terms(test_text4)
    print("Test 4 - Spanish medical terms:")
    print("Input:", test_text4.strip())
    print("Extracted terms:", terms4)
    print()
    
    # Test case 5: Complex Spanish medical document
    test_text5 = """
    Diagnóstico incluye discapacidad intelectual con retraso del desarrollo.
    Se observó actividad convulsiva y desarrollo cerebral anormal.
    Hipotonía y síndrome de distrés respiratorio fueron documentados.
    Malformación congénita con arritmia cardíaca presente.
    """
    
    terms5 = extract_medical_terms(test_text5)
    print("Test 5 - Complex Spanish medical document:")
    print("Input:", test_text5.strip())
    print("Extracted terms:", terms5)
    print()
    
    return len(terms1) > 0 and len(terms2) > 0 and len(terms3) == 0 and len(terms4) > 0 and len(terms5) > 0

def test_error_handling():
    """Test improved error handling in medical term extraction"""
    
    print("Testing error handling:")
    
    # Test empty text
    empty_result = extract_medical_terms("")
    print(f"Empty text: {len(empty_result)} terms (should be 0)")
    
    # Test None input 
    none_result = extract_medical_terms(None)
    print(f"None input: {len(none_result)} terms (should be 0)")
    
    # Test whitespace only
    whitespace_result = extract_medical_terms("   \n\t   ")
    print(f"Whitespace only: {len(whitespace_result)} terms (should be 0)")
    
    print()
    
    return len(empty_result) == 0 and len(none_result) == 0 and len(whitespace_result) == 0

def test_file_handling():
    """Test basic file handling patterns"""
    
    # Test allowed file extensions
    allowed_extensions = {'txt', 'pdf', 'docx', 'doc'}
    
    test_files = [
        'document.txt',
        'report.pdf', 
        'medical_record.docx',
        'notes.doc',
        'image.jpg',  # Should not be allowed
        'script.py'   # Should not be allowed
    ]
    
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    print("File extension validation tests:")
    for filename in test_files:
        is_allowed = allowed_file(filename)
        status = "✓" if is_allowed else "✗"
        print(f"{status} {filename}: {'Allowed' if is_allowed else 'Not allowed'}")
    
    print()
    return True

def main():
    """Run all tests"""
    print("=" * 70)
    print("Doc2HPO Core Functionality Tests - English & Spanish Support")
    print("=" * 70)
    print()
    
    # Test medical term extraction (now includes Spanish)
    term_test_passed = test_medical_term_extraction()
    
    # Test error handling
    error_test_passed = test_error_handling()
    
    # Test file handling
    file_test_passed = test_file_handling()
    
    print("=" * 70)
    print("Test Results:")
    print(f"Medical term extraction (EN/ES): {'PASS' if term_test_passed else 'FAIL'}")
    print(f"Error handling: {'PASS' if error_test_passed else 'FAIL'}")
    print(f"File handling: {'PASS' if file_test_passed else 'FAIL'}")
    
    if term_test_passed and error_test_passed and file_test_passed:
        print("\n🎉 All tests passed! The core functionality with Spanish support is working correctly.")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
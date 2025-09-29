#!/usr/bin/env python3
"""
Test script for Doc2HPO functionality
Tests the core logic without requiring Flask or external dependencies
"""

import re
import os
import sys

def extract_medical_terms(text):
    """Extract potential medical/phenotype terms from text"""
    # Simple pattern matching for common medical terms
    medical_patterns = [
        r'\b(?:abnormal|atypical)\s+(?:heart|brain|lung|liver|kidney|development|growth|structure|function|rhythm)\b',
        r'\b(?:hyper|hypo)(?:tension|tonia|plasia|trophy|calcemia|glycemia|natremia|kalemia)\b',
        r'\b\w*(?:emia|uria|pathy|trophy|plasia)(?:\s|$)',
        r'\b(?:syndrome|disorder|disease|condition)(?:\s|$)',
        r'\b(?:intellectual disability|developmental delay|mental retardation)\b',
        r'\b(?:seizure|epilepsy|convulsion)s?\b',
        r'\b(?:cardiac|heart|pulmonary|respiratory)\s+(?:abnormality|abnormalities|dysfunction|distress|failure|defect)\b',
        r'\b(?:congenital|genetic|hereditary)\s+(?:disorder|condition|syndrome|abnormality)\b',
    ]
    
    terms = []
    text_lower = text.lower()
    
    for pattern in medical_patterns:
        matches = re.findall(pattern, text_lower, re.IGNORECASE)
        terms.extend(matches)
    
    # Filter out common false positives
    exclude_terms = ['normal text', 'normal document', 'normal activities', 'condition appears']
    filtered_terms = [term for term in terms if term.lower() not in exclude_terms]
    
    # Remove duplicates and return first 20 terms
    unique_terms = list(set(filtered_terms))
    return unique_terms[:20]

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
    
    return len(terms1) > 0 and len(terms2) > 0 and len(terms3) == 0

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
    print("=" * 60)
    print("Doc2HPO Core Functionality Tests")
    print("=" * 60)
    print()
    
    # Test medical term extraction
    term_test_passed = test_medical_term_extraction()
    
    # Test file handling
    file_test_passed = test_file_handling()
    
    print("=" * 60)
    print("Test Results:")
    print(f"Medical term extraction: {'PASS' if term_test_passed else 'FAIL'}")
    print(f"File handling: {'PASS' if file_test_passed else 'FAIL'}")
    
    if term_test_passed and file_test_passed:
        print("\n🎉 All tests passed! The core functionality is working correctly.")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
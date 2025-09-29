#!/usr/bin/env python3
"""
Test script for Spanish language medical term extraction
Tests the Spanish functionality for Doc2HPO
"""

import re
import os
import sys

def extract_medical_terms_spanish(text):
    """Extract potential medical/phenotype terms from Spanish text"""
    # Spanish medical patterns for common medical terms and conditions
    spanish_medical_patterns = [
        # Abnormal/atypical conditions
        r'\b(?:anormal|atípic[oa])\s+(?:corazón|cerebro|pulmón|hígado|riñón|desarrollo|crecimiento|estructura|función|ritmo)\b',
        
        # Hyper/Hypo conditions
        r'\b(?:hiper|hipo)(?:tensión|tonía|plasia|trofia|calcemia|glucemia|natremia|kalemia)\b',
        
        # Medical suffixes in Spanish
        r'\b\w*(?:emia|uria|patía|trofia|plasia)(?:\s|$)',
        
        # Syndromes, disorders, diseases, conditions in Spanish
        r'\b(?:síndrome|trastorno|enfermedad|condición)(?:\s|$)',
        
        # Intellectual and developmental conditions
        r'\b(?:discapacidad intelectual|retraso del desarrollo|retraso mental)\b',
        
        # Seizures and epilepsy
        r'\b(?:convulsión|convulsiones|epilepsia|crisis convulsiva)s?\b',
        
        # Cardiac, pulmonary, respiratory issues
        r'\b(?:cardíac[oa]|corazón|pulmonar|respiratori[oa])\s+(?:anormalidad|anormalidades|disfunción|distrés|insuficiencia|defecto)\b',
        
        # Congenital, genetic, hereditary conditions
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
    
    terms = []
    text_lower = text.lower()
    
    for pattern in spanish_medical_patterns:
        matches = re.findall(pattern, text_lower, re.IGNORECASE)
        terms.extend(matches)
    
    # Filter out common false positives in Spanish
    exclude_terms = ['texto normal', 'documento normal', 'actividades normales', 'condición aparece']
    filtered_terms = [term for term in terms if term.lower() not in exclude_terms]
    
    # Remove duplicates and return first 20 terms
    unique_terms = list(set(filtered_terms))
    return unique_terms[:20]

def test_spanish_medical_term_extraction():
    """Test the Spanish medical term extraction functionality"""
    
    # Test case 1: Basic Spanish medical terms
    test_text1 = """
    El paciente presentó ritmo cardíaco anormal e hipertensión.
    Había signos de cardiomiopatía y disfunción respiratoria.
    La condición parece ser un síndrome genético.
    """
    
    terms1 = extract_medical_terms_spanish(test_text1)
    print("Test 1 - Términos médicos básicos en español:")
    print("Entrada:", test_text1.strip())
    print("Términos extraídos:", terms1)
    print()
    
    # Test case 2: Complex Spanish medical document
    test_text2 = """
    El diagnóstico del paciente incluye discapacidad intelectual con retraso del desarrollo.
    Se observó actividad convulsiva junto con desarrollo cerebral anormal.
    Se notaron hipotonía y síndrome de distrés respiratorio.
    Las anormalidades cardíacas incluyen estructura anormal del corazón.
    Presenta microcefalia y displasia pulmonar.
    """
    
    terms2 = extract_medical_terms_spanish(test_text2)
    print("Test 2 - Documento médico complejo en español:")
    print("Entrada:", test_text2.strip())
    print("Términos extraídos:", terms2)
    print()
    
    # Test case 3: Mixed medical conditions in Spanish
    test_text3 = """
    Paciente con malformación congénita y arritmia cardíaca.
    Se diagnosticó insuficiencia renal e hiperplasia adrenal.
    Presenta cefalea recurrente y atrofia muscular.
    Trastorno genético con múltiples manifestaciones clínicas.
    """
    
    terms3 = extract_medical_terms_spanish(test_text3)
    print("Test 3 - Condiciones médicas mixtas en español:")
    print("Entrada:", test_text3.strip())
    print("Términos extraídos:", terms3)
    print()
    
    # Test case 4: No medical terms in Spanish
    test_text4 = """
    Este es un texto normal en español sobre actividades cotidianas.
    El tiempo está agradable y fui a la tienda hoy.
    Nada médico o relacionado con la salud en este texto.
    """
    
    terms4 = extract_medical_terms_spanish(test_text4)
    print("Test 4 - Sin términos médicos en español:")
    print("Entrada:", test_text4.strip())
    print("Términos extraídos:", terms4)
    print()
    
    return len(terms1) > 0 and len(terms2) > 0 and len(terms3) > 0 and len(terms4) == 0

def main():
    """Run Spanish medical term extraction tests"""
    print("=" * 70)
    print("Pruebas de Extracción de Términos Médicos en Español - Doc2HPO")
    print("=" * 70)
    print()
    
    # Test Spanish medical term extraction
    spanish_test_passed = test_spanish_medical_term_extraction()
    
    print("=" * 70)
    print("Resultados de las Pruebas:")
    print(f"Extracción de términos médicos en español: {'PASS' if spanish_test_passed else 'FAIL'}")
    
    if spanish_test_passed:
        print("\n🎉 ¡Todas las pruebas pasaron! La funcionalidad en español está funcionando correctamente.")
        return 0
    else:
        print("\n❌ Algunas pruebas fallaron. Por favor revise la implementación.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
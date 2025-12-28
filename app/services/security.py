from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from profanity_check import predict, predict_prob

# Initialize engines once to save overhead
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

def sanitize_input(text: str) -> str:
    """
    Redacts PII (Personally Identifiable Information) from the text using Microsoft Presidio.
    Redacts: PHONE_NUMBER, EMAIL_ADDRESS, PERSON, etc.
    """
    if not text:
        return text
        
    # Analyze
    results = analyzer.analyze(text=text, entities=["PHONE_NUMBER", "EMAIL_ADDRESS", "PERSON", "CREDIT_CARD"], language='en')
    
    # Anonymize
    anonymized_result = anonymizer.anonymize(text=text, analyzer_results=results)
    
    return anonymized_result.text

def validate_input(text: str) -> bool:
    """
    Checks if the input contains toxic or profane content.
    Returns True if safe, False if unsafe.
    """
    if not text:
        return True
        
    # predict returns an array of 0 (clean) or 1 (profane)
    sentiment = predict([text])
    
    return sentiment[0] == 0

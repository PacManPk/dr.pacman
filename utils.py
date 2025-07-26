from fuzzywuzzy import fuzz
from database import get_symptoms

def extract_keyword(text: str) -> str:
    """Extract a meaningful keyword from symptoms, predicted diseases, or question text, using fuzzy matching with mb_symptoms."""
    # Load symptoms from mb_symptoms table
    try:
        symptoms = get_symptoms()
    except Exception as e:
        symptoms = []  # Fallback to empty list if database query fails
        print(f"Error loading symptoms for keyword extraction: {str(e)}")

    if text.startswith("Question: "):
        # Remove "Question: " prefix and process question text
        question = text[10:].strip()
        words = question.split()
        if not words:
            return "Unknown"

        # Common words to skip
        common_words = {'what', 'is', 'are', 'how', 'why', 'can', 'do', 'does', 'i', 'have', 'my', 'a', 'an', 'the'}

        # Fuzzy matching against mb_symptoms
        if symptoms:
            best_match = None
            highest_score = 0
            for word in words:
                if word.lower() in common_words:
                    continue
                for symptom in symptoms:
                    # Use fuzzywuzzy's token_sort_ratio for flexible matching
                    score = fuzz.token_sort_ratio(word.lower(), symptom.lower())
                    if score > 80 and score > highest_score:  # Threshold for a good match
                        best_match = symptom
                        highest_score = score
            if best_match:
                return best_match.capitalize()

        # Fallback: pick the first non-common word longer than 3 characters
        for word in words:
            if word.lower() not in common_words and len(word) > 3:
                return word.capitalize()
        return words[0].capitalize() if words else "Unknown"
    else:
        # For symptoms or diseases, take the first word
        words = text.strip().split()
        return words[0].capitalize() if words else "Unknown"
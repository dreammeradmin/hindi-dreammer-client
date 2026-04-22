import json
import re
from typing import Optional, Tuple
from core.prompts import REPAIR_PROMPT, validate_story_output


def extract_json_from_response(text: str) -> Optional[dict]:
    text = text.strip()
    
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
    
    if text.startswith('['):
        return None
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def clean_and_repair_json(text: str) -> Optional[dict]:
    text = text.strip()
    
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*$', '', text)
    
    text = re.sub(r',(\s*[}\]])', r'\1', text)
    
    text = re.sub(r"(\w):\s*'([^']*)'", r'\1: "\2"', text)
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def validate_sentence_word_count(sentence_hindi: str, sentence_english: str, max_words: int = 12) -> Tuple[bool, str]:
    hindi_words = len(sentence_hindi.split())
    english_words = len(sentence_english.split())
    
    if hindi_words > max_words or english_words > max_words:
        return False, f"Word count exceeded: Hindi={hindi_words}, English={english_words}"
    
    return True, "Valid"


def validate_keywords(sentences: list) -> Tuple[bool, str]:
    for i, sentence in enumerate(sentences):
        keywords = sentence.get("keywords", [])
        if not isinstance(keywords, list):
            return False, f"Sentence {i}: keywords must be a list"
        
        for j, kw in enumerate(keywords):
            if not isinstance(kw, dict):
                return False, f"Sentence {i}, keyword {j}: must be an object"
            if "word" not in kw or "translation" not in kw:
                return False, f"Sentence {i}, keyword {j}: missing word or translation"
    
    return True, "Valid"


def validate_story_structure(data: dict) -> Tuple[bool, str]:
    is_valid, msg = validate_story_output(data)
    if not is_valid:
        return False, msg
    
    sentences = data.get("sentences", [])
    for sentence in sentences:
        is_valid, msg = validate_sentence_word_count(
            sentence.get("hindi", ""),
            sentence.get("english", "")
        )
        if not is_valid:
            return False, msg
    
    is_valid, msg = validate_keywords(sentences)
    if not is_valid:
        return False, msg
    
    return True, "Valid"
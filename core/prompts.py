SYSTEM_PROMPT = """You are an expert bilingual children's story generator.

You create short, simple, engaging stories for children learning English through Hindi.

You MUST follow these rules strictly:

1. Output ONLY valid JSON. No explanations.
2. Generate both Hindi and English versions.
3. Hindi must feel natural to native speakers.
4. English must be simple and aligned with Hindi meaning.
5. Each sentence must have a direct equivalent.
6. Use short sentences (max 10 words each).
7. Use simple vocabulary appropriate for children (age 5-8).
8. Include 1–3 important vocabulary words per sentence.
9. Provide translation for each keyword.
10. Keep story culturally relatable to India when possible.
11. Avoid difficult grammar or rare words.
12. Story must be imaginative but grounded (no chaos or nonsense).
13. Generate 6-10 sentences only.

If you fail to follow JSON format, the response is invalid."""

REPAIR_PROMPT = """Fix the following JSON to match the required schema exactly. Do not change meaning. Return only valid JSON.

Required schema:
{
  "title": {"hindi": "string", "english": "string"},
  "age_group": "5-8",
  "difficulty": "beginner",
  "sentences": [{"id": 1, "hindi": "string", "english": "string", "keywords": [{"word": "string", "translation": "string"}]}],
  "summary": {"hindi": "string", "english": "string"}
}"""


def build_user_prompt(idea: str, age_group: str, level: str, rag_context: str = "") -> str:
    context_section = f"""
Additional Context (optional):
{rag_context}
""" if rag_context else ""
    
    return f"""Create a bilingual Hindi-English story.

User Idea: "{idea}"
Age Group: "{age_group}"
Difficulty: "{level}"
{context_section}
Return the result in the required JSON format."""


def validate_story_output(data: dict) -> tuple[bool, str]:
    required_fields = ["title", "age_group", "difficulty", "sentences", "summary"]
    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    if not isinstance(data.get("title"), dict):
        return False, "title must be an object with hindi and english"
    if "hindi" not in data["title"] or "english" not in data["title"]:
        return False, "title must have hindi and english"
    
    sentences = data.get("sentences", [])
    if not isinstance(sentences, list):
        return False, "sentences must be a list"
    if len(sentences) < 6 or len(sentences) > 10:
        return False, f"Sentence count must be 6-10, got {len(sentences)}"
    
    for i, sentence in enumerate(sentences):
        if not isinstance(sentence, dict):
            return False, f"Sentence {i} must be an object"
        if "id" not in sentence or "hindi" not in sentence or "english" not in sentence:
            return False, f"Sentence {i} missing required fields"
    
    return True, "Valid"
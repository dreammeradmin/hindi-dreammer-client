from typing import Optional, List
import os


class RAGService:
    def __init__(self):
        self.context_cache = {}
        self.cultural_contexts = [
            "Indian villages with chai shops and temples",
            "Animals like elephants, monkeys, peacocks, and tigers",
            "Festivals like Diwali, Holi, and Durga Puja",
            "Common names like Raju, Ananya, Priya, and Rahul",
            "Food items like dosa, idli, chai, and lassi",
            "Places like the Himalayas, Kerala backwaters, and Rajasthani deserts",
            "Traditional clothing like sarees and dhotis",
            "Music and dance like classical Indian and Bollywood"
        ]

    async def retrieve_context(self, idea: str, user_preferences: Optional[dict] = None) -> str:
        idea_lower = idea.lower()
        
        if idea_lower in self.context_cache:
            return self.context_cache[idea_lower]
        
        relevant_contexts = self._find_relevant_contexts(idea)
        
        context_parts = []
        if user_preferences:
            age_group = user_preferences.get("age_group", "5-8")
            if age_group == "5-8":
                context_parts.append("Use simple words and short sentences. Keep the story under 6 sentences.")
            elif age_group == "8-10":
                context_parts.append("Can use slightly more complex sentences. Story can be 8 sentences.")
            else:
                context_parts.append("Story can be more detailed. Up to 10 sentences allowed.")
        
        if relevant_contexts:
            context_parts.append(f"Incorporate these cultural elements when appropriate: {', '.join(relevant_contexts)}")
        
        result = "\n".join(context_parts) if context_parts else ""
        
        self.context_cache[idea_lower] = result
        
        return result

    def _find_relevant_contexts(self, idea: str) -> List[str]:
        relevant = []
        idea_lower = idea.lower()
        
        context_keywords = {
            "animals": ["animal", "jungle", "forest", "pet", "dog", "cat", "bird"],
            "food": ["food", "eat", "cook", "kitchen", "meal", "dinner", "lunch", "breakfast"],
            "family": ["family", "mother", "father", "brother", "sister", "grandma", "grandpa", "home"],
            "festival": ["festival", "celebrate", "diwali", "holi", "party", "dance"],
            "adventure": ["adventure", "travel", "trip", "journey", "explore", "discover"],
            "nature": ["nature", "tree", "flower", "rain", "mountain", "river", "ocean"],
            "school": ["school", "teacher", "friend", "class", "study", "learn"],
            "magic": ["magic", "magical", "wonder", "wish", "dream", "enchanted"]
        }
        
        for context_name, keywords in context_keywords.items():
            if any(kw in idea_lower for kw in keywords):
                relevant.append(self._get_context_for_theme(context_name))
        
        if not relevant and len(relevant) < 2:
            import random
            relevant.extend(random.sample(self.cultural_contexts, min(2, len(self.cultural_contexts))))
        
        return relevant[:3]

    def _get_context_for_theme(self, theme: str) -> str:
        theme_contexts = {
            "animals": "Indian animals and jungle settings",
            "food": "Indian cuisine and kitchen scenes",
            "family": "Indian family dynamics and values",
            "festival": "Indian festivals and celebrations",
            "adventure": "Adventures across India",
            "nature": "Indian landscapes and seasons",
            "school": "School life in India",
            "magic": "Magical elements from Indian folklore"
        }
        return theme_contexts.get(theme, "Indian cultural setting")

    async def embed_idea(self, idea: str) -> List[float]:
        import hashlib
        hash_object = hashlib.md5(idea.encode())
        hash_digest = hash_object.digest()
        
        return [b / 255.0 for b in hash_digest[:32]]

    async def find_similar_ideas(self, idea: str, limit: int = 5) -> List[dict]:
        return []

    async def add_to_knowledge_base(self, idea: str, story_output: dict):
        pass

    async def clear_cache(self):
        self.context_cache = {}
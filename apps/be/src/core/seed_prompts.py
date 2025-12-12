from typing import List
from src.util.storage import save_seed_prompt, load_all_seed_prompts

def load_seed_prompts() -> List[dict]:
    """Load seed prompts from storage."""
    return load_all_seed_prompts()

def add_seed_prompt(title: str, content: str) -> dict:
    """Add a new seed prompt."""
    
    new_prompt = {
        "title": title,
        "content": content
    }
    
    # ID generation is handled by save_seed_prompt using the title
    save_seed_prompt(new_prompt)
    return new_prompt


"""Storage utility for tool configurations and seed prompts.

This module provides a simple abstraction over the storage layer,
making it easy to switch between different storage backends (file, database, etc.).
"""
import json
import sys
from pathlib import Path
from typing import List, Dict, Optional, Literal

# Storage configuration
BASE_STORAGE_DIR = Path(__file__).parent.parent.parent
STORAGE_DIR = BASE_STORAGE_DIR / "tools_config"
PROMPTS_DIR = BASE_STORAGE_DIR / "seed_prompts"

STORAGE_DIR.mkdir(exist_ok=True)
PROMPTS_DIR.mkdir(exist_ok=True)

EntityType = Literal["tool", "prompt"]

def _get_storage_path(entity_type: EntityType) -> Path:
    return STORAGE_DIR if entity_type == "tool" else PROMPTS_DIR

def _get_id_field(entity_type: EntityType) -> str:
    return "name" if entity_type == "tool" else "title"

def _sanitize_filename(name: str) -> str:
    """Sanitize string to be used as filename."""
    return "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name).strip().replace(' ', '_').lower()

def save_item(entity_type: EntityType, data: Dict) -> bool:
    """
    Save an item (tool or prompt) to storage.
    
    Args:
        entity_type: "tool" or "prompt"
        data: Dictionary containing data. Must have 'name' for tools or 'title' for prompts.
        
    Returns:
        True if saved successfully, False otherwise
    """
    try:
        id_field = _get_id_field(entity_type)
        item_id = data.get(id_field)
        
        if not item_id:
            raise ValueError(f"{entity_type} data must have a '{id_field}' field")
        
        # Sanitize ID for filename
        if entity_type == "prompt":
             # For prompts, we derive the ID/filename from the title
            filename = _sanitize_filename(item_id)
            # Ensure the derived ID is stored in the data for prompts
            data["id"] = filename
        else:
             # For tools, we use the name directly as it should be a valid identifier
            filename = item_id

        storage_path = _get_storage_path(entity_type)
        file_path = storage_path / f"{filename}.json"
        
        with open(file_path, "w") as f:
            json.dump(data, f, indent=2)
        
        return True
    except Exception as e:
        print(f"✗ Error saving {entity_type}: {e}", file=sys.stderr)
        return False

def load_item(entity_type: EntityType, item_id: str) -> Optional[Dict]:
    """
    Load a specific item from storage.
    
    Args:
        entity_type: "tool" or "prompt"
        item_id: ID/Name of the item to load
        
    Returns:
        Item dictionary or None if not found
    """
    try:
        storage_path = _get_storage_path(entity_type)
        # Handle filename generation logic if needed
        filename = item_id 
        if entity_type == "prompt" and " " in item_id: # Assuming item_id passed is the title? Or the ID?
            # Ideally load_item is called with the ID (filename stem). 
            # If passed title, we try to sanitize. But generally we should pass ID.
            filename = _sanitize_filename(item_id)

        file_path = storage_path / f"{filename}.json"
        
        if not file_path.exists():
            return None
        
        with open(file_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"✗ Error loading {entity_type} '{item_id}': {e}", file=sys.stderr)
        return None

def load_all_items(entity_type: EntityType) -> List[Dict]:
    """
    Load all items of a type from storage.
    
    Args:
        entity_type: "tool" or "prompt"
        
    Returns:
        List of item dictionaries
    """
    items = []
    storage_path = _get_storage_path(entity_type)
    
    try:
        for file_path in storage_path.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)
                    items.append(data)
            except Exception as e:
                print(f"✗ Error loading {entity_type} from {file_path}: {e}", file=sys.stderr)
                continue
        
        return items
    except Exception as e:
        print(f"✗ Error scanning {entity_type}s: {e}", file=sys.stderr)
        return []

def delete_item(entity_type: EntityType, item_id: str) -> bool:
    """
    Delete an item from storage.
    
    Args:
        entity_type: "tool" or "prompt"
        item_id: ID/Name of the item to delete
        
    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        storage_path = _get_storage_path(entity_type)
        file_path = storage_path / f"{item_id}.json"
        
        if file_path.exists():
            file_path.unlink()
            return True
        
        return False
    except Exception as e:
        print(f"✗ Error deleting {entity_type} '{item_id}': {e}", file=sys.stderr)
        return False

def item_exists(entity_type: EntityType, item_id: str) -> bool:
    """
    Check if an item exists in storage.
    
    Args:
        entity_type: "tool" or "prompt"
        item_id: ID/Name of the item to check
        
    Returns:
        True if item exists, False otherwise
    """
    storage_path = _get_storage_path(entity_type)
    file_path = storage_path / f"{item_id}.json"
    return file_path.exists()

# Backward compatibility wrappers
def save_tool_config(tool_config: Dict) -> bool:
    return save_item("tool", tool_config)

def load_tool_config(tool_name: str) -> Optional[Dict]:
    return load_item("tool", tool_name)

def load_all_tool_configs() -> List[Dict]:
    return load_all_items("tool")

def delete_tool_config(tool_name: str) -> bool:
    return delete_item("tool", tool_name)

def tool_exists(tool_name: str) -> bool:
    return item_exists("tool", tool_name)

def save_seed_prompt(prompt_data: Dict) -> bool:
    return save_item("prompt", prompt_data)

def load_all_seed_prompts() -> List[Dict]:
    return load_all_items("prompt")

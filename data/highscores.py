import json
import os
from datetime import datetime

HIGHSCORES_FILE = 'highscores.json'

def init_highscores():
    """Initialize highscores file if it doesn't exist"""
    if not os.path.exists(HIGHSCORES_FILE):
        highscores = {
            'mathematics': [],
            'physics': [],
            'sport': [],
            'chemistry': []
        }
        save_highscores_to_file(highscores)

def load_highscores():
    """Load highscores from file"""
    try:
        init_highscores()
        with open(HIGHSCORES_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f'Error loading highscores: {e}')
        return {
            'mathematics': [],
            'physics': [],
            'sport': [],
            'chemistry': []
        }

def save_highscores_to_file(highscores):
    """Save highscores to file"""
    try:
        with open(HIGHSCORES_FILE, 'w') as f:
            json.dump(highscores, f, indent=2)
    except Exception as e:
        print(f'Error saving highscores: {e}')

def save_highscores(highscores):
    """Save highscores to file (alias for save_highscores_to_file)"""
    save_highscores_to_file(highscores)

def add_highscore(category_id, name, score):
    """Add a new highscore"""
    highscores = load_highscores()
    
    if category_id not in highscores:
        highscores[category_id] = []
    
    highscores[category_id].append({
        'name': name,
        'score': score,
        'categoryId': category_id,
        'date': datetime.now().isoformat()
    })
    
    # Sort by score descending
    highscores[category_id].sort(key=lambda x: x['score'], reverse=True)
    
    # Keep only top 10
    highscores[category_id] = highscores[category_id][:10]
    
    save_highscores_to_file(highscores)

def get_highscores(category_id, limit=10):
    """Get highscores for a category"""
    highscores = load_highscores()
    
    if category_id in highscores:
        return highscores[category_id][:limit]
    return []

def get_all_highscores(limit=10):
    """Get all highscores"""
    highscores = load_highscores()
    all_scores = []
    
    for category_id, scores in highscores.items():
        all_scores.extend(scores)
    
    # Sort by score descending
    all_scores.sort(key=lambda x: x['score'], reverse=True)
    
    return all_scores[:limit]

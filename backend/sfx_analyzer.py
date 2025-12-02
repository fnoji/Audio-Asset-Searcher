import torch
from transformers import ClapModel, ClapProcessor
import librosa
import numpy as np

# Load model and processor
# Using the 'fused' model for better accuracy
MODEL_NAME = "laion/clap-htsat-fused"
try:
    model = ClapModel.from_pretrained(MODEL_NAME)
    processor = ClapProcessor.from_pretrained(MODEL_NAME)
    HAS_CLAP = True
except Exception as e:
    print(f"Failed to load CLAP model: {e}")
    HAS_CLAP = False
    model = None
    processor = None

# Predefined candidate labels for SFX classification
# Expanded list for game development context
CANDIDATE_LABELS = [
    # Impacts & Hits
    "wood impact", "metal impact", "concrete impact", "glass shatter", "flesh hit", "punch", "kick", "body fall",
    
    # Weapons & Combat
    "gunshot", "rifle fire", "pistol fire", "laser shot", "explosion", "sword swing", "sword clash", "knife stab", "arrow whoosh",
    
    # Movement
    "footsteps on wood", "footsteps on concrete", "footsteps on grass", "footsteps on metal", "jump", "land", "running", "walking", "cloth rustle",
    
    # Magic & Elements
    "fire burn", "water splash", "water flow", "wind blowing", "thunder", "rain", "ice crack", "electric spark", "magic spell", "energy beam",
    
    # UI & System
    "ui click", "ui hover", "ui confirm", "ui error", "ui notification", "retro game sound",
    
    # Ambient & Environment
    "ambient noise", "city traffic", "forest nature", "room tone", "machine hum", "computer fan", "alarm", "siren",
    
    # Vocals
    "male grunt", "female grunt", "scream", "laugh", "breathing", "monster roar", "robot voice", "crowd cheering"
]

def analyze_sfx(file_path: str):
    """
    Analyzes an audio file using CLAP and returns the most likely labels.
    """
    if not HAS_CLAP:
        return "Error: CLAP model not loaded."

    try:
        # Load audio
        audio, sample_rate = librosa.load(file_path, sr=48000) # CLAP expects 48kHz usually
        
        # Prepare inputs
        inputs = processor(audios=audio, return_tensors="pt", sampling_rate=48000)
        text_inputs = processor(text=CANDIDATE_LABELS, return_tensors="pt", padding=True)
        
        # Inference
        with torch.no_grad():
            outputs = model(**inputs, **text_inputs)
        
        # Calculate similarity
        logits_per_audio = outputs.logits_per_audio
        probs = logits_per_audio.softmax(dim=1)
        
        # Get top 3 labels
        top_probs, top_indices = probs.topk(3)
        
        results = []
        for score, idx in zip(top_probs[0], top_indices[0]):
            label = CANDIDATE_LABELS[idx]
            results.append(f"{label} ({score:.2f})")
            
        return ", ".join(results)

    except Exception as e:
        print(f"SFX Analysis error: {e}")
        return f"Error: {str(e)}"

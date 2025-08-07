import requests
from typing import Optional
from app.models.soundcard import SoundCard

API_URL = "https://audioenhancer.ai/tools/music-mastering/"

def master_audio(file_path: str) -> Optional[str]:
    """
    Master audio file using Audioenhancer.ai API
    
    Args:
        file_path: Path to the audio file to be mastered
        
    Returns:
        URL of the mastered audio file or None if mastering fails
    """
    try:
        with open(file_path, "rb") as audio_file:
            files = {"file": audio_file}
            response = requests.post(API_URL, files=files)
            response.raise_for_status()
            
            # Extract mastered file URL from response
            result = response.json()
            return result.get("mastered_file_url")
            
    except Exception as e:
        print(f"Error mastering audio: {e}")
        return None

def enhance_sound_card(sound_card: SoundCard) -> SoundCard:
    """
    Enhance SoundCard with mastered audio URL as specified in the task
    
    Args:
        sound_card: SoundCard instance to enhance
        
    Returns:
        Enhanced SoundCard with mastered_audio_url
    """
    mastered_url = master_audio(sound_card.audio_path)
    sound_card.mastered_audio_url = mastered_url
    return sound_card

def enhance_audio_response(audio_data: dict) -> dict:
    """
    Enhance the audio response with mastered audio URL
    
    Args:
        audio_data: Dictionary containing audio file paths and metadata
        
    Returns:
        Enhanced dictionary with mastered audio URL
    """
    # Get the fx (processed) audio path for mastering
    fx_path = audio_data.get("fx", "").replace("/static/", "app/uploads/")
    
    if fx_path and fx_path.endswith(".wav"):
        mastered_url = master_audio(fx_path)
        if mastered_url:
            audio_data["mastered"] = mastered_url
        else:
            audio_data["mastered"] = None
            audio_data["mastering_error"] = "Failed to master audio"
    
    return audio_data

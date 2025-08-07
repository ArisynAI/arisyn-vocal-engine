"""
Audio processor module for applying FX effects to audio files.
"""

import os
import tempfile
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
import uuid
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def apply_fx_effects(audio_path: str, fx_preset: str = "default") -> str:
    """
    Apply FX effects to an audio file based on the selected preset.
    
    Args:
        audio_path: Path to the input audio file
        fx_preset: Name of the FX preset to apply
        
    Returns:
        Path to the processed audio file
        
    Raises:
        Exception: If audio processing fails
    """
    try:
        # Validate input file exists
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Load audio file
        logger.info(f"Loading audio file: {audio_path}")
        audio_data, sample_rate = librosa.load(audio_path, sr=None)
        
        # Apply FX based on preset
        logger.info(f"Applying FX preset: {fx_preset}")
        processed_audio = _apply_preset_effects(audio_data, sample_rate, fx_preset)
        
        # Generate output filename
        output_filename = f"processed_{uuid.uuid4().hex[:8]}.wav"
        output_path = os.path.join(tempfile.gettempdir(), output_filename)
        
        # Save processed audio
        sf.write(output_path, processed_audio, sample_rate)
        logger.info(f"Processed audio saved to: {output_path}")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Error processing audio: {str(e)}")
        raise Exception(f"Failed to apply FX effects: {str(e)}")

def _apply_preset_effects(audio: np.ndarray, sr: int, preset: str) -> np.ndarray:
    """
    Apply specific FX preset to audio data.
    
    Args:
        audio: Audio data as numpy array
        sr: Sample rate
        preset: Preset name
        
    Returns:
        Processed audio data
    """
    processed = audio.copy()
    
    if preset == "default":
        # Light enhancement with gentle compression
        processed = _apply_compression(processed, ratio=2.0, threshold=-20)
        processed = _apply_eq_enhancement(processed, sr)
        
    elif preset == "professional":
        # Multi-stage professional processing
        processed = _apply_compression(processed, ratio=4.0, threshold=-18)
        processed = _apply_eq_enhancement(processed, sr, boost=3.0)
        processed = _apply_saturation(processed, drive=0.3)
        processed = _apply_limiting(processed, threshold=0.95)
        
    elif preset == "vocal_enhancer":
        # Vocal-focused enhancement
        processed = _apply_vocal_enhancement(processed, sr)
        processed = _apply_compression(processed, ratio=3.0, threshold=-20)
        processed = _apply_presence_boost(processed, sr)
        
    elif preset == "warm_tube":
        # Warm tube saturation
        processed = _apply_saturation(processed, drive=0.5, warmth=True)
        processed = _apply_compression(processed, ratio=2.5, threshold=-22)
        
    elif preset == "crystal_clear":
        # Crystal clear with de-essing
        processed = _apply_de_essing(processed, sr)
        processed = _apply_presence_boost(processed, sr, frequency=5000)
        processed = _apply_compression(processed, ratio=2.0, threshold=-24)
        
    elif preset == "vintage_vibe":
        # Vintage processing
        processed = _apply_vintage_processing(processed, sr)
        processed = _apply_saturation(processed, drive=0.4)
        
    else:
        # Unknown preset, apply default
        logger.warning(f"Unknown preset '{preset}', applying default")
        processed = _apply_compression(processed, ratio=2.0, threshold=-20)
    
    return processed

def _apply_compression(audio: np.ndarray, ratio: float = 3.0, threshold: float = -20) -> np.ndarray:
    """Apply dynamic range compression."""
    # Convert to dB
    audio_db = 20 * np.log10(np.abs(audio) + 1e-10)
    
    # Apply compression
    compressed_db = np.where(
        audio_db > threshold,
        threshold + (audio_db - threshold) / ratio,
        audio_db
    )
    
    # Convert back to linear
    compressed = np.sign(audio) * (10 ** (compressed_db / 20))
    return compressed

def _apply_eq_enhancement(audio: np.ndarray, sr: int, boost: float = 2.0) -> np.ndarray:
    """Apply EQ enhancement for presence."""
    try:
        from scipy import signal
        
        # High shelf filter for brightness
        nyquist = sr / 2
        high_freq = 3000 / nyquist
        
        # Design filter
        b, a = signal.butter(2, high_freq, btype='highpass')
        high_content = signal.filtfilt(b, a, audio)
        
        # Mix back with original
        enhanced = audio + (high_content * boost * 0.1)
        return enhanced
    except ImportError:
        logger.warning("scipy not available, skipping EQ enhancement")
        return audio

def _apply_saturation(audio: np.ndarray, drive: float = 0.3, warmth: bool = False) -> np.ndarray:
    """Apply saturation/distortion effect."""
    # Soft clipping with tanh
    driven = np.tanh(audio * (1 + drive))
    
    if warmth:
        # Add even harmonics for warmth
        driven = driven * 0.9 + np.tanh(driven * 2) * 0.1
    
    return driven * 0.95  # Slight gain reduction

def _apply_limiting(audio: np.ndarray, threshold: float = 0.95) -> np.ndarray:
    """Apply brick-wall limiting."""
    limited = np.clip(audio, -threshold, threshold)
    return limited

def _apply_vocal_enhancement(audio: np.ndarray, sr: int) -> np.ndarray:
    """Enhance vocal frequencies."""
    try:
        from scipy import signal
        
        # Focus on vocal frequency range (100Hz - 5kHz)
        nyquist = sr / 2
        low_freq = 100 / nyquist
        high_freq = 5000 / nyquist
        
        # Bandpass filter
        b, a = signal.butter(2, [low_freq, high_freq], btype='bandpass')
        vocal_range = signal.filtfilt(b, a, audio)
        
        # Enhance and mix back
        enhanced = audio * 0.7 + vocal_range * 0.3
        return enhanced
    except ImportError:
        logger.warning("scipy not available, skipping vocal enhancement")
        return audio

def _apply_presence_boost(audio: np.ndarray, sr: int, frequency: float = 4000) -> np.ndarray:
    """Boost presence frequencies."""
    try:
        from scipy import signal
        
        # Create presence filter
        nyquist = sr / 2
        presence_freq = frequency / nyquist
        
        b, a = signal.butter(2, [presence_freq * 0.8, min(presence_freq * 1.2, 0.99)], btype='bandpass')
        presence = signal.filtfilt(b, a, audio)
        
        # Mix back
        boosted = audio + (presence * 0.2)
        return boosted
    except ImportError:
        logger.warning("scipy not available, skipping presence boost")
        return audio

def _apply_de_essing(audio: np.ndarray, sr: int) -> np.ndarray:
    """Reduce sibilance in audio."""
    try:
        from scipy import signal
        
        # Target sibilance frequencies (5-10kHz)
        nyquist = sr / 2
        sib_low = 5000 / nyquist
        sib_high = min(10000 / nyquist, 0.99)
        
        # Extract sibilance
        b, a = signal.butter(2, [sib_low, sib_high], btype='bandpass')
        sibilance = signal.filtfilt(b, a, audio)
        
        # Detect high sibilance and reduce
        sib_envelope = np.abs(sibilance)
        threshold = np.percentile(sib_envelope, 90)
        reduction = np.where(sib_envelope > threshold, 0.5, 1.0)
        
        # Apply reduction
        de_essed = audio - sibilance + (sibilance * reduction)
        return de_essed
    except ImportError:
        logger.warning("scipy not available, skipping de-essing")
        return audio

def _apply_vintage_processing(audio: np.ndarray, sr: int) -> np.ndarray:
    """Apply vintage-style processing."""
    try:
        from scipy import signal
        
        # High-frequency roll-off for vintage warmth
        nyquist = sr / 2
        cutoff = 12000 / nyquist
        
        b, a = signal.butter(2, cutoff, btype='lowpass')
        vintage = signal.filtfilt(b, a, audio)
        
        # Add subtle tape saturation
        vintage = np.tanh(vintage * 1.1) * 0.95
        
        return vintage
    except ImportError:
        logger.warning("scipy not available, using basic vintage processing")
        # Fallback: just apply saturation
        return np.tanh(audio * 1.1) * 0.95

# Utility functions
def get_audio_info(audio_path: str) -> Dict[str, Any]:
    """Get information about an audio file."""
    try:
        info = sf.info(audio_path)
        return {
            "duration": info.duration,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "format": info.format,
            "subtype": info.subtype
        }
    except Exception as e:
        logger.error(f"Error getting audio info: {str(e)}")
        return {}

def validate_audio_file(audio_path: str) -> bool:
    """Validate if a file is a valid audio file."""
    try:
        sf.info(audio_path)
        return True
    except Exception:
        return False

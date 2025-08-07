from typing import Optional
from dataclasses import dataclass

@dataclass
class SoundCard:
    """
    Represents a processed audio file with original, effects, and mastered versions
    """
    id: str
    original_filename: str
    audio_path: str
    raw_url: str
    fx_url: str
    mastered_audio_url: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SoundCard':
        """Create SoundCard from dictionary data"""
        return cls(
            id=data.get('id', ''),
            original_filename=data.get('original_filename', ''),
            audio_path=data.get('audio_path', ''),
            raw_url=data.get('raw', ''),
            fx_url=data.get('fx', ''),
            mastered_audio_url=data.get('mastered')
        )
    
    def to_dict(self) -> dict:
        """Convert SoundCard to dictionary"""
        return {
            'id': self.id,
            'original_filename': self.original_filename,
            'audio_path': self.audio_path,
            'raw': self.raw_url,
            'fx': self.fx_url,
            'mastered': self.mastered_audio_url
        }

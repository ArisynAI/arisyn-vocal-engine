import librosa
import numpy as np
from typing import Dict, List, Tuple
from pydantic import BaseModel
from app.core.hrm import HRMEngine
from app.core.soundcard import SoundCard

class ChainParams(BaseModel):
    eq_profile: List[Tuple[float, float]]
    compression: Dict[str, float]
    effects: List[str]
    pitch_algo: Dict[str, float]

class ChainFinder:
    def __init__(self, hrm: HRMEngine):
        self.hrm = hrm

    async def analyze(self, audio_path: str) -> ChainParams:
        y, sr = librosa.load(audio_path, sr=None, mono=False)
        features = self._extract_vocal_features(y, sr)
        chain = await self.hrm.reason(features)
        return ChainParams(**chain)

    def _extract_vocal_features(self, y: np.ndarray, sr: int) -> Dict:
        vocal = y
        spectral_centroid = librosa.feature.spectral_centroid(y=vocal, sr=sr)
        rolloff = librosa.feature.spectral_rolloff(y=vocal, sr=sr)
        mfcc = librosa.feature.mfcc(y=vocal, sr=sr, n_mfcc=13)
        chroma = librosa.feature.chroma_stft(y=vocal, sr=sr)
        rms = librosa.feature.rms(y=vocal)
        zero_crossing = librosa.feature.zero_crossing_rate(vocal)
        return {
            "spectral_centroid": float(np.mean(spectral_centroid)),
            "rolloff_85": float(np.mean(rolloff)),
            "mfcc_mean": mfcc.mean(axis=1).tolist(),
            "chroma_std": chroma.std(axis=1).tolist(),
            "rms_mean": float(np.mean(rms)),
            "zcr_mean": float(np.mean(zero_crossing)),
        }

    def build_soundcard(self, params: ChainParams) -> SoundCard:
        sc = SoundCard(name="ChainFinder-Preset")
        for freq, gain in params.eq_profile:
            sc.add_plugin("eq", {"freq": freq, "gain": gain, "q": 1.0})
        sc.add_plugin("compressor", params.compression)
        for fx in params.effects:
            sc.add_plugin(fx, {})
        sc.add_plugin("pitch_correction", params.pitch_algo)
        return sc

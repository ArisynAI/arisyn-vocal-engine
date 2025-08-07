"""
Test cases for audio processor module.
"""

import unittest
import tempfile
import os
import numpy as np
import soundfile as sf
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.audio_processor import (
    apply_fx_effects,
    get_audio_info,
    validate_audio_file,
    _apply_compression,
    _apply_saturation
)

class TestAudioProcessor(unittest.TestCase):
    """Test suite for audio processor functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a test audio file
        self.test_dir = tempfile.mkdtemp()
        self.test_audio_path = os.path.join(self.test_dir, "test.wav")
        
        # Generate test audio (1 second sine wave)
        sample_rate = 44100
        duration = 1.0
        frequency = 440  # A4 note
        t = np.linspace(0, duration, int(sample_rate * duration))
        audio_data = 0.5 * np.sin(2 * np.pi * frequency * t)
        
        # Save test audio
        sf.write(self.test_audio_path, audio_data, sample_rate)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.test_audio_path):
            os.unlink(self.test_audio_path)
        if os.path.exists(self.test_dir):
            os.rmdir(self.test_dir)
    
    def test_apply_fx_effects_default(self):
        """Test applying default FX effects."""
        try:
            processed_path = apply_fx_effects(self.test_audio_path, "default")
            self.assertTrue(os.path.exists(processed_path))
            
            # Verify output is valid audio
            self.assertTrue(validate_audio_file(processed_path))
            
            # Clean up
            os.unlink(processed_path)
        except Exception as e:
            self.fail(f"Failed to apply default effects: {str(e)}")
    
    def test_apply_fx_effects_professional(self):
        """Test applying professional FX preset."""
        try:
            processed_path = apply_fx_effects(self.test_audio_path, "professional")
            self.assertTrue(os.path.exists(processed_path))
            
            # Verify output is valid audio
            self.assertTrue(validate_audio_file(processed_path))
            
            # Clean up
            os.unlink(processed_path)
        except Exception as e:
            self.fail(f"Failed to apply professional effects: {str(e)}")
    
    def test_invalid_file_path(self):
        """Test handling of invalid file path."""
        with self.assertRaises(Exception):
            apply_fx_effects("nonexistent_file.wav", "default")
    
    def test_get_audio_info(self):
        """Test getting audio file information."""
        info = get_audio_info(self.test_audio_path)
        self.assertIsInstance(info, dict)
        self.assertIn("sample_rate", info)
        self.assertIn("duration", info)
        self.assertIn("channels", info)
        
        # Verify values
        self.assertEqual(info["sample_rate"], 44100)
        self.assertAlmostEqual(info["duration"], 1.0, places=1)
    
    def test_validate_audio_file(self):
        """Test audio file validation."""
        # Valid audio file
        self.assertTrue(validate_audio_file(self.test_audio_path))
        
        # Invalid file
        invalid_path = os.path.join(self.test_dir, "invalid.txt")
        with open(invalid_path, "w") as f:
            f.write("Not an audio file")
        
        self.assertFalse(validate_audio_file(invalid_path))
        os.unlink(invalid_path)
    
    def test_compression(self):
        """Test compression effect."""
        # Create test signal
        test_signal = np.array([0.1, 0.5, 0.8, 1.0, 0.8, 0.5, 0.1])
        
        # Apply compression
        compressed = _apply_compression(test_signal, ratio=2.0, threshold=-20)
        
        # Verify compression was applied
        self.assertIsInstance(compressed, np.ndarray)
        self.assertEqual(len(compressed), len(test_signal))
    
    def test_saturation(self):
        """Test saturation effect."""
        # Create test signal
        test_signal = np.array([0.1, 0.5, 0.8, 1.0, 0.8, 0.5, 0.1])
        
        # Apply saturation
        saturated = _apply_saturation(test_signal, drive=0.5)
        
        # Verify saturation was applied
        self.assertIsInstance(saturated, np.ndarray)
        self.assertEqual(len(saturated), len(test_signal))
        
        # Test with warmth
        warm_saturated = _apply_saturation(test_signal, drive=0.5, warmth=True)
        self.assertIsInstance(warm_saturated, np.ndarray)
    
    def test_all_presets(self):
        """Test all available presets."""
        presets = [
            "default",
            "professional",
            "vocal_enhancer",
            "warm_tube",
            "crystal_clear",
            "vintage_vibe"
        ]
        
        for preset in presets:
            with self.subTest(preset=preset):
                try:
                    processed_path = apply_fx_effects(self.test_audio_path, preset)
                    self.assertTrue(os.path.exists(processed_path))
                    self.assertTrue(validate_audio_file(processed_path))
                    os.unlink(processed_path)
                except Exception as e:
                    self.fail(f"Failed to apply preset '{preset}': {str(e)}")

def run_tests():
    """Run all tests and return results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestAudioProcessor)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()

if __name__ == "__main__":
    unittest.main()

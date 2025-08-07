import pytest
from unittest.mock import patch, mock_open, MagicMock
from app.services.ai_mastering import master_audio, enhance_sound_card
from app.models.soundcard import SoundCard


class TestMasterAudio:
    """Tests for the master_audio function"""
    
    @patch('app.services.ai_mastering.requests.post')
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake audio data")
    def test_master_audio_success(self, mock_file, mock_post):
        """Test successful audio mastering"""
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {"mastered_file_url": "https://audioenhancer.ai/mastered/test.wav"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = master_audio("test_file.wav")
        
        assert result == "https://audioenhancer.ai/mastered/test.wav"
        mock_post.assert_called_once()
        mock_file.assert_called_once_with("test_file.wav", "rb")
    
    @patch('app.services.ai_mastering.requests.post')
    @patch('builtins.open', new_callable=mock_open)
    def test_master_audio_api_error(self, mock_file, mock_post):
        """Test API error handling"""
        # Mock API error
        mock_post.side_effect = Exception("API Error")
        
        result = master_audio("test_file.wav")
        
        assert result is None
        mock_post.assert_called_once()
    
    @patch('app.services.ai_mastering.requests.post')
    @patch('builtins.open', side_effect=FileNotFoundError)
    def test_master_audio_file_not_found(self, mock_file, mock_post):
        """Test file not found error handling"""
        result = master_audio("nonexistent_file.wav")
        
        assert result is None
        mock_post.assert_not_called()
    
    @patch('app.services.ai_mastering.requests.post')
    @patch('builtins.open', new_callable=mock_open)
    def test_master_audio_no_url_in_response(self, mock_file, mock_post):
        """Test response without mastered_file_url"""
        # Mock response without mastered_file_url
        mock_response = MagicMock()
        mock_response.json.return_value = {"error": "Processing failed"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = master_audio("test_file.wav")
        
        assert result is None


class TestEnhanceSoundCard:
    """Tests for the enhance_sound_card function"""
    
    @patch('app.services.ai_mastering.master_audio')
    def test_enhance_sound_card_success(self, mock_master_audio):
        """Test successful SoundCard enhancement"""
        # Mock successful mastering
        mock_master_audio.return_value = "https://audioenhancer.ai/mastered/test.wav"
        
        # Create test SoundCard
        sound_card = SoundCard(
            id="test_id",
            original_filename="test.wav",
            audio_path="app/uploads/test_fx.wav",
            raw_url="/static/test_raw.wav",
            fx_url="/static/test_fx.wav"
        )
        
        result = enhance_sound_card(sound_card)
        
        assert result.mastered_audio_url == "https://audioenhancer.ai/mastered/test.wav"
        assert result.id == "test_id"  # Other properties should remain unchanged
        mock_master_audio.assert_called_once_with("app/uploads/test_fx.wav")
    
    @patch('app.services.ai_mastering.master_audio')
    def test_enhance_sound_card_mastering_fails(self, mock_master_audio):
        """Test SoundCard enhancement when mastering fails"""
        # Mock failed mastering
        mock_master_audio.return_value = None
        
        # Create test SoundCard
        sound_card = SoundCard(
            id="test_id",
            original_filename="test.wav",
            audio_path="app/uploads/test_fx.wav",
            raw_url="/static/test_raw.wav",
            fx_url="/static/test_fx.wav"
        )
        
        result = enhance_sound_card(sound_card)
        
        assert result.mastered_audio_url is None
        assert result.id == "test_id"  # Other properties should remain unchanged
        mock_master_audio.assert_called_once_with("app/uploads/test_fx.wav")
    
    def test_sound_card_to_dict_with_mastered_url(self):
        """Test SoundCard to_dict method includes mastered URL"""
        sound_card = SoundCard(
            id="test_id",
            original_filename="test.wav",
            audio_path="app/uploads/test_fx.wav",
            raw_url="/static/test_raw.wav",
            fx_url="/static/test_fx.wav",
            mastered_audio_url="https://audioenhancer.ai/mastered/test.wav"
        )
        
        result = sound_card.to_dict()
        
        expected = {
            'id': 'test_id',
            'original_filename': 'test.wav',
            'audio_path': 'app/uploads/test_fx.wav',
            'raw': '/static/test_raw.wav',
            'fx': '/static/test_fx.wav',
            'mastered': 'https://audioenhancer.ai/mastered/test.wav'
        }
        
        assert result == expected

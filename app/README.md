# Arisyn Vocal Engine API v2.0.0

## 🎵 Advanced Vocal Processing with Real-Time FX Effects

The Arisyn Vocal Engine API provides comprehensive audio processing capabilities with multiple professional-grade FX presets for vocal enhancement and processing.

### ✨ Features

- **Real-Time Audio Processing**: Advanced FX effects processing with multiple presets
- **Professional Audio Quality**: Multi-stage processing with compression, EQ, and limiting
- **Multiple FX Presets**: 6 professional presets for different vocal styles
- **File Format Support**: WAV, MP3, M4A input formats
- **RESTful API**: Clean, documented API endpoints
- **Error Handling**: Comprehensive error handling and logging
- **Session Management**: Unique session IDs for audio processing workflows

### 🚀 Quick Start

#### Prerequisites

- Python 3.9+
- FastAPI
- uvicorn
- librosa
- soundfile
- numpy
- scipy (optional, for advanced processing)

#### Installation

```bash
# Navigate to project directory
cd /Users/arisynintelligence/arisyn-backend

# Activate virtual environment
source venv/bin/activate

# Start the server
cd ../app
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

#### Server Status

The server will start with comprehensive logging:

```
🚀 Arisyn Vocal Engine API starting up...
📁 Directory structure initialized
🎵 Audio processor: ✅ Available
✨ Arisyn API ready for vocal processing!
```

### 📚 API Documentation

#### Base URL
```
http://localhost:8000
```

#### Endpoints

##### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "Arisyn FastAPI server is running",
  "version": "2.0.0",
  "audio_processor": "available",
  "timestamp": "unique-session-id"
}
```

##### 2. System Information
```http
GET /system-info
```

**Response:**
```json
{
  "status": "active",
  "version": "2.0.0",
  "capabilities": {
    "audio_processing": true,
    "supported_formats": ["WAV", "MP3", "M4A"],
    "fx_presets": ["default", "professional", "vocal_enhancer", "warm_tube", "crystal_clear", "vintage_vibe"],
    "real_time_processing": true
  }
}
```

##### 3. Get FX Presets
```http
GET /presets
```

**Response:**
```json
{
  "status": "success",
  "presets": {
    "default": {
      "name": "Default Enhancement",
      "description": "Light enhancement with gentle compression"
    },
    "professional": {
      "name": "Professional",
      "description": "Multi-stage professional processing with compression, EQ, and limiting"
    },
    "vocal_enhancer": {
      "name": "Vocal Enhancer",
      "description": "Vocal-focused enhancement with presence boost"
    },
    "warm_tube": {
      "name": "Warm Tube",
      "description": "Warm tube saturation for vintage warmth"
    },
    "crystal_clear": {
      "name": "Crystal Clear",
      "description": "Crystal clear processing with de-essing"
    },
    "vintage_vibe": {
      "name": "Vintage Vibe",
      "description": "Vintage-style processing with character"
    }
  },
  "total_presets": 6,
  "audio_processor_available": true
}
```

##### 4. Audio Processing (Main Endpoint)
```http
POST /vocal-analysis/analyze
POST /analyze
```

**Parameters:**
- `file`: Audio file (multipart/form-data)
- `fx_preset`: FX preset name (form parameter, default: "default")

**Example Request:**
```bash
curl -X POST "http://localhost:8000/vocal-analysis/analyze" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@audio.wav" \
     -F "fx_preset=professional"
```

**Response:**
```json
{
  "status": "success",
  "session_id": "unique-session-id",
  "filename": "audio.wav",
  "fx_preset": "professional",
  "original_url": "/static/original/session-id.wav",
  "processed_url": "/static/processed/session-id.wav",
  "download_urls": {
    "original": "/static/original/session-id.wav",
    "processed": "/static/processed/session-id.wav"
  },
  "processing_info": {
    "status": "success",
    "processing": "completed",
    "fx_preset_applied": "professional",
    "audio_info": {
      "duration": 104.18,
      "sample_rate": 44100,
      "channels": 2,
      "format": "WAV",
      "subtype": "PCM_16"
    }
  }
}
```

##### 5. Get Audio Information
```http
GET /audio-info/{session_id}
```

##### 6. Delete Audio Session
```http
DELETE /audio/{session_id}
```

### 🎛️ FX Presets

#### 1. Default
- Light enhancement with gentle compression
- Suitable for general vocal improvement

#### 2. Professional
- Multi-stage professional processing
- Compression (4:1 ratio)
- EQ enhancement with 3dB boost
- Saturation with 0.3 drive
- Brick-wall limiting at 0.95

#### 3. Vocal Enhancer
- Vocal-focused enhancement
- Bandpass filtering (100Hz - 5kHz)
- Presence boost at 4kHz
- Compression (3:1 ratio)

#### 4. Warm Tube
- Warm tube saturation
- 0.5 drive with warmth characteristics
- Even harmonics for vintage sound
- Gentle compression (2.5:1 ratio)

#### 5. Crystal Clear
- Crystal clear processing
- De-essing for sibilance reduction
- Presence boost at 5kHz
- Light compression (2:1 ratio)

#### 6. Vintage Vibe
- Vintage-style processing
- High-frequency roll-off at 12kHz
- Tape saturation simulation
- Character-rich processing

### 🧪 Testing

#### Running Tests

```bash
cd /Users/arisynintelligence/arisyn-backend/arisyn/tests
python test_audio_processor.py
```

**Test Results:**
```
🧪 Running Arisyn Audio Processor Tests...
✨ Test Results:
   • Tests run: 9
   • Failures: 0
   • Errors: 0
   • Overall: ✅ PASSED
```

#### Test Coverage

- Default FX preset application
- Vocal enhancer FX preset
- All preset validation
- Audio quality preservation
- File format support
- Audio information extraction
- File validation
- Error handling
- Processing consistency

### 🏗️ Architecture

#### Directory Structure
```
app/
├── main.py                 # Main FastAPI application
├── audio/
│   ├── original/          # Uploaded original files
│   └── processed/         # FX processed files
├── static/                # Static file serving
└── README.md             # This documentation

arisyn-backend/arisyn/
├── backend/
│   ├── audio_processor.py # Audio FX processing engine
│   └── audio_processor_backup.py
├── api/
│   ├── route.py          # Route definitions
│   └── route_backup.py
└── tests/
    └── test_audio_processor.py # Comprehensive test suite
```

#### Key Components

1. **FastAPI Application** (`main.py`)
   - Main server application
   - Endpoint definitions
   - CORS middleware
   - Error handling
   - Logging configuration

2. **Audio Processor** (`backend/audio_processor.py`)
   - FX effects engine
   - Multiple preset implementations
   - Audio file validation
   - Quality preservation

3. **Test Suite** (`tests/test_audio_processor.py`)
   - Comprehensive testing
   - All preset validation
   - Quality assurance
   - Error handling verification

### 🔧 Configuration

#### Environment Variables

- `HOST`: Server host (default: 127.0.0.1)
- `PORT`: Server port (default: 8000)
- `LOG_LEVEL`: Logging level (default: INFO)

#### File Formats

**Supported Input Formats:**
- WAV (recommended)
- MP3
- M4A

**Output Format:**
- WAV (16-bit PCM, original sample rate)

### 🚨 Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid file or parameters
- **404 Not Found**: Session or endpoint not found
- **500 Internal Server Error**: Processing failures

All errors return structured JSON responses with detailed error messages.

### 📊 Performance

- **Processing Speed**: Real-time processing (typically < 5 seconds for 2-minute audio)
- **Memory Usage**: Optimized for efficient memory usage
- **Quality**: Professional-grade audio processing
- **Concurrent Requests**: Supports multiple simultaneous processing sessions

### 🔗 Frontend Integration

The API is designed for seamless frontend integration with:

- **CORS Support**: Configured for cross-origin requests
- **RESTful Design**: Clean, predictable API structure
- **JSON Responses**: Structured, consistent response format
- **File Serving**: Static file serving for audio playback
- **Session Management**: Unique session IDs for workflow tracking

### 📝 Changelog

#### v2.0.0 (Current)
- ✅ Integrated real-time FX effects processing
- ✅ Added 6 professional FX presets
- ✅ Comprehensive API documentation
- ✅ Full test coverage
- ✅ Error handling improvements
- ✅ Session management
- ✅ Static file serving
- ✅ Audio format validation

#### v1.0.0
- Basic FastAPI server
- Simple health check endpoints

### 🤝 Contributing

For development and contributions:

1. Fork the repository
2. Create a feature branch
3. Run tests: `python test_audio_processor.py`
4. Submit a pull request

### 📞 Support

For technical support or questions:
- Check the comprehensive test suite
- Review API documentation
- Examine server logs for debugging

---

**Arisyn Vocal Engine API** - Advanced vocal processing with professional-grade FX effects.

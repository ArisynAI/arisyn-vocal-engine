# Arisyn Audio Processing Backend

A robust audio processing API with real-time FX effects for vocal enhancement and audio mastering.

## Project Structure

```
arisyn/
│
├── api/
│   └── route.py              # FastAPI routes and endpoints
│
├── backend/
│   └── audio_processor.py    # Core audio processing logic
│
├── models/
│   └── fx_presets/          # FX preset configurations
│
├── tests/
│   └── test_audio_processor.py  # Unit tests
│
├── main.py                   # Main application entry point
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Features

### Available FX Presets

- **default** - Light enhancement with gentle compression
- **professional** - Multi-stage professional processing with compression, EQ, saturation, and limiting
- **vocal_enhancer** - Vocal-focused enhancement with frequency optimization
- **warm_tube** - Warm tube saturation with analog-style compression
- **crystal_clear** - Crystal clear processing with de-essing
- **vintage_vibe** - Vintage-style processing with tape saturation

### API Endpoints

- `GET /` - Welcome message and endpoint list
- `GET /health` - Health check endpoint
- `POST /analyze` - Process audio file with FX effects
- `GET /download/{filename}` - Download processed audio file
- `POST /batch-process` - Process multiple audio files
- `GET /docs` - Interactive API documentation (Swagger UI)

## Installation

1. **Clone the repository:**
```bash
cd arisyn
```

2. **Create a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Server

```bash
# From the arisyn directory
python main.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

### Processing Audio Files

**Using curl:**
```bash
# Process with default preset
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@your_audio.wav"

# Process with specific preset
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@your_audio.wav" \
  -F "fx_preset=professional"
```

**Using Python:**
```python
import requests

# Process audio file
with open("your_audio.wav", "rb") as f:
    response = requests.post(
        "http://localhost:8000/analyze",
        files={"file": f},
        data={"fx_preset": "vocal_enhancer"}
    )
    
print(response.json())
```

### Running Tests

```bash
# Run all tests
python -m pytest arisyn/tests/

# Run with verbose output
python -m pytest arisyn/tests/ -v

# Run specific test file
python arisyn/tests/test_audio_processor.py
```

## Supported Audio Formats

- WAV (.wav)
- MP3 (.mp3)
- M4A (.m4a)
- FLAC (.flac)
- OGG (.ogg)

## Error Handling

The API includes comprehensive error handling:

- File validation
- Format checking
- Processing error recovery
- Detailed error messages
- Automatic cleanup of temporary files

## Development

### Adding New FX Presets

Edit `backend/audio_processor.py` and add your preset to the `_apply_preset_effects` function:

```python
elif preset == "your_new_preset":
    # Your custom processing chain
    processed = _apply_compression(processed, ratio=3.0, threshold=-20)
    processed = _apply_eq_enhancement(processed, sr, boost=2.5)
    # Add more effects as needed
```

### Environment Variables

Create a `.env` file for configuration:

```env
DEBUG=true  # Enable detailed error messages
PORT=8000   # API port
HOST=0.0.0.0  # API host
```

## Troubleshooting

### ENOENT Error
If you encounter an ENOENT (file not found) error:
1. Ensure all directories exist
2. Check file permissions
3. Verify paths are correct

### Audio Processing Errors
- Ensure audio files are not corrupted
- Check supported formats
- Verify sufficient disk space for temporary files

### Missing Dependencies
If scipy is not available, some advanced filters will fallback to basic processing.

## License

Copyright (c) 2025 Arisyn AI

## Support

For issues or questions, please create an issue in the repository.

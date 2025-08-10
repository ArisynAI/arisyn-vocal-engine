from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import sys
import os
import tempfile
import shutil
import uuid
from pathlib import Path
import logging
from typing import Optional
import traceback

# Add the arisyn backend to the path for imports
sys.path.append('/Users/arisynintelligence/arisyn-backend/arisyn')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Arisyn Vocal Engine API",
    version="2.0.0",
    description="Advanced vocal processing with real-time FX effects"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure required directories exist
def ensure_dirs():
    """Ensure all required directories exist."""
    dirs_to_create = [
        "audio/original",
        "audio/processed", 
        "soundcards",
        "static/original",
        "static/processed"
    ]
    for dir_path in dirs_to_create:
        os.makedirs(dir_path, exist_ok=True)

# Initialize directories on startup
ensure_dirs()

# Import audio processor (with error handling)
try:
    from backend.audio_processor import apply_fx_effects, get_audio_info, validate_audio_file
    AUDIO_PROCESSOR_AVAILABLE = True
    logger.info("Audio processor loaded successfully")
except ImportError as e:
    logger.warning(f"Audio processor not available: {e}")
    AUDIO_PROCESSOR_AVAILABLE = False

# Mount static files for serving audio
try:
    app.mount("/static/original", StaticFiles(directory="audio/original"), name="original_audio")
    app.mount("/static/processed", StaticFiles(directory="audio/processed"), name="processed_audio")
    app.mount("/download", StaticFiles(directory="soundcards"), name="soundcards")
except Exception as e:
    logger.warning(f"Could not mount static files: {e}")

@app.get("/")
async def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Arisyn Backend is running",
        "version": "2.0.0",
        "status": "active",
        "features": {
            "audio_processing": AUDIO_PROCESSOR_AVAILABLE,
            "fx_effects": AUDIO_PROCESSOR_AVAILABLE,
            "real_time_processing": AUDIO_PROCESSOR_AVAILABLE
        }
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint."""
    return {
        "status": "healthy",
        "message": "Arisyn FastAPI server is running",
        "version": "2.0.0",
        "audio_processor": "available" if AUDIO_PROCESSOR_AVAILABLE else "unavailable",
        "timestamp": str(uuid.uuid4())
    }

@app.post("/analyze")
@app.post("/vocal-analysis/analyze")
async def analyze_audio(
    file: UploadFile = File(...),
    fx_preset: str = Form("default")
):
    """
    Main endpoint for vocal analysis with FX effects processing.
    
    Supports multiple FX presets:
    - default: Light enhancement
    - professional: Multi-stage processing
    - vocal_enhancer: Vocal-focused enhancement
    - warm_tube: Warm tube saturation
    - crystal_clear: Crystal clear with de-essing
    - vintage_vibe: Vintage processing
    """
    try:
        ensure_dirs()
        
        # Generate unique ID for this processing session
        session_id = str(uuid.uuid4())
        original_path = f"audio/original/{session_id}.wav"
        processed_path = f"audio/processed/{session_id}.wav"
        
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Save uploaded file
        try:
            with open(original_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            logger.info(f"File saved: {original_path}")
        except Exception as e:
            logger.error(f"Failed to save file: {e}")
            raise HTTPException(status_code=500, detail=f"File save failed: {str(e)}")
        
        # Validate audio file
        if AUDIO_PROCESSOR_AVAILABLE:
            try:
                if not validate_audio_file(original_path):
                    raise HTTPException(status_code=400, detail="Invalid audio file format")
                
                # Get audio information
                audio_info = get_audio_info(original_path)
                logger.info(f"Audio info: {audio_info}")
                
            except Exception as e:
                logger.error(f"Audio validation failed: {e}")
                # Continue with processing attempt
        
        # Apply FX effects processing
        processing_result = {"status": "success"}
        
        if AUDIO_PROCESSOR_AVAILABLE:
            try:
                logger.info(f"Applying FX preset: {fx_preset}")
                processed_temp_path = apply_fx_effects(original_path, fx_preset)
                
                # Move processed file to final location
                shutil.move(processed_temp_path, processed_path)
                logger.info(f"Audio processing completed: {processed_path}")
                
                processing_result.update({
                    "processing": "completed",
                    "fx_preset_applied": fx_preset,
                    "audio_info": audio_info if 'audio_info' in locals() else {}
                })
                
            except Exception as e:
                logger.error(f"Audio processing failed: {e}")
                logger.error(traceback.format_exc())
                
                # Fallback: copy original to processed for A/B comparison
                shutil.copyfile(original_path, processed_path)
                processing_result.update({
                    "processing": "fallback",
                    "warning": f"FX processing failed, using original: {str(e)}",
                    "fx_preset_requested": fx_preset
                })
        else:
            # No audio processor available - fallback mode
            shutil.copyfile(original_path, processed_path)
            processing_result.update({
                "processing": "unavailable", 
                "warning": "Audio processor not available, returning original file",
                "fx_preset_requested": fx_preset
            })
        
        # Generate response
        response_data = {
            "status": "success",
            "session_id": session_id,
            "filename": file.filename,
            "fx_preset": fx_preset,
            "original_url": f"/static/original/{session_id}.wav",
            "processed_url": f"/static/processed/{session_id}.wav",
            "download_urls": {
                "original": f"/static/original/{session_id}.wav",
                "processed": f"/static/processed/{session_id}.wav"
            },
            "processing_info": processing_result
        }
        
        return JSONResponse(content=response_data, status_code=200)
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error in analyze_audio: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/presets")
async def get_fx_presets():
    """Get available FX presets."""
    presets = {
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
    }
    
    return {
        "status": "success",
        "presets": presets,
        "total_presets": len(presets),
        "audio_processor_available": AUDIO_PROCESSOR_AVAILABLE
    }

@app.get("/audio-info/{session_id}")
async def get_audio_information(session_id: str):
    """Get detailed information about processed audio."""
    original_path = f"audio/original/{session_id}.wav"
    processed_path = f"audio/processed/{session_id}.wav"
    
    if not os.path.exists(original_path):
        raise HTTPException(status_code=404, detail="Audio session not found")
    
    info = {"session_id": session_id}
    
    if AUDIO_PROCESSOR_AVAILABLE:
        try:
            info["original"] = get_audio_info(original_path)
            if os.path.exists(processed_path):
                info["processed"] = get_audio_info(processed_path)
        except Exception as e:
            logger.error(f"Error getting audio info: {e}")
            info["error"] = str(e)
    
    return info

@app.delete("/audio/{session_id}")
async def delete_audio_session(session_id: str):
    """Delete audio files for a session."""
    files_to_delete = [
        f"audio/original/{session_id}.wav",
        f"audio/processed/{session_id}.wav"
    ]
    
    deleted_files = []
    for file_path in files_to_delete:
        if os.path.exists(file_path):
            try:
                os.unlink(file_path)
                deleted_files.append(file_path)
            except Exception as e:
                logger.error(f"Failed to delete {file_path}: {e}")
    
    return {
        "status": "success",
        "session_id": session_id,
        "deleted_files": deleted_files
    }

@app.get("/system-info")
async def get_system_info():
    """Get system information and capabilities."""
    return {
        "status": "active",
        "version": "2.0.0",
        "capabilities": {
            "audio_processing": AUDIO_PROCESSOR_AVAILABLE,
            "supported_formats": ["WAV", "MP3", "M4A"] if AUDIO_PROCESSOR_AVAILABLE else ["WAV"],
            "fx_presets": ["default", "professional", "vocal_enhancer", "warm_tube", "crystal_clear", "vintage_vibe"],
            "real_time_processing": AUDIO_PROCESSOR_AVAILABLE
        },
        "python_path": sys.path[:3],  # First 3 entries for debugging
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": "Endpoint not found",
            "detail": str(exc)
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "status": "error", 
            "message": "Internal server error",
            "detail": str(exc)
        }
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Startup tasks."""
    logger.info("🚀 Arisyn Vocal Engine API starting up...")
    ensure_dirs()
    logger.info(f"📁 Directory structure initialized")
    logger.info(f"🎵 Audio processor: {'✅ Available' if AUDIO_PROCESSOR_AVAILABLE else '❌ Unavailable'}")
    logger.info("✨ Arisyn API ready for vocal processing!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)

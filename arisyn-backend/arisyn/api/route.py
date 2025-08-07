"""
FastAPI routes for Arisyn audio processing API.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse, FileResponse
from pathlib import Path
import tempfile
import os
import shutil
from typing import Optional

# Import the audio processor from backend
import sys
sys.path.append(str(Path(__file__).parent.parent))
from backend.audio_processor import apply_fx_effects

app = FastAPI(
    title="Arisyn Audio Processing API",
    description="API for processing audio with FX effects",
    version="1.0.0"
)

# Ensure upload directory exists
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def read_root():
    """Root endpoint."""
    return {
        "message": "Welcome to the Arisyn API",
        "version": "1.0.0",
        "endpoints": {
            "/": "This message",
            "/analyze": "Process audio file with FX effects",
            "/health": "Health check endpoint",
            "/docs": "API documentation"
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "arisyn-api",
        "upload_dir": str(UPLOAD_DIR.absolute())
    }

@app.post("/analyze")
async def analyze_audio(
    file: UploadFile = File(...),
    fx_preset: str = Form("default")
):
    """
    Analyze and process audio file with FX effects.
    
    Args:
        file: Audio file to process
        fx_preset: FX preset to apply (default, professional, vocal_enhancer, etc.)
    
    Returns:
        JSON response with processing status and file paths
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Validate file extension
    valid_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.ogg'}
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in valid_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Supported types: {', '.join(valid_extensions)}"
        )
    
    # Create temporary file for processing
    temp_dir = tempfile.mkdtemp()
    temp_input_path = os.path.join(temp_dir, file.filename)
    
    try:
        # Save uploaded file
        with open(temp_input_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process audio with FX effects
        processed_path = apply_fx_effects(temp_input_path, fx_preset)
        
        # Move processed file to uploads directory
        output_filename = f"processed_{Path(file.filename).stem}_{fx_preset}.wav"
        output_path = UPLOAD_DIR / output_filename
        shutil.move(processed_path, str(output_path))
        
        return JSONResponse(content={
            "status": "success",
            "message": "Audio processed successfully",
            "original_file": file.filename,
            "fx_preset": fx_preset,
            "processed_file": output_filename,
            "processed_path": str(output_path),
            "download_url": f"/download/{output_filename}"
        })
        
    except Exception as e:
        # Error handling with detailed logging
        import traceback
        error_detail = traceback.format_exc()
        print(f"Error processing audio: {error_detail}")
        
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"Error processing audio: {str(e)}",
                "detail": error_detail if os.getenv("DEBUG") == "true" else None
            }
        )
    
    finally:
        # Cleanup temporary files
        if os.path.exists(temp_input_path):
            os.unlink(temp_input_path)
        if os.path.exists(temp_dir):
            try:
                os.rmdir(temp_dir)
            except:
                pass

@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download processed audio file.
    
    Args:
        filename: Name of the processed file to download
    
    Returns:
        File response for download
    """
    file_path = UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=filename
    )

@app.post("/batch-process")
async def batch_process(
    files: list[UploadFile] = File(...),
    fx_preset: str = Form("default")
):
    """
    Process multiple audio files with the same FX preset.
    
    Args:
        files: List of audio files to process
        fx_preset: FX preset to apply to all files
    
    Returns:
        JSON response with processing results for each file
    """
    results = []
    
    for file in files:
        try:
            # Process each file
            result = await analyze_audio(file, fx_preset)
            results.append({
                "filename": file.filename,
                "status": "success",
                "result": result.body.decode()
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "status": "error",
                "error": str(e)
            })
    
    return {
        "total_files": len(files),
        "processed": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "error"),
        "results": results
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"status": "error", "message": "Endpoint not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "Internal server error"}
    )

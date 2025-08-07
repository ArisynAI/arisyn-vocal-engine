import uuid, os, librosa, soundfile as sf
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pedalboard import Pedalboard, Compressor, Reverb, LowShelfFilter, HighShelfFilter, Chorus, Delay, LadderFilter
from app.services.ai_mastering import enhance_sound_card, enhance_audio_response
from app.models.soundcard import SoundCard

app = FastAPI(title="Arisyn")
app.mount("/static", StaticFiles(directory="app/uploads"), name="static")

@app.post("/preview-fx")
async def fx(file: UploadFile = File(...)):
    if not file.content_type.startswith("audio/"):
        raise HTTPException(400, "audio only")
    uid = uuid.uuid4().hex
    raw = f"app/uploads/{uid}_raw.wav"
    fxp = f"app/uploads/{uid}_fx.wav"
    os.makedirs("app/uploads", exist_ok=True)
    with open(raw, "wb") as f: f.write(await file.read())
    y, sr = librosa.load(raw, sr=48000)
    board = Pedalboard([Compressor(-18, 4, 2, 100), LowShelfFilter(120, 2), HighShelfFilter(8000, 4),
                        Chorus(0.5, 0.25, 7, 0.2), Delay(0.12, 0.15, 0.18), Reverb(0.35, 0.4, 0.22, 0.78),
                        LadderFilter(LadderFilter.Mode.LPF12, 14000)])
    sf.write(fxp, board(y, sr), sr)
    return {"raw": f"/static/{uid}_raw.wav", "fx": f"/static/{uid}_fx.wav"}

async def run_fx_chain(file: UploadFile) -> SoundCard:
    """
    Process uploaded audio file through effects chain
    Returns a SoundCard object with processed audio
    """
    uid = uuid.uuid4().hex
    raw = f"app/uploads/{uid}_raw.wav"
    fxp = f"app/uploads/{uid}_fx.wav"
    os.makedirs("app/uploads", exist_ok=True)
    
    # Save uploaded file
    with open(raw, "wb") as f: 
        f.write(await file.read())
    
    # Apply effects
    y, sr = librosa.load(raw, sr=48000)
    board = Pedalboard([Compressor(-18, 4, 2, 100), LowShelfFilter(120, 2), HighShelfFilter(8000, 4),
                        Chorus(0.5, 0.25, 7, 0.2), Delay(0.12, 0.15, 0.18), Reverb(0.35, 0.4, 0.22, 0.78),
                        LadderFilter(LadderFilter.Mode.LPF12, 14000)])
    sf.write(fxp, board(y, sr), sr)
    
    # Create SoundCard
    sound_card = SoundCard(
        id=uid,
        original_filename=file.filename,
        audio_path=fxp,
        raw_url=f"/static/{uid}_raw.wav",
        fx_url=f"/static/{uid}_fx.wav"
    )
    
    return sound_card

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    """
    Analyze and process audio file with effects and AI mastering
    Returns a SoundCard with mastered audio URL
    """
    if not file.content_type.startswith("audio/"):
        raise HTTPException(400, "audio only")
    
    # Process through effects chain
    sound_card = await run_fx_chain(file)
    
    # Enhance with AI mastering
    sound_card = enhance_sound_card(sound_card)
    
    return sound_card.to_dict()

@app.get("/")
def root(): return {"status": "live"}

from fastapi import APIRouter, UploadFile, File
from app.services.chain_finder import ChainFinder, ChainParams
from app.core.hrm import HRMEngine

router = APIRouter(prefix="/chain", tags=["vocal-chain"])
finder = ChainFinder(HRMEngine())

@router.post("/reverse")
async def reverse_engineer(file: UploadFile = File(...)):
    import tempfile, os
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        params = await finder.analyze(tmp_path)
        soundcard = finder.build_soundcard(params)
        return {
            "soundcard_id": soundcard.id,
            "download_url": f"/download/{soundcard.id}.soundcard",
            "parameters": params.dict(),
        }
    finally:
        os.remove(tmp_path)

import uuid
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel


from nlp_engine import EmpathyEngine
from tts_engine import VoiceMapper

app = FastAPI(title="The Empathy Engine")

nlp = EmpathyEngine()
tts = VoiceMapper()

class TextRequest(BaseModel):
    text: str

@app.post("/api/generate")
async def generate_audio(request: TextRequest):

    file_id = f"output_{uuid.uuid4().hex[:6]}.wav"
    emotion, intensity, level = nlp.analyze(request.text)

    rate, vol = tts.generate(request.text, emotion, intensity, file_id)
    response = FileResponse(path=file_id, media_type="audio/wav", filename=file_id)
    response.headers["X-Emotion"] = emotion
    response.headers["X-Intensity"] = str(round(intensity, 3))
    response.headers["X-Rate"] = str(rate)
    response.headers["X-Volume"] = str(round(vol, 2))
    
    return response

@app.get("/")
async def serve_ui():
    with open("index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)
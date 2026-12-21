import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Rubika Ghalb API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PhoneRequest(BaseModel):
    phone: str

@app.get("/")
async def home():
    return {
        "status": "ok",
        "message": "Rubika Ghalb Backend Active",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/send-code")
async def send_code(data: PhoneRequest):
    phone = data.phone.strip()

    if not phone.isdigit() or len(phone) != 11 or not phone.startswith("09"):
        raise HTTPException(
            status_code=400,
            detail="شماره موبایل معتبر نیست"
        )

    return {
        "status": "validated",
        "message": "شماره با موفقیت اعتبارسنجی شد"
    }

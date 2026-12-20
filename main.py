import os
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Rubika Ghalb",
    description="Rubika Ghalb Backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://kordhastam1-ship-it.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


class PhoneRequest(BaseModel):
    phone: str


@app.get("/")
async def home():
    return {
        "status": "ok",
        "message": "سرور روبیکا قلب فعال است."
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.post("/api/auth/send-code")
async def send_code(data: PhoneRequest):
    phone = data.phone.strip()

    if not phone.startswith("09") or len(phone) != 11:
        return {
            "status": "error",
            "message": "شماره موبایل معتبر نیست."
        }

    return {
        "status": "not_configured",
        "message": "سرور فعال است؛ اتصال سرویس احراز هویت هنوز پیکربندی نشده است."
    }

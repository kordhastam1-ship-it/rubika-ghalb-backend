import logging
import re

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
        "status": "healthy",
        "message": "اتصال برقرار است."
    }


@app.post("/api/auth/send-code")
async def send_code(data: PhoneRequest):
    phone = data.phone.strip()

    if not re.fullmatch(r"09\d{9}", phone):
        return {
            "status": "error",
            "message": "شماره موبایل معتبر نیست."
        }

    return {
        "status": "validated",
        "message": (
            "شماره موبایل معتبر است. "
            "دریافت کد ورود باید فقط از مسیر رسمی روبیکا انجام شود."
        )
    }

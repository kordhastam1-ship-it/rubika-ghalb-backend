from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import rubpy

app = FastAPI(
    title="روبیکا قلب",
    version="3.1.0"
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
        "project": "روبیکا قلب",
        "status": "OK",
        "message": "سرور فعال است",
        "time": datetime.now().isoformat()
    }


@app.get("/health")
async def health():
    return {
        "status": "online",
        "rubpy": "ready"
    }


@app.get("/rubpy-test")
async def rubpy_test():
    return {
        "status": "OK",
        "message": "کتابخانه Rubpy بارگذاری شد",
        "version": getattr(
            rubpy,
            "__version__",
            "7.3.5"
        )
    }


@app.post("/api/auth/send-code")
async def send_code(request: PhoneRequest):
    phone = request.phone.strip()

    if not phone.startswith("09") or len(phone) != 11 or not phone.isdigit():
        return {
            "status": "error",
            "message": "شماره موبایل معتبر نیست."
        }

    return {
        "status": "validated",
        "message": "شماره معتبر است و ارتباط سایت با سرور برقرار شد."
    }

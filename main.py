from datetime import datetime
import asyncio
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rubpy import Client

app = FastAPI(
    title="روبیکا قلب",
    version="4.0.0"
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


last_requests = {}
request_lock = asyncio.Lock()


@app.get("/")
async def home():
    return {
        "status": "OK",
        "project": "روبیکا قلب",
        "time": datetime.now().isoformat()
    }


@app.get("/health")
async def health():
    return {
        "status": "online",
        "rubpy": "ready"
    }


@app.post("/api/auth/send-code")
async def send_code(request: PhoneRequest):

    phone = request.phone.strip()
    phone = phone.replace("+", "").replace(" ", "")

    if phone.startswith("09"):
        phone = "98" + phone[1:]

    if not phone.startswith("989") or len(phone) != 12 or not phone.isdigit():
        return {
            "status": "error",
            "message": "شماره موبایل معتبر نیست."
        }

    async with request_lock:

        now = time.time()

        if phone in last_requests and now - last_requests[phone] < 60:
            return {
                "status": "error",
                "message": "لطفاً یک دقیقه صبر کن."
            }

        client = None

        try:
            client = Client(
                name="rubika_ghalb",
                phone_number=phone
            )

            await client.connect()

            result = await client.send_code(
                phone_number=phone,
                send_type="Internal"
            )

            last_requests[phone] = now

            return {
                "status": "success",
                "message": "درخواست ارسال کد به روبیکا انجام شد."
            }

        except Exception as e:
            return {
                "status": "error",
                "message": "ارسال درخواست ناموفق بود.",
                "detail": str(e)
            }

        finally:
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass

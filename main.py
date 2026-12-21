import os
import re
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rubpy import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rubika-ghalb")

app = FastAPI(
    title="Rubika Ghalb",
    version="2.0.0"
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

TEST_PHONE = os.getenv("RUBIKA_TEST_PHONE", "").strip()


class PhoneRequest(BaseModel):
    phone: str


@app.get("/")
async def home():
    return {
        "status": "ok",
        "message": "سرویس روبیکا قلب فعال است."
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.post("/api/auth/send-code")
async def send_code(data: PhoneRequest):

    phone = data.phone.strip()

    if not re.fullmatch(r"09\d{9}", phone):
        raise HTTPException(
            status_code=400,
            detail="شماره موبایل معتبر نیست."
        )

    if not TEST_PHONE:
        raise HTTPException(
            status_code=503,
            detail="شماره آزمایشی در تنظیمات سرور تعریف نشده است."
        )

    if phone != TEST_PHONE:
        raise HTTPException(
            status_code=403,
            detail="این نسخه فقط اجازه آزمایش شماره ثبت‌شده صاحب سرور را دارد."
        )

    client = None

    try:

        client = Client(
            name="rubika_ghalb_test",
            phone_number=phone
        )

        await client.connect()

        result = await client.send_code(
            phone_number=phone,
            send_type="SMS"
        )

        if hasattr(result, "to_dict"):
            response_data = result.to_dict
        elif isinstance(result, dict):
            response_data = result
        else:
            response_data = str(result)

        logger.info("Rubpy send_code response received.")

        return {
            "status": "response_received",
            "message": "پاسخ روبیکا دریافت شد. برای اطمینان از ارسال کد، نتیجه را بررسی می‌کنیم.",
            "result": response_data
        }

    except Exception as error:

        logger.exception("Rubpy send_code failed")

        raise HTTPException(
            status_code=502,
            detail="ارسال درخواست به روبیکا ناموفق بود: " + str(error)
        )

    finally:

        if client is not None:
            try:
                await client.disconnect()
            except Exception:
                pass

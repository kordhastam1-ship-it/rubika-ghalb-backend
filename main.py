import os
import re
import secrets
import logging

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rubpy import Client

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Rubika Ghalb",
    description="Rubika Ghalb Backend",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://kordhastam1-ship-it.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Test-Token"]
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
        "message": "شماره موبایل معتبر است."
    }


@app.post("/api/test/send-code")
async def test_send_code(
    x_test_token: str = Header(...)
):
    saved_token = os.getenv("RUBIKA_TEST_TOKEN")
    phone = os.getenv("RUBIKA_TEST_PHONE")

    if not saved_token or not phone:
        raise HTTPException(
            status_code=500,
            detail="تنظیمات تست در سرور انجام نشده است."
        )

    if not secrets.compare_digest(
        x_test_token,
        saved_token
    ):
        raise HTTPException(
            status_code=403,
            detail="دسترسی غیرمجاز است."
        )

    if not re.fullmatch(r"09\d{9}", phone):
        raise HTTPException(
            status_code=400,
            detail="شماره آزمایشی معتبر نیست."
        )

    client = Client(
        name="rubika_ghalb_test",
        phone_number=phone
    )

    try:
        await client.connect()

        result = await client.send_code(
            phone_number=phone,
            send_type="SMS"
        )

        result_name = type(result).__name__
        result_text = str(result).upper()

        if (
            "INVALID_INPUT" in result_text
            or "ERROR" in result_text
            or "INVALID" in result_name.upper()
        ):
            return {
                "status": "failed",
                "message": "روبیکا درخواست ارسال کد را نپذیرفت.",
                "result_type": result_name
            }

        return {
            "status": "request_submitted",
            "message": "درخواست ارسال کد به روبیکا ارسال شد. دریافت پیامک را بررسی کن.",
            "result_type": result_name
        }

    except Exception as error:
        logging.error(
            "Rubpy test failed: %s",
            type(error).__name__
        )

        return {
            "status": "failed",
            "message": "در اجرای درخواست Rubpy خطا رخ داد.",
            "error_type": type(error).__name__
        }

    finally:
        try:
            await client.disconnect()
        except Exception:
            pass

import os
import asyncio
from datetime import datetime

from fastapi import FastAPI
from rubpy import Client

app = FastAPI(
    title="روبیکا قلب",
    version="3.0.0"
)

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
    try:
        import rubpy

        return {
            "status": "OK",
            "message": "کتابخانه Rubpy با موفقیت بارگذاری شد",
            "version": getattr(
                rubpy, "__version__", "7.3.5"
            )
        }

    except Exception as e:
        return {
            "status": "ERROR",
            "error": str(e)
        }

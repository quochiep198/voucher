import os
import sys
from contextlib import asynccontextmanager

# Thêm thư mục hiện tại của file main.py vào sys.path để tìm thấy các module db, auth, schemas, v.v.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db import prisma

import asyncio

async def schedule_accesstrade_sync():
    """
    Background worker task to sync coupons from AccessTrade every 1 hour.
    """
    # Chờ 5 giây ban đầu để đảm bảo kết nối cơ sở dữ liệu đã ổn định
    await asyncio.sleep(5)
    while True:
        try:
            print("Scheduler: Bắt đầu đồng bộ mã giảm giá tự động từ AccessTrade...")
            from services.accesstrade import sync_coupons_from_accesstrade
            result = await sync_coupons_from_accesstrade()
            print(f"Scheduler: Đồng bộ thành công. Kết quả: {result}")
        except Exception as e:
            print(f"Scheduler: Lỗi xảy ra khi đồng bộ tự động: {e}")
        
        # Chờ 1 giờ (3600 giây) cho chu kỳ tiếp theo
        await asyncio.sleep(3600)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Kết nối Prisma ORM vào database lúc khởi động
    await prisma.connect()
    # Chạy tác vụ đồng bộ tự động ở chế độ nền
    sync_task = asyncio.create_task(schedule_accesstrade_sync())
    yield
    # Ngắt kết nối và hủy tác vụ nền khi dừng server
    sync_task.cancel()
    await prisma.disconnect()

app = FastAPI(title="SmartBuy Backend", lifespan=lifespan)

# CORS configuration
# allow_credentials=True is required to allow sending cookies cross-domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://techlap-nine.vercel.app", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import và đăng ký các APIRouter nghiệp vụ
from routers import coupons

app.include_router(coupons.router)

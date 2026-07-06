import asyncio
import os
import sys

# Cấu hình encoding utf-8 cho sys.stdout trên Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Thêm thư mục hiện tại của file seed.py vào sys.path để tìm thấy các module db, services, v.v.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import prisma
from services.accesstrade import sync_coupons_from_accesstrade

async def main():
    print("Khởi động Prisma Client...")
    await prisma.connect()
    
    print("Đang chạy đồng bộ/nạp dữ liệu mã giảm giá (Coupons)...")
    try:
        result = await sync_coupons_from_accesstrade()
        print("Kết quả nạp dữ liệu:", result)
        print("Nạp dữ liệu cơ sở dữ liệu hoàn tất thành công.")
    except Exception as e:
        print("Đã xảy ra lỗi khi nạp dữ liệu:", e)
    finally:
        await prisma.disconnect()

if __name__ == "__main__":
    asyncio.run(main())

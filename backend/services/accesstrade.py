import os
import httpx
from datetime import datetime, timedelta
from db import prisma

# Load API key and affiliate ID from environment variables
ACCESSTRADE_API_KEY = os.getenv("ACCESSTRADE_API_KEY", "")
AFFILIATE_ID = os.getenv("AFFILIATE_ID", "")

async def generate_deeplink(original_url: str) -> str:
    """
    Generate an affiliate DeepLink using AccessTrade API if API Key is available.
    Otherwise, append standard affiliate parameters or return original url.
    """
    if not ACCESSTRADE_API_KEY:
        # Fallback to appending affiliate id if available
        if AFFILIATE_ID:
            separator = "&" if "?" in original_url else "?"
            return f"{original_url}{separator}utm_source=accesstrade&aff_id={AFFILIATE_ID}"
        return original_url
        
    try:
        # AccessTrade Deeplink API endpoint
        url = "https://api.accesstrade.vn/v1/deeplink"
        headers = {
            "Authorization": f"Token {ACCESSTRADE_API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "urls": [original_url]
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=10.0)
            if response.status_code == 200:
                res_data = response.json()
                # AccessTrade deeplink response structure:
                # { "data": [ { "short_link": "https://shorten.asia/...", "product_link": "..." } ] }
                if "data" in res_data and len(res_data["data"]) > 0:
                    return res_data["data"][0].get("short_link", original_url)
    except Exception as e:
        print(f"Error generating deeplink: {e}")
        
    # Standard fallback
    if AFFILIATE_ID:
        separator = "&" if "?" in original_url else "?"
        return f"{original_url}{separator}utm_source=accesstrade&aff_id={AFFILIATE_ID}"
    return original_url

async def sync_coupons_from_accesstrade() -> dict:
    """
    Scrape/Fetch coupons from AccessTrade.
    If API Key is missing or request fails, seed default fresh mockup coupons.
    """
    synced_count = 0
    source = "AccessTrade API"
    
    if ACCESSTRADE_API_KEY:
        try:
            # AccessTrade Offers API endpoint
            url = "https://api.accesstrade.vn/v1/offers_informations"
            headers = {
                "Authorization": f"Token {ACCESSTRADE_API_KEY}"
            }
            params = {
                "coupon": 1,   # Only get campaigns with coupons
                "status": 1,   # Active campaigns
                "limit": 50
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers, params=params, timeout=15.0)
                if response.status_code == 200:
                    res_data = response.json()
                    offers = res_data.get("data", [])
                    
                    for offer in offers:
                        campaign_name = offer.get("campaign_name", "").upper()
                        platform = "SHOPEE"
                        if "LAZADA" in campaign_name:
                            platform = "LAZADA"
                        elif "TIKI" in campaign_name:
                            platform = "TIKI"
                            
                        merchant = offer.get("merchant", "")
                        coupons = offer.get("coupons", [])
                        
                        for cp in coupons:
                            code = cp.get("coupon_code", "").strip()
                            if not code:
                                continue
                                
                            discount = cp.get("coupon_title", "Giảm giá")
                            desc = cp.get("coupon_desc", "Chi tiết ưu đãi từ AccessTrade")
                            
                            # Parse dates
                            end_time_str = cp.get("end_time", "")
                            expiry = datetime.now() + timedelta(days=5) # Default fallback
                            if end_time_str:
                                try:
                                    expiry = datetime.strptime(end_time_str[:10], "%Y-%m-%d")
                                except:
                                    pass
                                    
                            # Check if coupon already exists
                            existing = await prisma.coupon.find_first(
                                where={"code": code, "platform": platform}
                            )
                            
                            # Determine target shop
                            shop_name = merchant if merchant else None
                            
                            if existing:
                                # Update existing
                                await prisma.coupon.update(
                                    where={"id": existing.id},
                                    data={
                                        "discount": discount,
                                        "description": desc,
                                        "expiryDate": expiry,
                                        "shopName": shop_name
                                    }
                                )
                            else:
                                # Create new
                                await prisma.coupon.create(
                                    data={
                                        "code": code,
                                        "discount": discount,
                                        "description": desc,
                                        "expiryDate": expiry,
                                        "platform": platform,
                                        "shopName": shop_name,
                                        "campaignId": offer.get("campaign_id", "")
                                    }
                                )
                            synced_count += 1
                            
                    if synced_count > 0:
                        return {"success": True, "count": synced_count, "source": source}
        except Exception as e:
            print(f"Error syncing from AccessTrade API, falling back to mock: {e}")
            
    # Fallback/Seeding Mock Coupons if API fails or no API Key
    source = "Mock Database Seed"
    mock_coupons = [
        # Shopee Shop specific coupons
        {
            "code": "GIAM50K",
            "discount": "50k",
            "description": "Áp dụng cho đơn hàng từ 250k. Toàn bộ các sản phẩm trong gian hàng hiện tại.",
            "minOrder": 250000.0,
            "maxDiscount": 50000.0,
            "expiry_days": 3, # < 7 days
            "platform": "SHOPEE",
            "shopName": "giay-the-thao-nam-nu-chat-luong-cao",
            "shopUrl": "https://shopee.vn/giay-the-thao-nam-nu-chat-luong-cao"
        },
        {
            "code": "PAY15OFF",
            "discount": "15%",
            "description": "Giảm tối đa 30k cho người dùng mới kích hoạt ví ShopeePay trong tháng này.",
            "minOrder": 0.0,
            "maxDiscount": 30000.0,
            "expiry_days": 5, # < 7 days
            "platform": "SHOPEE",
            "shopName": "giay-the-thao-nam-nu-chat-luong-cao",
            "shopUrl": "https://shopee.vn/giay-the-thao-nam-nu-chat-luong-cao"
        },
        # Shopee General coupons
        {
            "code": "FREESHIP20",
            "discount": "20k",
            "description": "Áp dụng cho mọi hình thức thanh toán. Hạn sử dụng còn 2 ngày.",
            "minOrder": 0.0,
            "maxDiscount": 20000.0,
            "expiry_days": 2, # < 7 days
            "platform": "SHOPEE",
            "shopName": None,
            "shopUrl": None
        },
        # Lazada Shop specific coupons
        {
            "code": "LAZNEW10",
            "discount": "10%",
            "description": "Giảm tối đa 50k cho khách hàng mới của Lazada khi mua tại cửa hàng thể thao.",
            "minOrder": 150000.0,
            "maxDiscount": 50000.0,
            "expiry_days": 4, # < 7 days
            "platform": "LAZADA",
            "shopName": "giay-the-thao-nam-nu-chat-luong-cao",
            "shopUrl": "https://www.lazada.vn/giay-the-thao-nam-nu-chat-luong-cao"
        },
        # Tiki General coupons
        {
            "code": "TIKICUPON30",
            "discount": "30k",
            "description": "Áp dụng cho đơn hàng sách và đồ dùng văn phòng phẩm từ 150k.",
            "minOrder": 150000.0,
            "maxDiscount": 30000.0,
            "expiry_days": 6, # < 7 days
            "platform": "TIKI",
            "shopName": None,
            "shopUrl": None
        }
    ]
    
    for mock in mock_coupons:
        expiry = datetime.now() + timedelta(days=mock["expiry_days"])
        # Check if already exists
        existing = await prisma.coupon.find_first(
            where={"code": mock["code"], "platform": mock["platform"]}
        )
        
        # We generate affiliateUrl using mock data
        aff_url = await generate_deeplink(mock["shopUrl"]) if mock["shopUrl"] else None
        
        if existing:
            await prisma.coupon.update(
                where={"id": existing.id},
                data={
                    "discount": mock["discount"],
                    "description": mock["description"],
                    "minOrder": mock["minOrder"],
                    "maxDiscount": mock["maxDiscount"],
                    "expiryDate": expiry,
                    "shopName": mock["shopName"],
                    "shopUrl": mock["shopUrl"],
                    "affiliateUrl": aff_url
                }
            )
        else:
            await prisma.coupon.create(
                data={
                    "code": mock["code"],
                    "discount": mock["discount"],
                    "description": mock["description"],
                    "minOrder": mock["minOrder"],
                    "maxDiscount": mock["maxDiscount"],
                    "expiryDate": expiry,
                    "platform": mock["platform"],
                    "shopName": mock["shopName"],
                    "shopUrl": mock["shopUrl"],
                    "affiliateUrl": aff_url
                }
            )
        synced_count += 1
        
    return {"success": True, "count": synced_count, "source": source}

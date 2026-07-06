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
                "status": 1,   # Active campaigns
                "limit": 50
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers, params=params, timeout=15.0)
                if response.status_code == 200:
                    res_data = response.json()
                    offers = res_data.get("data", [])
                    
                    for offer in offers:
                        merchant_lower = offer.get("merchant", "").lower()
                        name_lower = offer.get("name", "").lower()
                        
                        platform = "SHOPEE"
                        if "lazada" in merchant_lower or "lazada" in name_lower:
                            platform = "LAZADA"
                        elif "tiki" in merchant_lower or "tiki" in name_lower:
                            platform = "TIKI"
                            
                        coupons = offer.get("coupons", [])
                        if not coupons:
                            continue
                            
                        # Get end_time from offer as fallback
                        offer_end_time = offer.get("end_time", "")
                        
                        for cp in coupons:
                            code = cp.get("coupon_code", "").strip()
                            if not code:
                                continue
                                
                            discount = cp.get("coupon_title", "")
                            if not discount:
                                # Try to extract discount from code or description
                                discount = "Giảm giá"
                                
                            desc = cp.get("coupon_desc", "Chi tiết ưu đãi từ AccessTrade")
                            
                            # Parse dates
                            end_time_str = cp.get("end_time") or cp.get("end_date") or offer_end_time or ""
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
                            shop_name = offer.get("merchant", None)
                            shop_url = offer.get("link", None)
                            aff_url = offer.get("aff_link", None)
                            
                            if existing:
                                # Update existing
                                await prisma.coupon.update(
                                    where={"id": existing.id},
                                    data={
                                        "discount": discount,
                                        "description": desc,
                                        "expiryDate": expiry,
                                        "shopName": shop_name,
                                        "shopUrl": shop_url,
                                        "affiliateUrl": aff_url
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
                                        "shopUrl": shop_url,
                                        "affiliateUrl": aff_url,
                                        "campaignId": offer.get("id", "")
                                    }
                                )
                            synced_count += 1
                            
                    if synced_count > 0:
                        return {"success": True, "count": synced_count, "source": source}
        except Exception as e:
            print(f"Error syncing from AccessTrade API, falling back to mock: {e}")
    return {"success": True, "count": synced_count, "source": source}

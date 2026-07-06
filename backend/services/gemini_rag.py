import os
import re
from datetime import datetime, timezone
from db import prisma

# Safe import of google.generativeai to prevent import errors in environments without the library
try:
    import google.generativeai as genai
    HAS_GEMINI = True
except ImportError:
    genai = None
    HAS_GEMINI = False

# Initialize Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "") if HAS_GEMINI else ""
if HAS_GEMINI and GEMINI_API_KEY and genai:
    genai.configure(api_key=GEMINI_API_KEY)

def extract_platform_and_shop(query: str) -> tuple:
    """
    Extract ecommerce platform and shop name from product URL or query string.
    Returns: (platform, shop_name)
    """
    query_lower = query.lower()
    
    # Platform matching
    platform = "SHOPEE"
    if "lazada" in query_lower:
        platform = "LAZADA"
    elif "tiki" in query_lower:
        platform = "TIKI"
        
    # Shop name extraction
    shop_name = None
    
    # Try parsing URL pathname for shop name
    # e.g., shopee.vn/shop-name or shopee.vn/product-name-i.123.456
    # Let's match common patterns
    if "shopee.vn/" in query_lower:
        match = re.search(r"shopee\.vn/([^/?#\s]+)", query_lower)
        if match:
            shop_name = match.group(1)
            # Remove product details if any (e.g. -i.123.456)
            shop_name = re.sub(r"-i\.\d+\.\d+", "", shop_name)
    elif "lazada.vn/" in query_lower:
        match = re.search(r"lazada\.vn/products/([^/?#\s]+)", query_lower)
        if match:
            shop_name = match.group(1)
        else:
            match = re.search(r"lazada\.vn/([^/?#\s]+)", query_lower)
            if match:
                shop_name = match.group(1)
    elif "tiki.vn/" in query_lower:
        match = re.search(r"tiki\.vn/([^/?#\s]+)", query_lower)
        if match:
            shop_name = match.group(1)
            
    # If not a URL, treat query itself as shop name
    if not shop_name:
        shop_name = query.strip()
        
    return platform, shop_name

async def retrieve_matching_coupons(query: str) -> list:
    """
    RAG Retrieval step: Find matching coupons for the query.
    Prioritizes:
    1. Shop-specific coupons for this platform.
    2. Expiry date < 7 days.
    3. General platform coupons.
    """
    platform, shop_name = extract_platform_and_shop(query)
    
    # Fetch coupons for this platform from DB
    coupons = await prisma.coupon.find_many(
        where={"platform": platform},
        order={"expiryDate": "asc"} # Ascending order to prioritize soon-to-expire coupons
    )
    
    now = datetime.now(timezone.utc)
    
    shop_specific = []
    general = []
    
    for cp in coupons:
        # Check expiry
        expiry = cp.expiryDate
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
            
        if expiry < now:
            continue # Skip expired coupons
            
        time_to_expire = expiry - now
        days_to_expire = time_to_expire.days
        
        # Priority flag
        is_high_priority = days_to_expire < 7
        
        coupon_data = {
            "id": cp.id,
            "code": cp.code,
            "discount": cp.discount,
            "description": cp.description,
            "minOrder": cp.minOrder,
            "maxDiscount": cp.maxDiscount,
            "expiryDate": cp.expiryDate.isoformat(),
            "daysLeft": days_to_expire,
            "platform": cp.platform,
            "shopName": cp.shopName,
            "shopUrl": cp.shopUrl,
            "affiliateUrl": cp.affiliateUrl,
            "isHighPriority": is_high_priority
        }
        
        # Match shop specific
        if shop_name and cp.shopName and (shop_name in cp.shopName.lower() or cp.shopName.lower() in shop_name):
            shop_specific.append(coupon_data)
        elif not cp.shopName:
            general.append(coupon_data)
            
    # Combine lists: shop specific first, then general platform coupons
    # Within each, prioritize < 7 days expiry
    shop_specific_high = [c for c in shop_specific if c["isHighPriority"]]
    shop_specific_low = [c for c in shop_specific if not c["isHighPriority"]]
    general_high = [c for c in general if c["isHighPriority"]]
    general_low = [c for c in general if not c["isHighPriority"]]
    
    matched_results = shop_specific_high + shop_specific_low + general_high + general_low
    return matched_results

async def generate_ai_advice(query: str, matched_coupons: list, product_price: float = 275000.0) -> str:
    """
    RAG Generation step: Use Gemini to search and recommend the best coupon
    with a friendly Vietnamese explanation.
    """
    if not matched_coupons:
        return "Hiện tại tôi không tìm thấy mã giảm giá nào phù hợp với sản phẩm của bạn. Hãy thử theo dõi shop để nhận thông báo ưu đãi mới nhất hoặc mua vào các khung giờ Flash Sale của sàn nhé!"
        
    if not HAS_GEMINI or not GEMINI_API_KEY or not genai:
        # Fallback heuristic if no Gemini API Key is configured
        best_coupon = matched_coupons[0]
        code = best_coupon["code"]
        discount = best_coupon["discount"]
        desc = best_coupon["description"]
        days = best_coupon["daysLeft"]
        
        advice = f"Mã giảm {discount} ({code}) là lựa chọn tối ưu nhất cho đơn hàng của bạn hiện tại. "
        if days >= 0:
            advice += f"Mã này sắp hết hạn trong {days} ngày tới, hãy áp dụng ngay để tiết kiệm chi phí! "
        advice += f"Chi tiết: {desc}"
        return advice

    try:
        # Format the coupon data for the prompt
        coupon_bullet_points = []
        for cp in matched_coupons:
            bullet = f"- Mã: {cp['code']}, Giảm: {cp['discount']}, Điều kiện: {cp['description']}, Hạn dùng còn: {cp['daysLeft']} ngày"
            coupon_bullet_points.append(bullet)
            
        coupons_text = "\n".join(coupon_bullet_points)
        
        prompt = f"""
Bạn là trợ lý ảo SmartSale AI, chuyên gia săn mã giảm giá và hoàn tiền mua sắm trực tuyến.
Hãy viết một câu lời khuyên ngắn gọn (2-4 câu, tối đa 70 từ) bằng Tiếng Việt thân thiện, tư vấn cách áp dụng mã tối ưu nhất cho người dùng.

Thông tin tìm kiếm:
- Link sản phẩm / Tên shop: {query}
- Giá sản phẩm ước tính: {product_price:,.0f}đ
- Danh sách mã giảm giá khả dụng:
{coupons_text}

YÊU CẦU:
1. Chỉ ra mã nào là tốt nhất (ví dụ: GIAM50K hoặc PAY15OFF) dựa trên giá sản phẩm.
2. Giải thích ngắn gọn tại sao (ví dụ: giá sản phẩm thỏa mãn đơn tối thiểu, hoặc mã sắp hết hạn nên dùng trước).
3. Định dạng từ ngữ nổi bật bằng chữ in đậm hoặc viết hoa nếu cần thiết, giọng điệu tự nhiên, ngắn gọn.
4. KHÔNG hiển thị thêm tiêu đề, thẻ Markdown rườm rà. Chỉ trả về trực tiếp đoạn văn bản tư vấn.
"""
        
        # Initialize Gemini GenerativeModel
        # Using gemini-1.5-flash as it is fast and ideal for text generation tasks
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        
        if response.text:
            return response.text.strip()
            
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        
    # Fallback in case of call error
    best_coupon = matched_coupons[0]
    return f"Mã giảm {best_coupon['discount']} ({best_coupon['code']}) sắp hết hạn trong {best_coupon['daysLeft']} ngày tới. Hãy sử dụng ngay cho sản phẩm của bạn để đạt mức giảm tối ưu nhất!"

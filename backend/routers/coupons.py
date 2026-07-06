from fastapi import APIRouter, HTTPException, Query
from services.accesstrade import sync_coupons_from_accesstrade
from services.gemini_rag import retrieve_matching_coupons, generate_ai_advice

router = APIRouter(tags=["coupons"])

@router.get("/api/coupons/search")
async def search_coupons(
    query: str = Query(..., description="Shopee/Lazada/Tiki product link or shop name"),
    price: float = Query(275000.0, description="Estimated price of the product")
):
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query keyword cannot be empty")
        
    try:
        # Step 1: Retrieve coupons from DB (RAG Retrieval)
        matched_coupons = await retrieve_matching_coupons(query)
        
        # Step 2: Generate AI advice (RAG Generation)
        advice = await generate_ai_advice(query, matched_coupons, price)
        
        return {
            "coupons": matched_coupons,
            "advice": advice
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.post("/api/coupons/sync")
async def sync_coupons():
    try:
        result = await sync_coupons_from_accesstrade()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")

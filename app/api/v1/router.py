from fastapi import APIRouter

from app.api.v1.routes.phone_address import router as phone_address_router

router = APIRouter()
router.include_router(phone_address_router, tags=["phone-address"])

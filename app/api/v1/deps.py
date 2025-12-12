from __future__ import annotations

from fastapi import Depends

from app.db.redis import get_redis
from app.repositories.phone_address import RedisPhoneAddressRepository
from app.services.phone_address import PhoneAddressService


def get_phone_address_service(redis=Depends(get_redis)) -> PhoneAddressService:
    repo = RedisPhoneAddressRepository(redis=redis)
    return PhoneAddressService(repo=repo)

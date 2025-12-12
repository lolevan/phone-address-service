from __future__ import annotations

from redis.asyncio import Redis

from app.repositories.interfaces import PhoneAddressRepository


class RedisPhoneAddressRepository(PhoneAddressRepository):
    def __init__(self, redis: Redis, *, key_prefix: str = "phone") -> None:
        self._redis = redis
        self._key_prefix = key_prefix

    def _key(self, phone: str) -> str:
        return f"{self._key_prefix}:{phone}"

    async def get(self, phone: str) -> str | None:
        return await self._redis.get(self._key(phone))

    async def create(self, phone: str, address: str) -> bool:
        ok = await self._redis.set(self._key(phone), address, nx=True)
        return bool(ok)

    async def update(self, phone: str, address: str) -> bool:
        ok = await self._redis.set(self._key(phone), address, xx=True)
        return bool(ok)

    async def delete(self, phone: str) -> bool:
        deleted = await self._redis.delete(self._key(phone))
        return bool(deleted)

from __future__ import annotations

from app.core.errors import ConflictError, NotFoundError
from app.repositories.interfaces import PhoneAddressRepository
from app.schemas.phone_address import PhoneAddressRead


class PhoneAddressService:
    def __init__(self, repo: PhoneAddressRepository) -> None:
        self._repo = repo

    async def get(self, phone: str) -> PhoneAddressRead:
        address = await self._repo.get(phone)
        if address is None:
            raise NotFoundError(message="Phone not found", details={"phone": phone})
        return PhoneAddressRead(phone=phone, address=address)

    async def create(self, phone: str, address: str) -> PhoneAddressRead:
        created = await self._repo.create(phone, address)
        if not created:
            raise ConflictError(message="Phone already exists", details={"phone": phone})
        return PhoneAddressRead(phone=phone, address=address)

    async def update(self, phone: str, address: str) -> PhoneAddressRead:
        updated = await self._repo.update(phone, address)
        if not updated:
            raise NotFoundError(message="Phone not found", details={"phone": phone})
        return PhoneAddressRead(phone=phone, address=address)

    async def delete(self, phone: str) -> None:
        deleted = await self._repo.delete(phone)
        if not deleted:
            raise NotFoundError(message="Phone not found", details={"phone": phone})

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, status

from app.api.v1.deps import get_phone_address_service
from app.schemas.errors import (
    ConflictErrorSchema,
    NotFoundErrorSchema,
    ServerErrorSchema,
    ValidationErrorSchema,
)
from app.schemas.phone_address import PhoneAddressCreate, PhoneAddressRead, PhoneAddressUpdate
from app.services.phone_address import PhoneAddressService

PHONE_PATTERN = r"^\+?[1-9]\d{1,14}$"  # E.164-ish

router = APIRouter(prefix="/phone-address")


@router.get(
    "/{phone}",
    response_model=PhoneAddressRead,
    summary="Получить адрес по номеру телефона",
    description=(
        "Возвращает адрес, связанный с указанным номером телефона.\n\n"
        "Данные извлекаются из Redis по ключу `phone:{phone}`."
    ),
    responses={
        status.HTTP_404_NOT_FOUND: {"model": NotFoundErrorSchema},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ValidationErrorSchema},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ServerErrorSchema},
    },
)
async def get_address(
    phone: Annotated[
        str,
        Path(
            pattern=PHONE_PATTERN,
            description="Номер телефона в формате E.164-like (например, +79991234567).",
            examples=["+79991234567"],
        ),
    ],
    service: Annotated[PhoneAddressService, Depends(get_phone_address_service)],
) -> PhoneAddressRead:
    return await service.get(phone)


@router.post(
    "",
    response_model=PhoneAddressRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новую связку телефон-адрес",
    description=(
        "Создаёт новую запись телефон → адрес.\n\n"
        "Если телефон уже существует — возвращает 409 Conflict."
    ),
    responses={
        status.HTTP_409_CONFLICT: {"model": ConflictErrorSchema},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ValidationErrorSchema},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ServerErrorSchema},
    },
)
async def create_mapping(
    payload: Annotated[
        PhoneAddressCreate,
        Body(
            description="Данные для создания связки телефон → адрес.",
            examples=[{"phone": "+79991234567", "address": "Moscow, Tverskaya 1"}],
        ),
    ],
    service: Annotated[PhoneAddressService, Depends(get_phone_address_service)],
) -> PhoneAddressRead:
    return await service.create(payload.phone, payload.address)


@router.put(
    "/{phone}",
    response_model=PhoneAddressRead,
    summary="Обновить адрес по номеру телефона",
    description="Обновляет адрес для указанного телефона. Если телефона нет — 404.",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": NotFoundErrorSchema},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ValidationErrorSchema},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ServerErrorSchema},
    },
)
async def update_mapping(
    phone: Annotated[
        str,
        Path(
            pattern=PHONE_PATTERN,
            description="Номер телефона в формате E.164-like.",
            examples=["+79991234567"],
        ),
    ],
    payload: Annotated[
        PhoneAddressUpdate,
        Body(
            description="Новый адрес.",
            examples=[{"address": "Saint Petersburg, Nevsky 10"}],
        ),
    ],
    service: Annotated[PhoneAddressService, Depends(get_phone_address_service)],
) -> PhoneAddressRead:
    return await service.update(phone, payload.address)


@router.delete(
    "/{phone}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить связку по номеру телефона",
    description="Удаляет запись из Redis. Если записи нет — 404.",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": NotFoundErrorSchema},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ValidationErrorSchema},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ServerErrorSchema},
    },
)
async def delete_mapping(
    phone: Annotated[
        str,
        Path(
            pattern=PHONE_PATTERN,
            description="Номер телефона в формате E.164-like.",
            examples=["+79991234567"],
        ),
    ],
    service: Annotated[PhoneAddressService, Depends(get_phone_address_service)],
) -> None:
    await service.delete(phone)
    return None

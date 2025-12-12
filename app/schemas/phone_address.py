from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field

PHONE_PATTERN = r"^\+?[1-9]\d{1,14}$"


PhoneStr = Annotated[
    str,
    Field(
        pattern=PHONE_PATTERN,
        description="Phone number in E.164-like format (e.g. +79991234567).",
        examples=["+79991234567"],
    ),
]

AddressStr = Annotated[
    str,
    Field(
        min_length=3,
        max_length=512,
        description="Free-form delivery/customer address.",
        examples=["Moscow, Tverskaya 1"],
    ),
]


class PhoneAddressRead(BaseModel):
    phone: PhoneStr
    address: AddressStr


class PhoneAddressCreate(BaseModel):
    phone: PhoneStr
    address: AddressStr


class PhoneAddressUpdate(BaseModel):
    address: AddressStr

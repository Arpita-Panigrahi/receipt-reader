from datetime import date
from decimal import Decimal
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


def _clean_number(value):
    from number_utils import normalize_number_string
    return normalize_number_string(value)


class ReceiptItem(BaseModel):
    item_name: Optional[str] = Field(default=None, min_length=1)
    quantity: Optional[Decimal] = Field(default=None, ge=0)
    unit_price: Optional[Decimal] = Field(default=None, ge=0)
    total_price: Optional[Decimal] = Field(default=None, ge=0)

    @field_validator("quantity", "unit_price", "total_price", mode="before")
    @classmethod
    def clean_numbers(cls, v):
        return _clean_number(v)

    @field_validator("item_name", mode="before")
    @classmethod
    def blank_name(cls, v):
        if isinstance(v, str):
            return v.strip() or None
        return v


class Receipt(BaseModel):
    receipt_id: Optional[str] = None
    merchant_name: Optional[str] = None
    receipt_date: Optional[date] = None
    currency_code: Optional[str] = Field(default=None, pattern=r"^[A-Z]{3}$")
    items: List[ReceiptItem] = Field(default_factory=list)
    subtotal: Optional[Decimal] = Field(default=None, ge=0)
    tax: Optional[Decimal] = Field(default=None, ge=0)
    discount: Optional[Decimal] = None
    total: Optional[Decimal] = Field(default=None, ge=0)
    payment_method: Optional[str] = None
    extraction_status: Literal["success", "partial", "failed"] = "success"

    @field_validator("subtotal", "tax", "discount", "total", mode="before")
    @classmethod
    def clean_money(cls, v):
        return _clean_number(v)

    @field_validator("discount")
    @classmethod
    def positive_discount(cls, v):
        return abs(v) if v is not None else v

    @field_validator("currency_code", mode="before")
    @classmethod
    def upper_currency(cls, v):
        if isinstance(v, str):
            return v.strip().upper() or None
        return v

    def consistency_warnings(self) -> List[str]:
        warnings = []
        for i, it in enumerate(self.items):
            if None not in (it.quantity, it.unit_price, it.total_price):
                if it.quantity * it.unit_price != it.total_price:
                    warnings.append(f"Item {i}: quantity x unit_price != total_price")
        if self.subtotal is not None and self.items:
            if all(it.total_price is not None for it in self.items):
                items_sum = sum((it.total_price for it in self.items), Decimal("0"))
                if items_sum != self.subtotal:
                    warnings.append("Sum of item totals != subtotal")
        return warnings


class RawReceiptItem(BaseModel):
    item_name: Optional[str] = None
    quantity: Optional[str] = None
    unit_price: Optional[str] = None
    total_price: Optional[str] = None


class RawReceipt(BaseModel):
    merchant_name: Optional[str] = None
    receipt_date: Optional[str] = None
    currency_code: Optional[str] = None
    items: List[RawReceiptItem] = Field(default_factory=list)
    subtotal: Optional[str] = None
    tax: Optional[str] = None
    discount: Optional[str] = None
    total: Optional[str] = None
    payment_method: Optional[str] = None
    ambiguous_fields: List[str] = Field(default_factory=list)

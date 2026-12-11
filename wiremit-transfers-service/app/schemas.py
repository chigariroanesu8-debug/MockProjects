from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CreateTransferRequest(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal


class TransferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customerId: int
    recipientId: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: str
    createdAt: datetime

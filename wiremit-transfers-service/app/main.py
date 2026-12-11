from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db, Base
from app.fees import calculate_fee
from app.models import Customer, Recipient, Transfer
from app.schemas import CreateTransferRequest, TransferResponse

app = FastAPI(title="Wiremit Transfers Service")
CENT = Decimal("0.01")
VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


def transfer_dict(transfer: Transfer):
    return {
        "id": transfer.id,
        "customerId": transfer.customer_id,
        "recipientId": transfer.recipient_id,
        "amount": transfer.amount,
        "fee": transfer.fee,
        "total": transfer.total,
        "status": transfer.status,
        "createdAt": transfer.created_at,
    }


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception:
        return JSONResponse(status_code=503, content={"error": "Database unavailable"})


@app.post("/transfers", response_model=TransferResponse, status_code=201)
def create_transfer(body: CreateTransferRequest, db: Session = Depends(get_db)):
    customer = db.get(Customer, body.customerId)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    recipient = db.get(Recipient, body.recipientId)
    if not recipient or recipient.customer_id != body.customerId:
        raise HTTPException(status_code=400, detail="Recipient does not belong to this customer")

    amount = Decimal(str(body.amount)).quantize(CENT, rounding=ROUND_HALF_UP)
    if amount < Decimal("10.00") or amount > Decimal("1000.00"):
        raise HTTPException(status_code=400, detail="Amount must be between 10.00 and 1000.00")

    fee = calculate_fee(amount)
    total = (amount + fee).quantize(CENT, rounding=ROUND_HALF_UP)
    transfer = Transfer(
        customer_id=customer.id,
        recipient_id=recipient.id,
        amount=amount,
        fee=fee,
        total=total,
        status="PENDING",
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer_dict(transfer)


@app.get("/transfers/{transfer_id}", response_model=TransferResponse)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer_dict(transfer)


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferResponse)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.status != "PENDING":
        raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled")

    transfer.status = "CANCELLED"
    db.commit()
    db.refresh(transfer)
    return transfer_dict(transfer)


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferResponse])
def list_customer_transfers(
    customer_id: int,
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    if status is not None and status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status filter")

    query = db.query(Transfer).filter(Transfer.customer_id == customer_id)
    if status:
        query = query.filter(Transfer.status == status)
    transfers = query.order_by(Transfer.created_at.desc(), Transfer.id.desc()).all()
    return [transfer_dict(transfer) for transfer in transfers]


@app.on_event("startup")
def create_local_tables():
    from app.database import engine

    Base.metadata.create_all(bind=engine)


web_dir = Path(__file__).resolve().parent.parent / "web"
app.mount("/", StaticFiles(directory=str(web_dir), html=True), name="web")

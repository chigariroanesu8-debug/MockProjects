from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Customer, Recipient, Transfer


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    db = TestingSession()
    customer = Customer(full_name="Amina Bello", email="amina@example.com")
    other = Customer(full_name="Noah Williams", email="noah@example.com")
    db.add_all([customer, other])
    db.flush()
    recipient = Recipient(customer_id=customer.id, full_name="Lagos Market", account_number="123", bank_details="Sample Bank")
    other_recipient = Recipient(customer_id=other.id, full_name="Other Market", account_number="456", bank_details="Other Bank")
    db.add_all([recipient, other_recipient])
    db.flush()
    paid = Transfer(customer_id=customer.id, recipient_id=recipient.id, amount=Decimal("100.00"), fee=Decimal("3.00"), total=Decimal("103.00"), status="PAID")
    db.add(paid)
    db.commit()

    def override_db():
        test_db = TestingSession()
        try:
            yield test_db
        finally:
            test_db.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client, TestingSession

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.mark.parametrize("amount", [5, 5000])
def test_rejects_amount_outside_range(client, amount):
    test_client, _ = client
    response = test_client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": amount})
    assert response.status_code == 400
    assert "error" in response.json()


def test_recipient_must_belong_to_customer(client):
    test_client, _ = client
    response = test_client.post("/transfers", json={"customerId": 1, "recipientId": 2, "amount": 100})
    assert response.status_code == 400
    assert response.json()["error"] == "Recipient does not belong to this customer"


def test_successful_creation_has_correct_fee_and_total(client):
    test_client, _ = client
    response = test_client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100})
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "PENDING"
    assert Decimal(str(data["fee"])) == Decimal("3.00")
    assert Decimal(str(data["total"])) == Decimal("103.00")


def test_cancel_returns_409_for_paid_transfer(client):
    test_client, _ = client
    response = test_client.patch("/transfers/1/cancel")
    assert response.status_code == 409
    assert "PENDING" in response.json()["error"]


def test_health_and_customer_transfer_listing(client):
    test_client, _ = client
    assert test_client.get("/health").status_code == 200
    response = test_client.get("/customers/1/transfers")
    assert response.status_code == 200
    assert len(response.json()) >= 1

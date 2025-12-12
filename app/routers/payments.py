from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Payment
from app.schemas import PaymentCreate, PaymentUpdate, PaymentResponse
from app.services.payment_service import PaymentService

router = APIRouter()


@router.post("/", response_model=PaymentResponse)
def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """Create a new payment"""
    db_payment = Payment(**payment.dict())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment


@router.get("/", response_model=List[PaymentResponse])
def read_payments(
    skip: int = 0,
    limit: int = 100,
    event_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all payments, optionally filtered by event"""
    query = db.query(Payment)
    if event_id:
        query = query.filter(Payment.eventId == event_id)
    payments = query.order_by(Payment.createdAt.desc()).offset(skip).limit(limit).all()
    return payments


@router.get("/{payment_id}", response_model=PaymentResponse)
def read_payment(payment_id: int, db: Session = Depends(get_db)):
    """Get a specific payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


@router.post("/{payment_id}/process", response_model=PaymentResponse)
async def process_payment(payment_id: int, db: Session = Depends(get_db)):
    """Process a pending payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    if payment.paymentStatus.value != "PENDING":
        raise HTTPException(status_code=400, detail="Payment is not pending")
    
    processed_payment = await PaymentService.process_payment(
        payment.eventId,
        payment.amount,
        payment.paymentMethod
    )
    return processed_payment


@router.post("/{payment_id}/refund", response_model=PaymentResponse)
async def refund_payment(payment_id: int, db: Session = Depends(get_db)):
    """Refund a paid payment"""
    refunded_payment = await PaymentService.refund_payment(payment_id)
    return refunded_payment


@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(payment_id: int, payment_update: PaymentUpdate, db: Session = Depends(get_db)):
    """Update a payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    update_data = payment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)
    
    db.commit()
    db.refresh(payment)
    return payment


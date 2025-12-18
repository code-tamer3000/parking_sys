from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Payment, ParkingEvent, PaymentStatus
from app.schemas import PaymentCreate, PaymentUpdate, PaymentResponse
from app.services.payment_service import PaymentService

router = APIRouter()


@router.get("/pending/{user_id}", response_model=List[PaymentResponse])
def get_pending_payments(user_id: int, db: Session = Depends(get_db)):
    """Get all unpaid (pending or failed) payments for a specific user"""
    # Join Payment with ParkingEvent to filter by user
    # Include PENDING and FAILED payments (exclude CANCELLED)
    unpaid_payments = db.query(Payment).join(
        ParkingEvent, Payment.eventId == ParkingEvent.id
    ).filter(
        ParkingEvent.userId == user_id,
        Payment.paymentStatus.in_([PaymentStatus.PENDING, PaymentStatus.FAILED])
    ).order_by(Payment.createdAt.desc()).all()
    return unpaid_payments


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
    user_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all payments, optionally filtered by event or user"""
    query = db.query(Payment)
    if event_id:
        query = query.filter(Payment.eventId == event_id)
    if user_id:
        # Filter by user through ParkingEvent
        query = query.join(ParkingEvent, Payment.eventId == ParkingEvent.id).filter(
            ParkingEvent.userId == user_id
        )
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
    """Process a pending or failed payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Платёж не найден")
    
    # Allow retry for PENDING or FAILED payments
    if payment.paymentStatus.value not in ["PENDING", "FAILED"]:
        raise HTTPException(status_code=400, detail="Платёж уже оплачен или возвращён")
    
    try:
        processed_payment = await PaymentService.process_payment(
            payment.eventId,
            payment.amount,
            payment.paymentMethod
        )
        return processed_payment
    except ValueError as e:
        # Payment processing failed - status is now FAILED in DB, user can retry
        # Refresh payment to get updated status
        db.refresh(payment)
        raise HTTPException(status_code=402, detail=str(e))


@router.post("/{payment_id}/cancel", response_model=PaymentResponse)
def cancel_payment(payment_id: int, db: Session = Depends(get_db)):
    """Cancel a pending or failed payment (only for admin/operator)"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Платёж не найден")
    
    # Only allow canceling PENDING or FAILED payments
    if payment.paymentStatus.value not in ["PENDING", "FAILED"]:
        raise HTTPException(status_code=400, detail="Можно отменить только неоплаченные платежи")
    
    # Mark as cancelled
    payment.paymentStatus = PaymentStatus.CANCELLED
    db.commit()
    db.refresh(payment)
    return payment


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


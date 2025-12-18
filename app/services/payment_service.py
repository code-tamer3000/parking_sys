"""
Mock Payment Processing Service
In a real implementation, this would integrate with payment gateways.
"""
from decimal import Decimal
from datetime import datetime, timezone
import random
import string
from typing import Optional

from app.models import Payment, PaymentStatus, PaymentMethod
from app.database import SessionLocal

class PaymentService:
    """
    Mock payment processing service.
    In production, this would integrate with payment gateways like Stripe, PayPal, etc.
    """
    
    @staticmethod
    def generate_transaction_id() -> str:
        """Generate a mock transaction ID."""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    
    @staticmethod
    def calculate_amount(duration_minutes: int, hourly_rate: Decimal) -> Decimal:
        """
        Calculate parking fee based on duration and hourly rate.
        
        Args:
            duration_minutes: Parking duration in minutes
            hourly_rate: Hourly rate for the parking zone
            
        Returns:
            Calculated amount
        """
        # Round up to the nearest hour
        hours = (duration_minutes + 59) // 60
        return Decimal(hours) * hourly_rate
    
    @staticmethod
    async def process_payment(
        event_id: int,
        amount: Decimal,
        payment_method: PaymentMethod
    ) -> Payment:
        """
        Process a payment for a parking event.
        
        Args:
            event_id: ID of the parking event
            amount: Payment amount
            payment_method: Payment method (CASH or CARD)
            
        Returns:
            Payment object with updated status
        """
        db = SessionLocal()
        try:
            payment = db.query(Payment).filter(Payment.eventId == event_id).first()
            
            if not payment:
                raise ValueError(f"Payment not found for event {event_id}")
            
            # Mock payment processing
            # In production, this would call the actual payment gateway
            success_rate = 0.50  # 50% success rate for mock testing
            
            if random.random() < success_rate:
                payment.paymentStatus = PaymentStatus.PAID
                payment.transactionId = PaymentService.generate_transaction_id()
                payment.processedAt = datetime.now(timezone.utc)
                db.commit()
                db.refresh(payment)
                return payment
            else:
                # Payment failed - save FAILED status to DB
                payment.paymentStatus = PaymentStatus.FAILED
                payment.processedAt = datetime.now(timezone.utc)
                db.commit()
                db.refresh(payment)
                # Raise error so frontend knows payment failed
                raise ValueError("Ошибка обработки платежа. Пожалуйста, попробуйте ещё раз.")
        finally:
            db.close()
    
    @staticmethod
    async def create_payment(
        event_id: int,
        amount: Decimal,
        payment_method: PaymentMethod
    ) -> Payment:
        """
        Create a new payment record.
        
        Args:
            event_id: ID of the parking event
            amount: Payment amount
            payment_method: Payment method
            
        Returns:
            Created Payment object
        """
        db = SessionLocal()
        try:
            payment = Payment(
                eventId=event_id,
                amount=amount,
                paymentMethod=payment_method,
                paymentStatus=PaymentStatus.PENDING
            )
            db.add(payment)
            db.commit()
            db.refresh(payment)
            return payment
        finally:
            db.close()
    
    @staticmethod
    async def refund_payment(payment_id: int) -> Payment:
        """
        Process a refund for a payment.
        
        Args:
            payment_id: ID of the payment to refund
            
        Returns:
            Updated Payment object
        """
        db = SessionLocal()
        try:
            payment = db.query(Payment).filter(Payment.id == payment_id).first()
            
            if not payment:
                raise ValueError(f"Payment {payment_id} not found")
            
            if payment.paymentStatus != PaymentStatus.PAID:
                raise ValueError("Can only refund paid payments")
            
            payment.paymentStatus = PaymentStatus.REFUNDED
            payment.processedAt = datetime.now(timezone.utc)
            
            db.commit()
            db.refresh(payment)
            return payment
        finally:
            db.close()


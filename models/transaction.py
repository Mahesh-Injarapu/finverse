from dataclasses import dataclass
from typing import Optional


@dataclass
class Transaction:
    id: Optional[int]
    user_id: int
    transaction_type: str  # 'income' or 'expense'
    amount: float
    category: str
    payment_method: str
    description: Optional[str]
    transaction_date: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        if not data:
            return None
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id'),
            transaction_type=data.get('transaction_type'),
            amount=float(data.get('amount', 0.0)),
            category=data.get('category'),
            payment_method=data.get('payment_method', 'Cash'),
            description=data.get('description', ''),
            transaction_date=data.get('transaction_date'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'transaction_type': self.transaction_type,
            'amount': self.amount,
            'category': self.category,
            'payment_method': self.payment_method,
            'description': self.description,
            'transaction_date': self.transaction_date,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

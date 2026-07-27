from dataclasses import dataclass
from typing import Optional


@dataclass
class Budget:
    id: Optional[int]
    user_id: int
    category: str
    amount: float
    month: int
    year: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'Budget':
        if not data:
            return None
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id'),
            category=data.get('category'),
            amount=float(data.get('amount', 0.0)),
            month=int(data.get('month')),
            year=int(data.get('year')),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category': self.category,
            'amount': self.amount,
            'month': self.month,
            'year': self.year,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

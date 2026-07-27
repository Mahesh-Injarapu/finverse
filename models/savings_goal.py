from dataclasses import dataclass
from typing import Optional


@dataclass
class SavingsGoal:
    id: Optional[int]
    user_id: int
    goal_name: str
    target_amount: float
    saved_amount: float = 0.0
    target_date: Optional[str] = None
    status: str = 'active'
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'SavingsGoal':
        if not data:
            return None
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id'),
            goal_name=data.get('goal_name'),
            target_amount=float(data.get('target_amount', 0.0)),
            saved_amount=float(data.get('saved_amount', 0.0)),
            target_date=data.get('target_date'),
            status=data.get('status', 'active'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'goal_name': self.goal_name,
            'target_amount': self.target_amount,
            'saved_amount': self.saved_amount,
            'target_date': self.target_date,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

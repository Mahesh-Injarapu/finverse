from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class User:
    id: Optional[int]
    full_name: str
    username: str
    email: str
    password_hash: str
    preferred_currency: str = 'INR'
    theme: str = 'dark'
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        if not data:
            return None
        return cls(
            id=data.get('id'),
            full_name=data.get('full_name', ''),
            username=data.get('username', ''),
            email=data.get('email', ''),
            password_hash=data.get('password_hash', ''),
            preferred_currency=data.get('preferred_currency', 'INR'),
            theme=data.get('theme', 'dark'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def to_dict(self, include_sensitive: bool = False) -> dict:
        data = {
            'id': self.id,
            'full_name': self.full_name,
            'username': self.username,
            'email': self.email,
            'preferred_currency': self.preferred_currency,
            'theme': self.theme,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
        if include_sensitive:
            data['password_hash'] = self.password_hash
        return data

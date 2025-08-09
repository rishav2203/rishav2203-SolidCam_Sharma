from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

@dataclass
class Lead:
    id: Optional[int]
    name: str
    email: str
    company: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    interest_level: int = 1
    created_at: datetime = datetime.now()
    status: str = "new"

@dataclass
class Conversation:
    id: Optional[int]
    lead_id: int
    message: str
    response: str
    timestamp: datetime = datetime.now()

@dataclass
class Interest:
    id: Optional[int]
    lead_id: int
    feature: str
    pain_point: str
    timestamp: datetime = datetime.now()

@dataclass
class Reseller:
    id: Optional[int]
    name: str
    contact: str
    email: str
    regions: str
    capabilities: Optional[str] = None
    languages: Optional[str] = None
from dataclasses import dataclass
from datetime import datetime

@dataclass
class StatusInterval:
    status_name: str
    started_at: datetime
    ended_at: datetime|None
   
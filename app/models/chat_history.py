from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime, timezone
from app.extensions import Base


class ChatHistory(Base):
    """
    Menyimpan riwayat percakapan antara user dan AI shoe advisor.
    role: 'user' atau 'assistant'
    """
    __tablename__ = "chat_history"

    id         = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False, index=True)
    role       = Column(String(20), nullable=False)   # 'user' | 'assistant'
    message    = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

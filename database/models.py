from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, DateTime, Text, String, Integer
from sqlalchemy import UniqueConstraint, MetaData, ForeignKeyConstraint, Identity, ForeignKey


metadata = MetaData()
Base = declarative_base(metadata=metadata)


class Card(Base):
    __tablename__ = 'cards'

    card_number = Column(String(12), primary_key=True)
    cardholder_name = Column(String(100), nullable=False)
    expiration_month = Column(String(2), nullable=False)
    expiration_year = Column(String(2), nullable=False)
    cvv = Column(String(3), nullable=False)
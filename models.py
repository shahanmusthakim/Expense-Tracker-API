from database import Base
from sqlalchemy import Integer,String,Column,ForeignKey,Float,Date


class Transaction (Base):
    __tablename__='transaction'
    id=Column(Integer,primary_key=True)
    title=Column(String)
    amount=Column(Float)
    type=Column(String)
    category=Column(String)
    date=Column(Date)
    owner_id=Column(Integer,ForeignKey('users.id'))


class Users(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True)
    username=Column(String,unique=True)
    email=Column(String,unique=True)
    hash_password=Column(String)
    

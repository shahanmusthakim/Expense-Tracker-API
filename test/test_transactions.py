from fastapi import status
from main import app 
from test.test_main import client
from router.auth import get_current_user
from models import Transaction
from database import SessionLocal
import datetime

def test_transactions():
    db = SessionLocal()
    try:
        db.query(Transaction).filter(Transaction.id == 99).delete()
        todo = Transaction(
            id=99,
            title='testing',
            amount=11.5,
            type='income',
            category='testing',
            date=datetime.date(2027, 1, 1),
            owner_id=1
        )
        db.add(todo)
        db.commit()
    finally:
        db.close()

def override_get_current_user():
    return{
        'id':1,
        'username':'testuser'
    }

app.dependency_overrides[get_current_user]=override_get_current_user

def test_Get_All_Transactions():
    response=client.get('/transactions')
    assert response.status_code==status.HTTP_200_OK


def test_Get_Transaction_By_ID():
    response=client.get('/transactions/99')
    assert response.status_code==status.HTTP_200_OK

def test_Create_Transaction():
    db = SessionLocal()
    try:
        db.query(Transaction).filter(Transaction.id == 99).delete()
        db.commit()
    finally:
        db.close()

    request_data = {
        'id': 99,
        'title': 'Lunch',
        'amount': 25.0,
        'type': 'income',
        'category': 'Food',
        'date': '2027-01-01',
    }
    response=client.post('/transactions',json=request_data)
    assert response.status_code==status.HTTP_201_CREATED
    assert response.json()=={'message':'Transaction create successfully'}

def test_Update_Transaction():
    request_data={
    "title": "updated"
    }
    response=client.put('/transactions/99',json=request_data)
    assert response.status_code==status.HTTP_200_OK
    assert response.json()=={'message':"Transaction updated  successfully"}

def test_Delete_Transaction():
    response=client.delete('/transactions/99')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()=={'message':"Delete Transaction successfully"}
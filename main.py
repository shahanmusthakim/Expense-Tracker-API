from fastapi import FastAPI,Depends,HTTPException,Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import models 
from pydantic import BaseModel,Field
from models import Transaction
from typing import Annotated
from database import engine,SessionLocal
from typing import Optional
from router import auth
from router.auth import get_current_user
import datetime

app=FastAPI()
models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

class transaction(BaseModel):
    id:int
    title:str
    amount:float
    type:str
    category:str
    date:datetime.date

class updated_Transaction(BaseModel):
    title:Optional[str]=Field(default=None)
    amount:Optional[float]=Field(default=None)
    type:Optional[str]=Field(default=None)
    category:Optional[str]=Field(default=None)
    date:Optional[datetime.date]=Field(default=None)

@app.post('/transactions')
def Create_Transaction(user:user_dependency,db:db_dependency,new_transaction:transaction):
    
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')

    if new_transaction.amount<=0:
        raise HTTPException(status_code=400,detail={"message":"amount must be a positive number"})
    
    if new_transaction.type  not in ["income","expense"]:
        raise HTTPException(status_code=400,detail={"message":" type must be either \"income\" or \"expense\""})

    Transaction_model=Transaction(**new_transaction.model_dump(),owner_id=user.get('id'))
    try:
        db.add(Transaction_model)
        db.commit()
    except:
        db.rollback()
        raise HTTPException(status_code=400,detail="Transaction ID already exists")
    return JSONResponse(status_code=201,content={'message':'Transaction create successfully'})


@app.get('/transactions')
def Get_All_Transactions(user:user_dependency,db:db_dependency):
    if user is None:
            raise HTTPException(status_code=401,detail='Authenticated failed')
    return db.query(Transaction).filter(user.get('id')==Transaction.owner_id).all()


@app.get("/transactions/filter")
def Transaction_Filtering(
    user: user_dependency,
    db: db_dependency,
    type: Optional[str]=Query(default=None,description="income or expense"),
    category: Optional[str]=Query(default=None,description="e.g. Food"),
    minimum_amount: Optional[float]=Query(default=None,ge=0),
    maximum_amount: Optional[float]=Query(default=None,ge=0),
):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication failed")
    if type is not None and type not in ["income","expense"]:
        raise HTTPException(status_code=400, detail='type must be either "income" or "expense"')
    if minimum_amount is not None and maximum_amount is not None and minimum_amount > maximum_amount:
        raise HTTPException(status_code=400, detail="minimum_amount cannot be greater than maximum_amount")

    query = db.query(Transaction).filter(Transaction.owner_id == user.get("id"))

    if type is not None:
        query=query.filter(Transaction.type==type)
    if category is not None:
        query=query.filter(Transaction.category==category)
    if minimum_amount is not None:
        query=query.filter(Transaction.amount>=minimum_amount)
    if maximum_amount is not None:
        query=query.filter(Transaction.amount<=maximum_amount)

    return query.all()

@app.get('/transactions/{transaction_id}')
def Get_Transaction_By_ID(user:user_dependency,db:db_dependency,transaction_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')
    specific_transactions= db.query(Transaction).filter(user.get('id')==Transaction.owner_id).filter(Transaction.id==transaction_id).first()
    if specific_transactions is not None:
        return specific_transactions
    else:
        raise HTTPException(404,detail='Transaction Not found')


@app.put('/transactions/{transaction_id}')
def Update_Transaction(user:user_dependency,db:db_dependency,transaction_id:int,transaction_update:updated_Transaction):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')

    if transaction_update.amount is not None and transaction_update.amount<=0:
            raise HTTPException(status_code=400,detail={"message":"amount must be a positive number"})
        
    if transaction_update.type is not None and transaction_update.type not in ["income","expense"]:
        raise HTTPException(status_code=400,detail={"message":" type must be either \"income\" or \"expense\""})
    
    update= db.query(Transaction).filter(user.get('id')==Transaction.owner_id).filter(Transaction.id==transaction_id).first()
    if update is None:
        raise HTTPException(status_code=404,detail="Transaction not found")
    
    updated_data=transaction_update.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(update,key,value)
    db.commit()
    return JSONResponse(status_code=200,content={'message':"Transaction updated  successfully"})

@app.delete('/transactions/{transaction_id}')
def Delete_Transaction(user:user_dependency,db:db_dependency,transaction_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')
        
    transaction= db.query(Transaction).filter(user.get('id')==Transaction.owner_id).filter(Transaction.id==transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404,detail="Transaction not found")
    db.query(Transaction).filter(user.get('id')==Transaction.owner_id).filter(Transaction.id==transaction_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={'message':"Delete Transaction successfully"})



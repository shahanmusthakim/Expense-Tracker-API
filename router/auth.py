from fastapi import HTTPException,APIRouter,Depends
from pydantic import BaseModel
from datetime import timedelta,datetime,timezone
from sqlalchemy.orm import Session
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt

router=APIRouter()

SECRET_KEY='8454f5363ce5f49b5a1d3df8d91af3d8bb0ee421004b241aae94bd7d21028561'
ALGORITHM='HS256'


OAUTH2_Bearer=OAuth2PasswordBearer(tokenUrl='/auth/login')

bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_access_token(username:str,user_id:int,expires_delta:timedelta):
    encode={'sub':username,'id':user_id}
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:Annotated[str,Depends(OAUTH2_Bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        if username is None or user_id is None:
            raise HTTPException(status_code=401,detail='No User found')
        return {'username':username,'id':user_id}
    except:
        raise HTTPException(status_code=401,detail='Could not validate')


def Authenticate_user(username,password,db):
    user=db.query(Users).filter(Users.username==username).first()
    if user is  None:
        return False
    if bcrypt_context.verify(password,user.hash_password):
        return user
    return False


db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

class create_Users(BaseModel):
    id:int
    username: str
    email: str
    password: str



@router.post('/auth/register')
def register_user(db:db_dependency,new_user:create_Users):
    user=Users(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        hash_password=bcrypt_context.hash(new_user.password)
    )
    try:
        db.add(user)
        db.commit()
    except:
        db.rollback()
        raise HTTPException(status_code=400,detail="ID, username or email already exists")
    return JSONResponse(status_code=201,content={'message':'New user registered successfully'})


@router.post('/auth/login')
def login_user(db:db_dependency,form_data:Annotated[OAuth2PasswordRequestForm,Depends()]):
    user=Authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=401,detail='Authenticated failed')
    token=create_access_token(user.username,user.id,timedelta(minutes=30))
    return {'access_token':token,'token_type':'bearer'}
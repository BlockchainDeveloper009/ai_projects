from fastapi import APIRouter, HTTPException, Depends
from app.api.auth import get_current_user
from app.models.user import User
from app.models.item import Item

router = APIRouter()


@router.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {"msg": f"Hello, {current_user.username}. You are authenticated!"}

# In-memory "databases"
users = ["admin","user1","user2"]
items = ["item1","item2","item3"]

from fastapi import APIRouter, Depends
from app.api.auth import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {"msg": f"Hello, {current_user.username}. You are authenticated!"}
@router.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}

# User endpoints
@router.post("/users/", response_model=User)
def create_user(user: User):
    users.append(user)
    return user

@router.get("/users/", response_model=list[User])
def list_users():
    return users

@router.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    for user in users:
        if user.id == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")

# Item endpoints
@router.post("/items/", response_model=Item)
def create_item(item: Item):
    items.append(item)
    return item

@router.get("/items/", response_model=list[Item])
def list_items():
    return items

@router.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    for item in items:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")
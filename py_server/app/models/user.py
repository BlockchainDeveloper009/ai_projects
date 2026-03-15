from pydantic import BaseModel

class User(BaseModel):
    id: int
    username: str

class UserInDB(User):
    hashed_password: str

fake_user_db = {
    "alice": UserInDB(
        id=1,
        username="alice",
        hashed_password="$2b$12$DV4/W.do4EbFvHU1Bmo9/.bN5wXcFvOaPdr9LTd9o/CQhZ5fM7fye"  # Replace with real hash!
    )
}
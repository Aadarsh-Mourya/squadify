from fastapi import APIRouter


home_router = APIRouter()

@home_router.get("/")
def read_root():
    return {"message": "Welcome to Squadify API"}
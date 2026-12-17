from fastapi import FastAPI

backend = FastAPI()

@backend.get("/ip")
async def get_ip():
    return {"message": "Hello from Upstream Backend Server!"}
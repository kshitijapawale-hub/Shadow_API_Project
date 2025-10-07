# demo_api.py
from fastapi import FastAPI
from pydantic import BaseModel
import random

app = FastAPI()

class Order(BaseModel):
    item: str
    qty: int = 1

# Documented APIs
@app.get("/api/products")
def get_products():
    return {"products": ["p1", "p2", "p3"]}

@app.get("/api/login")
def get_users():
    return {"users": ["alice", "bob", "carol"]}

@app.post("/api/feedback")
def create_feedback(order: Order):
    return {"status": "ok", "order": order}

# Shadow / undocumented APIs
@app.get("/internal/secret")
def internal_secret():
    return {"secret": True, "uptime": random.random()}

@app.post("/debug/info")
def debug_info(payload: dict):
    return {"debug": True, "received": payload}

@app.post("/admin/delete")
def admin_delete(payload: dict):
    return {"deleted_id": payload.get("id", None)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("demo_api:app", host="127.0.0.1", port=8000, reload=True)

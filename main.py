from fastapi import FastAPI
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise Exception("MONGO_URI is missing in .env file")

app = FastAPI()

class Student(BaseModel):
    name: str
    age: int
    city: str
    course: str

@app.on_event("startup")
async def startup_db():
    app.mongodb_client = AsyncIOMotorClient(MONGO_URI)
    app.db = app.mongodb_client["euron"]

@app.on_event("shutdown")
async def shutdown_db():
    app.mongodb_client.close()

@app.post("/euron/student_insert")
async def insert_student(stu: Student):
    result = await app.db["euron_coll"].insert_one(stu.dict())
    return {"inserted_id": str(result.inserted_id)}


from bson import ObjectId

@app.get("/student/get_data")
async def get_data():
    collection = app.db["euron_coll"]
    
    results = []
    async for doc in collection.find({}):
        doc["_id"] = str(doc["_id"])  # convert ObjectId to string
        results.append(doc)
    
    return results

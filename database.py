from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["ai_voice_hr"]
collection = db["calls"]

def save_call_log(log):
    collection.insert_one(log)

def get_all_calls():
    return list(collection.find())

from flask import Flask
from flask_pymongo import PyMongo
import datetime

app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb://localhost:27017/yourdbname"
mongo = PyMongo(app)

# Example insert
mongo.db.userchats.insert_one({
    "userId": "123",
    "chats": [
        {
            "_id": "chat1",
            "title": "First Chat",
            "createdAt": datetime.datetime.utcnow()
        }
    ],
    "createdAt": datetime.datetime.utcnow(),
    "updatedAt": datetime.datetime.utcnow()
})

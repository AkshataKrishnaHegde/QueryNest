from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_pymongo import PyMongo
from imagekitio import ImageKit
from dotenv import load_dotenv
import os
from bson.objectid import ObjectId
import datetime

load_dotenv()

app = Flask(__name__)

# CORS
CORS(app, supports_credentials=True, origins=[os.getenv("CLIENT_URL")])

# MongoDB connection
app.config["MONGO_URI"] = os.getenv("MONGO")
mongo = PyMongo(app)

# ImageKit
imagekit = ImageKit(
    public_key=os.getenv("IMAGE_KIT_PUBLIC_KEY"),
    private_key=os.getenv("IMAGE_KIT_PRIVATE_KEY"),
    url_endpoint=os.getenv("IMAGE_KIT_ENDPOINT")
)

# --------- Mock Clerk Middleware (replace with real JWT check) ----------
def require_auth(f):
    def wrapper(*args, **kwargs):
        # Normally: decode Clerk token here
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"error": "Unauthenticated!"}), 401
        # Dummy userId from token
        request.user_id = "12345"  
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper
# -----------------------------------------------------------------------


# Upload auth params
@app.route("/api/upload", methods=["GET"])
def upload():
    result = imagekit.get_authentication_parameters()
    return jsonify(result)


# Create new chat
@app.route("/api/chats", methods=["POST"])
@require_auth
def create_chat():
    user_id = request.user_id
    text = request.json.get("text")

    try:
        # Create new chat
        chat = {
            "userId": user_id,
            "history": [{"role": "user", "parts": [{"text": text}]}],
            "createdAt": datetime.datetime.utcnow()
        }
        chat_id = mongo.db.chats.insert_one(chat).inserted_id

        # Check if userchats exists
        user_chats = mongo.db.userchats.find_one({"userId": user_id})

        if not user_chats:
            new_user_chats = {
                "userId": user_id,
                "chats": [
                    {
                        "_id": str(chat_id),
                        "title": text[:40],
                        "createdAt": datetime.datetime.utcnow()
                    }
                ]
            }
            mongo.db.userchats.insert_one(new_user_chats)
        else:
            mongo.db.userchats.update_one(
                {"userId": user_id},
                {"$push": {"chats": {"_id": str(chat_id), "title": text[:40], "createdAt": datetime.datetime.utcnow()}}}
            )

        return jsonify({"chatId": str(chat_id)}), 201

    except Exception as e:
        print(e)
        return "Error creating chat!", 500


# Get user chats
@app.route("/api/userchats", methods=["GET"])
@require_auth
def get_user_chats():
    user_id = request.user_id
    try:
        user_chats = mongo.db.userchats.find_one({"userId": user_id})
        if not user_chats:
            return jsonify([])
        user_chats["_id"] = str(user_chats["_id"])
        return jsonify(user_chats)
    except Exception as e:
        print(e)
        return "Error fetching userchats!", 500


# Get specific chat
@app.route("/api/chats/<id>", methods=["GET"])
@require_auth
def get_chat(id):
    user_id = request.user_id
    try:
        chat = mongo.db.chats.find_one({"_id": ObjectId(id), "userId": user_id})
        if not chat:
            return jsonify({"error": "Not found"}), 404
        chat["_id"] = str(chat["_id"])
        return jsonify(chat)
    except Exception as e:
        print(e)
        return "Error fetching chat!", 500


# Update chat with new Q/A
@app.route("/api/chats/<id>", methods=["PUT"])
@require_auth
def update_chat(id):
    user_id = request.user_id
    data = request.json
    question, answer, img = data.get("question"), data.get("answer"), data.get("img")

    new_items = []
    if question:
        item = {"role": "user", "parts": [{"text": question}]}
        if img:
            item["img"] = img
        new_items.append(item)
    new_items.append({"role": "model", "parts": [{"text": answer}]})

    try:
        mongo.db.chats.update_one(
            {"_id": ObjectId(id), "userId": user_id},
            {"$push": {"history": {"$each": new_items}}}
        )
        return jsonify({"message": "Chat updated"}), 200
    except Exception as e:
        print(e)
        return "Error adding conversation!", 500


# Error handler
@app.errorhandler(401)
def unauthorized(e):
    return "Unauthenticated!", 401


# ----------- Production: serve React build ------------
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    root_dir = os.path.join(os.getcwd(), "client/dist")
    if path != "" and os.path.exists(os.path.join(root_dir, path)):
        return send_from_directory(root_dir, path)
    else:
        return send_from_directory(root_dir, "index.html")
# -------------------------------------------------------


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", 3000)), debug=True)

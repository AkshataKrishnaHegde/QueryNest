from mongoengine import Document, StringField, ListField, EmbeddedDocument, EmbeddedDocumentField, DateTimeField
import datetime

# Define embedded structure for "parts"
class Part(EmbeddedDocument):
    text = StringField(required=True)

# Define embedded structure for each history entry
class HistoryEntry(EmbeddedDocument):
    role = StringField(required=True, choices=["user", "model"])
    parts = ListField(EmbeddedDocumentField(Part))
    img = StringField(required=False)

# Define main Chat schema
class Chat(Document):
    userId = StringField(required=True)
    history = ListField(EmbeddedDocumentField(HistoryEntry))
    created_at = DateTimeField(default=datetime.datetime.utcnow)
    updated_at = DateTimeField(default=datetime.datetime.utcnow)

    meta = {
        'collection': 'chat'  # optional: sets MongoDB collection name
    }

import firebase_admin
from firebase_admin import credentials, firestore
import os

def init_firebase():
    cred = credentials.Certificate(os.getenv("FIREBASE_CREDENTIALS"))
    firebase_admin.initialize_app(cred)
    return firestore.client()

import firebase_admin
from firebase_admin import credentials, firestore, auth, storage
import os
import json
from config import Config

class FirebaseManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not FirebaseManager._initialized:
            self.initialize_firebase()
            FirebaseManager._initialized = True
    
    def initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if already initialized
            firebase_admin.get_app()
        except ValueError:
            # Try to initialize with service account file
            try:
                if os.path.exists(Config.FIREBASE_SERVICE_ACCOUNT_KEY_PATH):
                    cred = credentials.Certificate(Config.FIREBASE_SERVICE_ACCOUNT_KEY_PATH)
                    firebase_admin.initialize_app(cred, {
                        'storageBucket': Config.FIREBASE_CONFIG['storageBucket']
                    })
                    print("Firebase initialized with service account")
                else:
                    # Initialize with application default credentials
                    cred = credentials.ApplicationDefault()
                    firebase_admin.initialize_app(cred, {
                        'projectId': Config.FIREBASE_CONFIG['projectId'],
                        'storageBucket': Config.FIREBASE_CONFIG['storageBucket']
                    })
                    print("Firebase initialized with default credentials")
            except Exception as e:
                print(f"Error initializing Firebase: {e}")
                raise
        
        self.db = firestore.client()
        self.bucket = storage.bucket()
    
    def get_user_by_uid(self, uid):
        """Get user data from Firestore"""
        try:
            user_doc = self.db.collection('users').document(uid).get()
            if user_doc.exists:
                return user_doc.to_dict()
            return None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def create_user_profile(self, uid, email, display_name=None):
        """Create user profile in Firestore"""
        user_data = {
            'uid': uid,
            'email': email,
            'display_name': display_name or email.split('@')[0],
            'created_at': firestore.SERVER_TIMESTAMP,
            'updated_at': firestore.SERVER_TIMESTAMP,
            'preferences': Config.DEFAULT_PREFERENCES,
            'stats': {
                'total_transactions': 0,
                'total_income': 0,
                'total_expense': 0
            }
        }
        
        self.db.collection('users').document(uid).set(user_data)
        return user_data
    
    def verify_token(self, token):
        """Verify Firebase ID token"""
        try:
            decoded_token = auth.verify_id_token(token)
            return decoded_token
        except Exception as e:
            print(f"Token verification failed: {e}")
            return None

# Global Firebase manager instance
firebase_manager = FirebaseManager()
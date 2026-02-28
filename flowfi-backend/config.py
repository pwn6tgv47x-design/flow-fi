import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask Configuration
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5000,http://127.0.0.1:5000').split(',')
    
    # Firebase Configuration (from your frontend config)
    FIREBASE_CONFIG = {
        #"apiKey": "AIzaSyBf1WWVg8j3BCtcgXfQQ3nlARMb6DvoI2Q",
        "authDomain": "expense-tracker-2e290.firebaseapp.com",
        "projectId": "expense-tracker-2e290",
        "storageBucket": "expense-tracker-2e290.firebasestorage.app",
        "messagingSenderId": "851794720083",
        "appId": "1:851794720083:web:2c69f275eecc4e03e35da6"
    }
    
    # Path to Firebase Admin SDK service account key
    # Download this from Firebase Console > Project Settings > Service Accounts
    FIREBASE_SERVICE_ACCOUNT_KEY_PATH = os.getenv(
        'FIREBASE_SERVICE_ACCOUNT_KEY_PATH', 
        'serviceAccountKey.json'
    )
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
    
    # Default user preferences
    DEFAULT_PREFERENCES = {
        'hourly_wage': 500,
        'reference_cost': 2000,
        'currency': 'INR',
        'theme': 'light',
        'notifications': True
    }
"""Authentication service - handles JWT tokens and password hashing."""
import jwt
import datetime
import os
from werkzeug.security import generate_password_hash, check_password_hash
from backend.models.user import create_user, get_user_by_username, get_user_by_email, get_user_by_id, update_last_login

SECRET_KEY = os.environ.get('SECRET_KEY', 'CryptoLearn_SuperSecret_Key_2024_!@#')
TOKEN_EXPIRY_HOURS = 24


def register_user(username, email, password, display_name=None):
    """Register a new user. Returns user_id or raises exception."""
    if not username or not email or not password:
        raise ValueError('يرجى ملء جميع الحقول')
    
    if len(username) < 3:
        raise ValueError('اسم المستخدم يجب أن يكون 3 أحرف على الأقل')
    
    if len(password) < 4:
        raise ValueError('كلمة المرور يجب أن تكون 4 أحرف على الأقل')
    
    if '@' not in email:
        raise ValueError('البريد الإلكتروني غير صالح')
    
    # Check if username exists
    if get_user_by_username(username):
        raise ValueError('اسم المستخدم مستخدم بالفعل')
    
    # Check if email exists
    if get_user_by_email(email):
        raise ValueError('البريد الإلكتروني مسجل بالفعل')
    
    password_hash = generate_password_hash(password)
    user_id = create_user(username, email, password_hash, display_name)
    return user_id


def login_user(username, password):
    """Authenticate user and return JWT token."""
    if not username or not password:
        raise ValueError('يرجى ملء جميع الحقول')
    
    user = get_user_by_username(username)
    if not user:
        raise ValueError('اسم المستخدم أو كلمة المرور غير صحيحة')
    
    if not check_password_hash(user['password'], password):
        raise ValueError('اسم المستخدم أو كلمة المرور غير صحيحة')
    
    update_last_login(user['id'])
    
    token = generate_token(user['id'], user['username'])
    return {
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'display_name': user['display_name'] or user['username'],
            'email': user['email']
        }
    }


def generate_token(user_id, username):
    """Generate JWT token."""
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRY_HOURS),
        'iat': datetime.datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')


def verify_token(token):
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_current_user(token):
    """Get current user from token."""
    payload = verify_token(token)
    if not payload:
        return None
    user = get_user_by_id(payload['user_id'])
    if not user:
        return None
    return dict(user)

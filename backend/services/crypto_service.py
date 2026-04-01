"""Cryptography service - handles all crypto operations."""
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import hashlib
import rsa
import base64

# Fixed AES key for demo
AES_KEY = hashlib.sha256(b'CryptoLearnPlatformKey2024').digest()

# RSA keys generated once
RSA_PUBLIC_KEY, RSA_PRIVATE_KEY = rsa.newkeys(2048)


def encrypt_text(text):
    """Encrypt text using AES-256-CBC."""
    cipher = AES.new(AES_KEY, AES.MODE_CBC)
    iv = cipher.iv
    encrypted = cipher.encrypt(pad(text.encode('utf-8'), AES.block_size))
    result = base64.b64encode(iv + encrypted).decode('utf-8')
    return {
        'result': result,
        'algorithm': 'AES-256-CBC',
        'key_size': '256 بت',
        'mode': 'CBC'
    }


def decrypt_text(encrypted_text):
    """Decrypt text using AES-256-CBC."""
    raw = base64.b64decode(encrypted_text)
    iv = raw[:16]
    encrypted = raw[16:]
    cipher = AES.new(AES_KEY, AES.MODE_CBC, iv=iv)
    decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)
    return {
        'result': decrypted.decode('utf-8'),
        'algorithm': 'AES-256-CBC'
    }


def hash_text(text, algorithm='sha256'):
    """Hash text using specified algorithm."""
    algos = {
        'md5': hashlib.md5,
        'sha1': hashlib.sha1,
        'sha256': hashlib.sha256,
        'sha512': hashlib.sha512
    }
    if algorithm not in algos:
        raise ValueError('خوارزمية غير مدعومة')
    
    result = algos[algorithm](text.encode('utf-8')).hexdigest()
    return {
        'result': result,
        'algorithm': algorithm.upper(),
        'length': len(result)
    }


def sign_message(message):
    """Sign message using RSA-2048."""
    signature = rsa.sign(message.encode('utf-8'), RSA_PRIVATE_KEY, 'SHA-256')
    sig_b64 = base64.b64encode(signature).decode('utf-8')
    return {
        'signature': sig_b64,
        'message': message,
        'algorithm': 'RSA-2048 + SHA-256',
        'key_size': '2048 بت'
    }


def verify_signature(message, signature_b64):
    """Verify RSA signature."""
    sig_bytes = base64.b64decode(signature_b64)
    try:
        rsa.verify(message.encode('utf-8'), sig_bytes, RSA_PUBLIC_KEY)
        return {
            'valid': True,
            'message': 'التوقيع صحيح ✅ - الرسالة لم يتم تعديلها'
        }
    except rsa.VerificationError:
        return {
            'valid': False,
            'message': 'التوقيع غير صحيح ❌ - الرسالة قد تم تعديلها'
        }


def encrypt_file_data(file_data, original_filename):
    """Encrypt file data using AES-256-CBC."""
    filename_bytes = original_filename.encode('utf-8')
    filename_len = len(filename_bytes).to_bytes(4, 'big')
    header = filename_len + filename_bytes
    data_to_encrypt = header + file_data
    
    cipher = AES.new(AES_KEY, AES.MODE_CBC)
    iv = cipher.iv
    encrypted_data = cipher.encrypt(pad(data_to_encrypt, AES.block_size))
    return iv + encrypted_data


def decrypt_file_data(encrypted_raw):
    """Decrypt file data using AES-256-CBC."""
    iv = encrypted_raw[:16]
    encrypted_data = encrypted_raw[16:]
    cipher = AES.new(AES_KEY, AES.MODE_CBC, iv=iv)
    decrypted_data = unpad(cipher.decrypt(encrypted_data), AES.block_size)
    
    filename_len = int.from_bytes(decrypted_data[:4], 'big')
    original_filename = decrypted_data[4:4+filename_len].decode('utf-8')
    file_data = decrypted_data[4+filename_len:]
    return original_filename, file_data

"""CryptoLearn Platform - Main Application."""
from flask import Flask, render_template, send_file, jsonify, request, session
import os
from datetime import timedelta

# Initialize Flask
app = Flask(__name__, 
            template_folder='frontend/pages',
            static_folder='frontend/assets')

app.secret_key = os.environ.get('SECRET_KEY', 'CryptoLearn_SuperSecret_Key_2024_!@#')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'enc'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Initialize database
from backend.models.user import init_users_table
from backend.models.activity import init_activity_table
init_users_table()
init_activity_table()

# Register blueprints
from backend.routes.auth import auth_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.encryption import encryption_bp
from backend.routes.hashing import hashing_bp
from backend.routes.signature import signature_bp

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(encryption_bp)
app.register_blueprint(hashing_bp)
app.register_blueprint(signature_bp)


# ========== PAGE ROUTES ==========

@app.route('/')
def home():
    return render_template('home.html')


# ========== FILE ENCRYPTION API ==========

@app.route('/encrypt-file', methods=['POST'])
def encrypt_file():
    from backend.services.crypto_service import encrypt_file_data
    from backend.models.activity import log_activity
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'لم يتم اختيار ملف'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'لم يتم اختيار ملف'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'نوع الملف غير مدعوم'}), 400
        
        file_data = file.read()
        original_filename = file.filename
        file_size = len(file_data)
        
        encrypted_data = encrypt_file_data(file_data, original_filename)
        
        enc_filename = original_filename + '.enc'
        enc_path = os.path.join(UPLOAD_FOLDER, enc_filename)
        with open(enc_path, 'wb') as f:
            f.write(encrypted_data)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'file_encrypt', 'AES-256-CBC', original_filename)
        
        return jsonify({
            'success': True,
            'filename': enc_filename,
            'original_name': original_filename,
            'original_size': file_size,
            'encrypted_size': len(encrypted_data),
            'algorithm': 'AES-256-CBC',
            'download_url': f'/download/{enc_filename}'
        })
    except Exception as e:
        return jsonify({'error': f'خطأ في التشفير: {str(e)}'}), 500


@app.route('/decrypt-file', methods=['POST'])
def decrypt_file():
    from backend.services.crypto_service import decrypt_file_data
    from backend.models.activity import log_activity
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'لم يتم اختيار ملف'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'لم يتم اختيار ملف'}), 400
        
        if not file.filename.endswith('.enc'):
            return jsonify({'error': 'الملف يجب أن يكون بامتداد .enc'}), 400
        
        encrypted_raw = file.read()
        original_filename, file_data = decrypt_file_data(encrypted_raw)
        
        dec_filename = 'decrypted_' + original_filename
        dec_path = os.path.join(UPLOAD_FOLDER, dec_filename)
        with open(dec_path, 'wb') as f:
            f.write(file_data)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'file_decrypt', 'AES-256-CBC', original_filename)
        
        return jsonify({
            'success': True,
            'filename': dec_filename,
            'original_name': original_filename,
            'decrypted_size': len(file_data),
            'algorithm': 'AES-256-CBC',
            'download_url': f'/download/{dec_filename}'
        })
    except Exception as e:
        return jsonify({'error': 'فشل فك التشفير: الملف غير صالح أو تالف'}), 400


@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        if not os.path.exists(file_path):
            return jsonify({'error': 'الملف غير موجود'}), 404
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ========== RUN ==========

if __name__ == '__main__':
    # Get port from environment variable for deployment (default to 5000)
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

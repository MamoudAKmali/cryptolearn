"""Encryption routes."""
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from backend.services.crypto_service import encrypt_text, decrypt_text
from backend.models.activity import log_activity
from backend.routes.dashboard import login_required

encryption_bp = Blueprint('encryption', __name__)


@encryption_bp.route('/encrypt-page')
@login_required
def encrypt_page():
    return render_template('encrypt.html')


@encryption_bp.route('/encrypt', methods=['POST'])
def encrypt():
    try:
        data = request.get_json()
        text = data.get('text', '')
        if not text:
            return jsonify({'error': 'يرجى إدخال النص'}), 400
        
        result = encrypt_text(text)
        
        # Log activity if logged in
        if 'user_id' in session:
            log_activity(session['user_id'], 'encrypt', 'AES-256-CBC', text, result['result'])
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@encryption_bp.route('/decrypt', methods=['POST'])
def decrypt():
    try:
        data = request.get_json()
        encrypted_text = data.get('text', '')
        if not encrypted_text:
            return jsonify({'error': 'يرجى إدخال النص المشفر'}), 400
        
        result = decrypt_text(encrypted_text)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'decrypt', 'AES-256-CBC', encrypted_text, result['result'])
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': 'فشل فك التشفير: النص المشفر غير صالح'}), 400

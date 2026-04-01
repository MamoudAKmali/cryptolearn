"""Hashing routes."""
from flask import Blueprint, request, jsonify, render_template, session
from backend.services.crypto_service import hash_text
from backend.models.activity import log_activity
from backend.routes.dashboard import login_required

hashing_bp = Blueprint('hashing', __name__)


@hashing_bp.route('/hash-page')
@login_required
def hash_page():
    return render_template('hash.html')


@hashing_bp.route('/hash', methods=['POST'])
def hash_route():
    try:
        data = request.get_json()
        text = data.get('text', '')
        algorithm = data.get('algorithm', 'sha256')
        
        if not text:
            return jsonify({'error': 'يرجى إدخال النص'}), 400
        
        result = hash_text(text, algorithm)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'hash', algorithm.upper(), text, result['result'])
        
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

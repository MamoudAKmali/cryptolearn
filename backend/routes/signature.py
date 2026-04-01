"""Digital signature routes."""
from flask import Blueprint, request, jsonify, render_template, session
from backend.services.crypto_service import sign_message, verify_signature
from backend.models.activity import log_activity
from backend.routes.dashboard import login_required

signature_bp = Blueprint('signature', __name__)


@signature_bp.route('/signature-page')
@login_required
def signature_page():
    return render_template('signature.html')


@signature_bp.route('/sign', methods=['POST'])
def sign():
    try:
        data = request.get_json()
        message = data.get('message', '')
        if not message:
            return jsonify({'error': 'يرجى إدخال الرسالة'}), 400
        
        result = sign_message(message)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'sign', 'RSA-2048+SHA-256', message, result['signature'])
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@signature_bp.route('/verify', methods=['POST'])
def verify():
    try:
        data = request.get_json()
        message = data.get('message', '')
        signature = data.get('signature', '')
        
        if not message or not signature:
            return jsonify({'error': 'يرجى إدخال الرسالة والتوقيع'}), 400
        
        result = verify_signature(message, signature)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'verify', 'RSA-2048', message, result['message'])
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@signature_bp.route('/attack-page')
@login_required
def attack_page():
    return render_template('attack.html')


@signature_bp.route('/bruteforce', methods=['POST'])
def bruteforce():
    import hashlib
    import time
    import string
    
    try:
        data = request.get_json()
        target_hash = data.get('hash', '').strip().lower()
        if not target_hash:
            return jsonify({'error': 'يرجى إدخال الهاش'}), 400
        
        common_words = [
            'password', '123456', '12345678', 'admin', 'letmein',
            'welcome', 'monkey', 'dragon', 'master', 'login',
            'abc123', 'qwerty', 'password1', 'iloveyou', 'sunshine',
            'princess', 'football', 'shadow', 'superman', 'trustno1',
            'hello', 'charlie', 'donald', 'testtest', 'access',
            '1234', '12345', '123', 'test', 'pass',
            'root', 'toor', 'god', 'love', 'secret',
            'python', 'flask', 'crypto', 'hack', 'security',
            'ahmed', 'ali', 'mohammed', 'omar', 'hassan',
            'aaa', 'bbb', 'ccc', 'abc', 'xyz',
            '111', '222', '333', '444', '555',
            '666', '777', '888', '999', '000',
        ]
        
        for length in range(1, 4):
            for c1 in string.ascii_lowercase[:10]:
                word = c1 * length
                if word not in common_words:
                    common_words.append(word)
        
        start_time = time.time()
        attempts = 0
        found = False
        result_word = ''
        
        for word in common_words:
            attempts += 1
            word_hash = hashlib.md5(word.encode('utf-8')).hexdigest()
            if word_hash == target_hash:
                found = True
                result_word = word
                break
        
        elapsed = round(time.time() - start_time, 4)
        
        if 'user_id' in session:
            log_activity(session['user_id'], 'bruteforce', 'MD5 Dictionary', target_hash, 
                        f'Found: {result_word}' if found else 'Not found')
        
        if found:
            return jsonify({
                'found': True, 'password': result_word, 'attempts': attempts,
                'time': f'{elapsed} ثانية',
                'message': f'تم كسر الهاش! الكلمة الأصلية هي: {result_word}'
            })
        else:
            return jsonify({
                'found': False, 'attempts': attempts,
                'time': f'{elapsed} ثانية',
                'message': 'لم يتم العثور على الكلمة الأصلية في القاموس'
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@signature_bp.route('/file-encrypt-page')
@login_required
def file_encrypt_page():
    return render_template('file_encrypt.html')

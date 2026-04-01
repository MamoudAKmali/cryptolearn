"""Authentication routes."""
from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from backend.services.auth_service import register_user, login_user, verify_token, get_current_user

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Check if JSON API call
        if request.is_json:
            data = request.get_json()
            username = data.get('username', '').strip()
            password = data.get('password', '')
            remember = data.get('remember', False)
            
            try:
                result = login_user(username, password)
                session['token'] = result['token']
                session['user_id'] = result['user']['id']
                session['username'] = result['user']['username']
                session['display_name'] = result['user']['display_name']
                if remember:
                    session.permanent = True
                return jsonify({'success': True, 'redirect': '/dashboard', **result})
            except ValueError as e:
                return jsonify({'success': False, 'error': str(e)}), 400
        else:
            # Form submission
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            remember = request.form.get('remember') == 'on'
            
            try:
                result = login_user(username, password)
                session['token'] = result['token']
                session['user_id'] = result['user']['id']
                session['username'] = result['user']['username']
                session['display_name'] = result['user']['display_name']
                if remember:
                    session.permanent = True
                return redirect(url_for('dashboard.dashboard_page'))
            except ValueError as e:
                return render_template('login.html', error=str(e))
    
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
            username = data.get('username', '').strip()
            email = data.get('email', '').strip()
            password = data.get('password', '')
            display_name = data.get('display_name', '').strip()
            
            try:
                user_id = register_user(username, email, password, display_name)
                # Auto-login after registration
                result = login_user(username, password)
                session['token'] = result['token']
                session['user_id'] = result['user']['id']
                session['username'] = result['user']['username']
                session['display_name'] = result['user']['display_name']
                return jsonify({'success': True, 'redirect': '/dashboard'})
            except ValueError as e:
                return jsonify({'success': False, 'error': str(e)}), 400
        else:
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            display_name = request.form.get('display_name', '').strip()
            
            try:
                user_id = register_user(username, email, password, display_name)
                result = login_user(username, password)
                session['token'] = result['token']
                session['user_id'] = result['user']['id']
                session['username'] = result['user']['username']
                session['display_name'] = result['user']['display_name']
                return redirect(url_for('dashboard.dashboard_page'))
            except ValueError as e:
                return render_template('signup.html', error=str(e))
    
    return render_template('signup.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


@auth_bp.route('/api/auth/me')
def get_me():
    token = session.get('token')
    if not token:
        return jsonify({'error': 'غير مصرح'}), 401
    user = get_current_user(token)
    if not user:
        return jsonify({'error': 'جلسة منتهية'}), 401
    return jsonify({
        'id': user['id'],
        'username': user['username'],
        'display_name': user['display_name'],
        'email': user['email'],
        'created_at': user['created_at']
    })

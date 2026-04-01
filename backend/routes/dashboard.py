"""Dashboard routes."""
from flask import Blueprint, render_template, session, redirect, url_for, jsonify
from backend.models.activity import get_user_activities, get_user_stats
from backend.services.auth_service import verify_token

dashboard_bp = Blueprint('dashboard', __name__)


def login_required(f):
    """Decorator to require login."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        token = session.get('token')
        if token and not verify_token(token):
            session.clear()
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@dashboard_bp.route('/dashboard')
@login_required
def dashboard_page():
    user_id = session.get('user_id')
    username = session.get('display_name', session.get('username', 'مستخدم'))
    stats = get_user_stats(user_id)
    activities = get_user_activities(user_id, limit=10)
    return render_template('dashboard.html', 
                         username=username, 
                         stats=stats, 
                         activities=activities)


@dashboard_bp.route('/api/dashboard/stats')
@login_required
def api_stats():
    user_id = session.get('user_id')
    stats = get_user_stats(user_id)
    return jsonify(stats)


@dashboard_bp.route('/api/dashboard/activities')
@login_required
def api_activities():
    user_id = session.get('user_id')
    activities = get_user_activities(user_id, limit=20)
    return jsonify(activities)

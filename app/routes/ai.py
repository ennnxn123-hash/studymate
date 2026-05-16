"""
AI 学习助手路由 —— 本地知识库问答
"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash, jsonify)
from app.ai.knowledge import find_answer

ai_bp = Blueprint('ai', __name__)


def login_required(f):
    """登录检查装饰器"""
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get('user_id'):
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper


@ai_bp.route('/ai')
@login_required
def ai_page():
    """AI 助手页面"""
    return render_template('ai_assistant.html')


@ai_bp.route('/ai/chat', methods=['POST'])
@login_required
def ai_chat():
    """
    处理用户提问
    接收 JSON：{"question": "..."}
    返回 JSON：{"answer": "...", "matched": true/false}
    """
    data = request.get_json()
    question = data.get('question', '').strip() if data else ''

    if not question:
        return jsonify({'answer': '请输入你的问题', 'matched': False})

    answer, matched = find_answer(question)
    return jsonify({'answer': answer, 'matched': matched})

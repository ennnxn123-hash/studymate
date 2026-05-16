"""
错题本路由 —— 添加 / 删除 / 编辑 / 按科目搜索
"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash)
from app import db
from app.models import ErrorBook

notebook_bp = Blueprint('notebook', __name__)

# 科目映射 —— 代码 ↔ 中文名
SUBJECTS = {
    'math': '数学',
    'english': '英语',
    'cs': '计算机',
    'other': '其他',
}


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


@notebook_bp.route('/notebook')
@login_required
def notebook_list():
    """
    错题列表页
    支持按科目筛选：?subject=math
    支持关键词搜索：?q=关键词
    """
    user_id = session['user_id']
    subject_filter = request.args.get('subject', '')
    search_query = request.args.get('q', '').strip()

    query = ErrorBook.query.filter_by(user_id=user_id)

    # 按科目筛选
    if subject_filter in SUBJECTS:
        query = query.filter_by(subject=subject_filter)

    # 按关键词搜索标题
    if search_query:
        query = query.filter(
            ErrorBook.title.contains(search_query)
        )

    errors = query.order_by(ErrorBook.created_at.desc()).all()

    return render_template('notebook.html',
                           errors=errors,
                           subjects=SUBJECTS,
                           current_subject=subject_filter,
                           search_query=search_query)


@notebook_bp.route('/notebook/add', methods=['POST'])
@login_required
def add_error():
    """添加错题"""
    title = request.form.get('title', '').strip()
    subject = request.form.get('subject', 'other')
    reason = request.form.get('reason', '').strip()
    correct_answer = request.form.get('correct_answer', '').strip()

    if not title:
        flash('错题标题不能为空', 'danger')
        return redirect(url_for('notebook.notebook_list'))

    error = ErrorBook(
        title=title,
        subject=subject,
        reason=reason,
        correct_answer=correct_answer,
        user_id=session['user_id']
    )
    db.session.add(error)
    db.session.commit()
    flash('错题已记录', 'success')
    return redirect(url_for('notebook.notebook_list'))


@notebook_bp.route('/notebook/<int:error_id>/delete', methods=['POST'])
@login_required
def delete_error(error_id):
    """删除错题"""
    error = ErrorBook.query.get_or_404(error_id)
    if error.user_id != session['user_id']:
        flash('无权操作', 'danger')
        return redirect(url_for('notebook.notebook_list'))

    db.session.delete(error)
    db.session.commit()
    flash('错题已删除', 'info')
    return redirect(url_for('notebook.notebook_list'))


@notebook_bp.route('/notebook/<int:error_id>/edit', methods=['POST'])
@login_required
def edit_error(error_id):
    """编辑错题"""
    error = ErrorBook.query.get_or_404(error_id)
    if error.user_id != session['user_id']:
        flash('无权操作', 'danger')
        return redirect(url_for('notebook.notebook_list'))

    title = request.form.get('title', '').strip()
    if not title:
        flash('错题标题不能为空', 'danger')
        return redirect(url_for('notebook.notebook_list'))

    error.title = title
    error.subject = request.form.get('subject', 'other')
    error.reason = request.form.get('reason', '').strip()
    error.correct_answer = request.form.get('correct_answer', '').strip()
    db.session.commit()
    flash('错题已更新', 'success')
    return redirect(url_for('notebook.notebook_list'))

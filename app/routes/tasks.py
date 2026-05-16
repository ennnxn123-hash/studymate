"""
学习任务路由 —— 添加 / 编辑 / 删除 / 完成切换 / 列表展示
"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash)
from app import db
from app.models import Task

tasks_bp = Blueprint('tasks', __name__)


# 登录检查装饰器 —— 每个需要登录的路由前都检查一遍
def login_required(view_func):
    """如果未登录，重定向到登录页"""
    from functools import wraps
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not session.get('user_id'):
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        return view_func(*args, **kwargs)
    return wrapper


@tasks_bp.route('/tasks')
@login_required
def task_list():
    """
    任务列表页
    支持按优先级筛选：?priority=high
    """
    user_id = session['user_id']
    filter_priority = request.args.get('priority', '')

    # 查询当前用户的任务，按创建时间倒序（最新的在前面）
    query = Task.query.filter_by(user_id=user_id)
    if filter_priority in ('high', 'medium', 'low'):
        query = query.filter_by(priority=filter_priority)
    tasks = query.order_by(Task.created_at.desc()).all()

    return render_template('tasks.html', tasks=tasks,
                           current_filter=filter_priority)


@tasks_bp.route('/tasks/add', methods=['POST'])
@login_required
def add_task():
    """添加新任务"""
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'medium')

    if not title:
        flash('任务标题不能为空', 'danger')
        return redirect(url_for('tasks.task_list'))

    task = Task(
        title=title,
        description=description,
        priority=priority,
        user_id=session['user_id']
    )
    db.session.add(task)
    db.session.commit()
    flash('任务已添加', 'success')
    return redirect(url_for('tasks.task_list'))


@tasks_bp.route('/tasks/<int:task_id>/toggle')
@login_required
def toggle_task(task_id):
    """切换任务的完成状态（未完成 ↔ 已完成）"""
    task = Task.query.get_or_404(task_id)

    # 安全校验：只能操作自己的任务
    if task.user_id != session['user_id']:
        flash('无权操作', 'danger')
        return redirect(url_for('tasks.task_list'))

    task.done = not task.done
    db.session.commit()
    return redirect(url_for('tasks.task_list'))


@tasks_bp.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """删除任务"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != session['user_id']:
        flash('无权操作', 'danger')
        return redirect(url_for('tasks.task_list'))

    db.session.delete(task)
    db.session.commit()
    flash('任务已删除', 'info')
    return redirect(url_for('tasks.task_list'))


@tasks_bp.route('/tasks/<int:task_id>/edit', methods=['POST'])
@login_required
def edit_task(task_id):
    """编辑任务"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != session['user_id']:
        flash('无权操作', 'danger')
        return redirect(url_for('tasks.task_list'))

    title = request.form.get('title', '').strip()
    if not title:
        flash('任务标题不能为空', 'danger')
        return redirect(url_for('tasks.task_list'))

    task.title = title
    task.description = request.form.get('description', '').strip()
    task.priority = request.form.get('priority', 'medium')
    db.session.commit()
    flash('任务已更新', 'success')
    return redirect(url_for('tasks.task_list'))

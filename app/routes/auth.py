"""
用户系统路由 —— 注册 / 登录 / 退出
使用 Flask Session 管理登录状态
密码使用 Werkzeug 的 generate_password_hash / check_password_hash 加密存储
"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash)
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
@auth_bp.route('/index')
def index():
    """
    首页 —— 未登录显示欢迎页，已登录显示仪表盘
    """
    if not session.get('user_id'):
        return render_template('index.html')

    from app.models import Task, ErrorBook
    from datetime import datetime
    user_id = session['user_id']

    total_tasks = Task.query.filter_by(user_id=user_id).count()
    done_tasks = Task.query.filter_by(user_id=user_id, done=True).count()
    undone_tasks = total_tasks - done_tasks
    total_errors = ErrorBook.query.filter_by(user_id=user_id).count()
    completion_rate = round(done_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 最近5条任务
    recent_tasks = Task.query.filter_by(user_id=user_id).order_by(
        Task.created_at.desc()
    ).limit(5).all()

    stats = {
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
        'undone_tasks': undone_tasks,
        'total_errors': total_errors,
        'completion_rate': completion_rate,
        'recent_tasks': recent_tasks,
    }

    # 格式化今日日期：2026年5月16日 星期六
    now = datetime.now()
    weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    today_str = f"{now.year}年{now.month}月{now.day}日 {weekdays[now.weekday()]}"

    return render_template('dashboard.html', stats=stats, today_str=today_str)


@auth_bp.route('/qr')
def qr_code_page():
    """显示二维码扫码页"""
    import socket
    hostname = socket.gethostname()
    # 获取本机局域网IP
    try:
        local_ip = socket.gethostbyname(hostname)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = '127.0.0.1'
    return render_template('qr.html', access_url=f'http://{local_ip}:5000')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    登录页面
    GET 请求：展示登录表单
    POST 请求：接收表单数据，验证用户名密码
    """
    # 已登录就直接去首页
    if session.get('user_id'):
        return redirect(url_for('auth.index'))

    if request.method == 'POST':
        # 获取用户输入
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # 检查输入是否为空
        if not username or not password:
            flash('用户名和密码不能为空', 'danger')
            return render_template('login.html')

        # 在数据库中查找用户
        user = User.query.filter_by(username=username).first()

        # 用户不存在或密码不匹配
        if not user or not check_password_hash(user.password, password):
            flash('用户名或密码错误', 'danger')
            return render_template('login.html')

        # 登录成功 —— 在 Session 中记录用户ID
        session['user_id'] = user.id
        session['username'] = user.username
        flash(f'欢迎回来，{user.username}！', 'success')
        return redirect(url_for('auth.index'))

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    注册页面
    GET 请求：展示注册表单
    POST 请求：接收表单数据，创建新用户
    """
    if session.get('user_id'):
        return redirect(url_for('auth.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')

        # 验证输入
        if not username or not password:
            flash('用户名和密码不能为空', 'danger')
            return render_template('register.html')
        if len(username) < 2 or len(username) > 20:
            flash('用户名长度需要 2-20 个字符', 'danger')
            return render_template('register.html')
        if len(password) < 6:
            flash('密码长度不能少于 6 位', 'danger')
            return render_template('register.html')
        if password != password2:
            flash('两次输入的密码不一致', 'danger')
            return render_template('register.html')

        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            flash('该用户名已被注册，请换一个', 'danger')
            return render_template('register.html')

        # 创建新用户 —— 密码加密后存入数据库
        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        flash('注册成功！请登录', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/profile')
def profile():
    """个人中心"""
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
    return render_template('profile.html')


@auth_bp.route('/logout')
def logout():
    """退出登录 —— 清空 Session"""
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('auth.index'))

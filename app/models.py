"""
数据模型 —— 定义数据库中的表结构
使用 SQLAlchemy ORM，用 Python 类来表示数据库表
"""
from datetime import datetime
from app import db


class User(db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 建立一对多关系：一个用户有多个任务、多道错题
    tasks = db.relationship('Task', backref='owner', lazy='dynamic',
                            cascade='all, delete-orphan')
    errors = db.relationship('ErrorBook', backref='owner', lazy='dynamic',
                             cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'


class Task(db.Model):
    """学习任务表"""
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    # 优先级：high / medium / low
    priority = db.Column(db.String(10), default='medium')
    # 是否已完成
    done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # 外键 —— 关联到 users 表
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def __repr__(self):
        return f'<Task {self.title}>'


class ErrorBook(db.Model):
    """错题本表"""
    __tablename__ = 'error_book'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    # 科目分类：math(数学) / english(英语) / cs(计算机) / other(其他)
    subject = db.Column(db.String(20), default='other')
    # 错误原因
    reason = db.Column(db.Text, default='')
    # 正确答案
    correct_answer = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # 外键 —— 关联到 users 表
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def __repr__(self):
        return f'<ErrorBook {self.title}>'

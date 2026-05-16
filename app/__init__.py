"""
Flask 应用工厂函数
将创建 app 的逻辑封装在 create_app() 里，方便测试和扩展
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# 全局数据库对象 —— 各模块通过 from app import db 引用
db = SQLAlchemy()


def create_app():
    """创建并配置 Flask 应用"""
    app = Flask(__name__)

    # 加载配置
    app.config.from_object('config.Config')

    # 初始化数据库
    db.init_app(app)

    # 在应用上下文内创建所有数据表
    with app.app_context():
        # 导入模型，让 SQLAlchemy 知道有哪些表
        from app import models  # noqa: F401
        db.create_all()

    # 注册蓝图（后续模块会逐个添加）
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.tasks import tasks_bp
    app.register_blueprint(tasks_bp)

    from app.routes.notebook import notebook_bp
    app.register_blueprint(notebook_bp)

    from app.routes.ai import ai_bp
    app.register_blueprint(ai_bp)

    return app

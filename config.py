"""
StudyMate 配置文件
支持开发环境和 Render 生产环境
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """基础配置"""

    # 生产环境密钥优先从环境变量读取
    SECRET_KEY = os.environ.get(
        'SECRET_KEY',
        # 开发环境默认值，部署时 Render 会覆盖
        'studymate-dev-key-2024'
    )

    # SQLite 数据库路径
    # 开发环境：存放在 instance/ 目录
    # Render 环境：使用 /var/data/ 目录（Render Disk 挂载点）
    db_dir = os.environ.get('DB_DIR', os.path.join(BASE_DIR, 'instance'))
    os.makedirs(db_dir, exist_ok=True)

    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(db_dir, 'studymate.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

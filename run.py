"""
项目入口文件 —— 直接运行此文件启动开发服务器
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    # debug=True 让代码修改后自动重启，开发期间非常方便
    app.run(debug=True, host='0.0.0.0', port=5000)

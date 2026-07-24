"""WSGI 入口。

用于本地 flask run 以及自建云服务器 gunicorn 部署:
    gunicorn wsgi:app
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()

# -*- coding: utf-8 -*-
"""
db.py
=====
MySQL 连接与引擎封装（本地开发环境）。

凭据优先从环境变量读取（MYSQL_PWD 等）；未设置时回退到本地配置文件
`config/secrets.json`（该文件已被 .gitignore 排除，不会进入 Git 仓库）。

> 切勿把数据库密码硬编码进本文件；提交到 GitHub 前请确认仓库中不含任何密钥。
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from sqlalchemy import create_engine

DB_HOST = os.environ.get("MYSQL_HOST", "127.0.0.1")
DB_PORT = os.environ.get("MYSQL_PORT", "3306")
DB_USER = os.environ.get("MYSQL_USER", "root")
DB_NAME = os.environ.get("MYSQL_DB", "ecommerce_analysis")

# 本地密码配置文件：位于项目根目录 config/secrets.json（已被 .gitignore 排除）
_LOCAL_SECRETS = Path(__file__).resolve().parent.parent / "config" / "secrets.json"


def _local_db_password() -> str:
    """从本地 config/secrets.json 读取 mysql_password；文件缺失或格式错误时返回空串。"""
    try:
        if _LOCAL_SECRETS.exists():
            return json.loads(_LOCAL_SECRETS.read_text(encoding="utf-8")).get("mysql_password", "")
    except (OSError, ValueError):
        pass
    return ""


DB_PASSWORD = os.environ.get("MYSQL_PWD") or _local_db_password()


def get_engine():
    """返回 SQLAlchemy engine（utf8mb4，适配商品描述中的多语言字符）。"""
    url = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        "?charset=utf8mb4"
    )
    return create_engine(url, echo=False, future=True)


if __name__ == "__main__":
    eng = get_engine()
    with eng.connect() as conn:
        print("MySQL 版本：", conn.exec_driver_sql("SELECT VERSION()").scalar())

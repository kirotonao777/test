"""数据库连接配置模块"""
import json
import os
import mysql.connector

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'db_config.json')

DEFAULT_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "dormitory_system"
}


def load_config():
    """从JSON文件加载配置，不存在则返回默认值"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """保存配置到JSON文件"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_connection(config=None):
    """根据配置获取MySQL数据库连接"""
    if config is None:
        config = load_config()
    return mysql.connector.connect(
        host=config["host"],
        port=config["port"],
        user=config["user"],
        password=config["password"],
        database=config["database"],
        charset="utf8mb4"
    )


def test_connection(config):
    """测试数据库连接，成功返回True，失败返回错误信息"""
    try:
        conn = get_connection(config)
        conn.close()
        return True, "连接成功！"
    except mysql.connector.Error as e:
        return False, f"连接失败：{e}"

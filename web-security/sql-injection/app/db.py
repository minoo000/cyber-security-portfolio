"""MSSQL 연결 공통 모듈.

원본 실습 코드는 각 파일에 DB 계정과 비밀번호가 직접 적혀 있었다.
공개 저장소에 올리면서 접속 정보는 .env(환경변수)에서만 읽도록 바꿨다.
"""
import os

import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={os.environ['DB_SERVER']},{os.environ.get('DB_PORT', '1433')};"
        f"DATABASE={os.environ.get('DB_NAME', 'mytest')};"
        f"UID={os.environ['DB_USER']};"
        f"PWD={os.environ['DB_PASSWORD']}"
    )
    return pyodbc.connect(conn_str)


def get_cursor():
    return get_connection().cursor()

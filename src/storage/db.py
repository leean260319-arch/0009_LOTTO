"""Storage - SQLite database for lotto data"""

import sqlite3
import os
import sys
from pathlib import Path
from typing import Optional


def get_data_dir():
    """데이터 폴더 경로 - exe/소스 공통 영구 저장소 사용"""
    # exe 실행 중인지 확인 (PyInstaller bundle 여부)
    if getattr(sys, "frozen", False):
        # exe 실행 시: %APPDATA%\LottoAnalyzer\
        app_data = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        data_dir = app_data / "LottoAnalyzer"
    else:
        # 소스 실행 시: 프로젝트 루트/data/
        data_dir = Path(__file__).parent.parent.parent / "data"

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


class LottoStorage:
    """로또 데이터 SQLite 저장소"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = get_data_dir() / "lotto.db"
        self.db_path = str(db_path)
        self._init_db()

    def _init_db(self):
        """DB 초기화"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lotto (
                drw_no INTEGER PRIMARY KEY,
                drw_no_date TEXT,
                drwt_no1 INTEGER,
                drwt_no2 INTEGER,
                drwt_no3 INTEGER,
                drwt_no4 INTEGER,
                drwt_no5 INTEGER,
                drwt_no6 INTEGER,
                bnus_no INTEGER
            )
        """)
        conn.commit()
        conn.close()

    def save_lotto(self, data: dict) -> bool:
        """단일 회차 데이터 저장"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT OR REPLACE INTO lotto
                (drw_no, drw_no_date, drwt_no1, drwt_no2, drwt_no3, drwt_no4, drwt_no5, drwt_no6, bnus_no)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    data.get("drw_no"),
                    data.get("drw_no_date"),
                    data.get("drwt_no1"),
                    data.get("drwt_no2"),
                    data.get("drwt_no3"),
                    data.get("drwt_no4"),
                    data.get("drwt_no5"),
                    data.get("drwt_no6"),
                    data.get("bnus_no"),
                ),
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving lotto data: {e}")
            return False
        finally:
            conn.close()

    def get_all(self):
        """전체 데이터 조회"""
        import pandas as pd

        conn = sqlite3.connect(self.db_path)
        try:
            df = pd.read_sql_query("SELECT * FROM lotto ORDER BY drw_no DESC", conn)
            return df
        finally:
            conn.close()

    def get_latest(self) -> Optional[dict]:
        """최신 회차 데이터 조회"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM lotto ORDER BY drw_no DESC LIMIT 1")
            row = cursor.fetchone()
            if row:
                return {
                    "drw_no": row[0],
                    "drw_no_date": row[1],
                    "drwt_no1": row[2],
                    "drwt_no2": row[3],
                    "drwt_no3": row[4],
                    "drwt_no4": row[5],
                    "drwt_no5": row[6],
                    "drwt_no6": row[7],
                    "bnus_no": row[8],
                }
            return None
        finally:
            conn.close()

    def get_by_draw(self, drw_no: int) -> Optional[dict]:
        """특정 회차 데이터 조회"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM lotto WHERE drw_no = ?", (drw_no,))
            row = cursor.fetchone()
            if row:
                return {
                    "drw_no": row[0],
                    "drw_no_date": row[1],
                    "drwt_no1": row[2],
                    "drwt_no2": row[3],
                    "drwt_no3": row[4],
                    "drwt_no4": row[5],
                    "drwt_no5": row[6],
                    "drwt_no6": row[7],
                    "bnus_no": row[8],
                }
            return None
        finally:
            conn.close()

    def count(self) -> int:
        """총 회차 수"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM lotto")
            return cursor.fetchone()[0]
        finally:
            conn.close()

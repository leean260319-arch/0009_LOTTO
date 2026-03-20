"""Lotto Crawler - 동행복권 API 크롤러"""

import requests
import time
from typing import Optional
import json


class LottoCrawler:
    """동행복권 로또6/45 크롤러"""

    BASE_URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645Info.do"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
                "Referer": "https://www.dhlottery.co.kr/",
            }
        )

    def fetch_lotto(self, drw_no: int) -> Optional[dict]:
        """단일 회차 데이터 조회

        Args:
            drw_no: 회차번호

        Returns:
            당첨번호 데이터 또는 None
        """
        params = {"srchLtEpsd": str(drw_no), "_": str(int(time.time() * 1000))}

        try:
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()

            # 응답이 HTML이면 에러
            if "text/html" in response.headers.get("Content-Type", ""):
                print(f"HTML response for draw {drw_no}, skipping...")
                return None

            data = response.json()

            # 데이터 파싱
            if data and "data" in data and "list" in data["data"]:
                list_data = data["data"]["list"]
                if list_data and len(list_data) > 0:
                    item = list_data[0]
                    return {
                        "drw_no": int(item.get("ltEpsd", 0)),
                        "drw_no_date": item.get("ltRflYmd", ""),
                        "drwt_no1": int(item.get("tm1WnNo", 0)),
                        "drwt_no2": int(item.get("tm2WnNo", 0)),
                        "drwt_no3": int(item.get("tm3WnNo", 0)),
                        "drwt_no4": int(item.get("tm4WnNo", 0)),
                        "drwt_no5": int(item.get("tm5WnNo", 0)),
                        "drwt_no6": int(item.get("tm6WnNo", 0)),
                        "bnus_no": int(item.get("bnsWnNo", 0)),
                    }

            return None
        except json.JSONDecodeError as e:
            print(f"JSON decode error for draw {drw_no}: {e}")
            return None
        except Exception as e:
            print(f"Error fetching draw {drw_no}: {e}")
            return None

    def get_latest_draw_no(self) -> Optional[int]:
        """최신 회차번호 조회"""
        return None

    def fetch_all(self, start: int, end: int, delay: float = 0.5) -> list[dict]:
        """범위 내 전체 회차 데이터 수집"""
        results = []

        for drw_no in range(start, end + 1):
            data = self.fetch_lotto(drw_no)
            if data:
                results.append(data)
            time.sleep(delay)

        return results


def fetch_lotto(drw_no: int) -> Optional[dict]:
    """단일 회차 데이터 조회 (편의 함수)"""
    crawler = LottoCrawler()
    return crawler.fetch_lotto(drw_no)


def fetch_all(start: int, end: int, delay: float = 0.5) -> list[dict]:
    """범위 내 전체 회차 데이터 수집 (편의 함수)"""
    crawler = LottoCrawler()
    return crawler.fetch_all(start, end, delay)

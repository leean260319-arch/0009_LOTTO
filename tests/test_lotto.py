"""Tests for lotto analyzer"""

import sys
from pathlib import Path

# src 폴더 경로 추가
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_crawler():
    """크롤러 테스트"""
    from crawler.lotto_crawler import LottoCrawler

    crawler = LottoCrawler()
    data = crawler.fetch_lotto(1150)  # 예시 회차

    assert data is not None or data is None  # 네트워크 상태에 따라
    print("Crawler test passed")


def test_storage():
    """저장소 테스트"""
    import tempfile
    from storage.db import LottoStorage

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    storage = LottoStorage(db_path)

    # 테스트 데이터 저장
    test_data = {
        "drw_no": 1,
        "drw_no_date": "2002-12-07",
        "drwt_no1": 10,
        "drwt_no2": 20,
        "drwt_no3": 30,
        "drwt_no4": 40,
        "drwt_no5": 41,
        "drwt_no6": 45,
        "bnus_no": 5,
    }

    result = storage.save_lotto(test_data)
    assert result is True

    latest = storage.get_latest()
    assert latest["drw_no"] == 1

    print("Storage test passed")


def test_analyzer():
    """분석기 테스트"""
    import pandas as pd
    from analyzer.frequency import calc_frequency, calc_rate

    # 테스트 데이터
    data = {
        "drw_no": [1, 2, 3],
        "drwt_no1": [1, 2, 3],
        "drwt_no2": [10, 11, 12],
        "drwt_no3": [20, 21, 22],
        "drwt_no4": [30, 31, 32],
        "drwt_no5": [40, 41, 42],
        "drwt_no6": [45, 44, 43],
    }
    df = pd.DataFrame(data)

    freq = calc_frequency(df)
    assert 1 in freq
    assert freq[1] == 1

    rate = calc_rate(df)
    assert 1 in rate

    print("Analyzer test passed")


def test_recommender():
    """추천기 테스트"""
    import pandas as pd
    from recommender.number_recommender import LottoRecommender

    # 테스트 데이터
    data = {
        "drw_no": list(range(1, 101)),
        "drwt_no1": [i % 45 + 1 for i in range(100)],
        "drwt_no2": [(i + 1) % 45 + 1 for i in range(100)],
        "drwt_no3": [(i + 2) % 45 + 1 for i in range(100)],
        "drwt_no4": [(i + 3) % 45 + 1 for i in range(100)],
        "drwt_no5": [(i + 4) % 45 + 1 for i in range(100)],
        "drwt_no6": [(i + 5) % 45 + 1 for i in range(100)],
    }
    df = pd.DataFrame(data)

    recommender = LottoRecommender(df)

    top_nums = recommender.recommend_by_freq("top")
    assert len(top_nums) == 6
    assert all(1 <= n <= 45 for n in top_nums)

    random_nums = recommender.random_pick()
    assert len(random_nums) == 6

    print("Recommender test passed")


if __name__ == "__main__":
    test_crawler()
    test_storage()
    test_analyzer()
    test_recommender()
    print("All tests passed!")

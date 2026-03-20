"""Analyzer - 출현빈도 분석"""
import pandas as pd


def get_frequency_df(df: pd.DataFrame) -> pd.DataFrame:
    """전체 번호 출현빈도 계산

    Args:
        df: 로또 데이터 DataFrame

    Returns:
        번호별 출현회수 DataFrame
    """
    numbers = list(range(1, 46))
    counts = {n: 0 for n in numbers}

    for _, row in df.iterrows():
        for i in range(1, 7):
            num = row[f"drwt_no{i}"]
            if num and 1 <= num <= 45:
                counts[num] = counts.get(num, 0) + 1
        bnum = row.get("bnus_no")
        if bnum and 1 <= bnum <= 45:
            counts[bnum] = counts.get(bnum, 0) + 1

    freq_df = pd.DataFrame(list(counts.items()), columns=["번호", "출현회수"])
    freq_df = freq_df.sort_values("번호")
    return freq_df


def filter_by_recent(df: pd.DataFrame, n: int) -> pd.DataFrame:
    """최근 N회차만 필터링

    Args:
        df: 로또 데이터 DataFrame
        n: 최근 회차수

    Returns:
        필터링된 DataFrame
    """
    if len(df) <= n:
        return df
    return df.tail(n)


def get_pair_frequency(df: pd.DataFrame) -> pd.DataFrame:
    """번호 쌍 출현빈도 계산"""
    from itertools import combinations
    from collections import Counter

    pairs = Counter()

    for _, row in df.iterrows():
        nums = [row[f"drwt_no{i}"] for i in range(1, 7)]
        nums = [n for n in nums if n and 1 <= n <= 45]
        for pair in combinations(sorted(nums), 2):
            pairs[pair] += 1

    result = pd.DataFrame(
        [(p[0], p[1], c) for p, c in pairs.items()],
        columns=["번호1", "번호2", "출현회수"]
    )
    return result.sort_values("출현회수", ascending=False)


import pandas as pd
from collections import Counter


def calc_frequency(df: pd.DataFrame) -> dict[int, int]:
    """번호별 출현회수 계산

    Args:
        df: 당첨번호 DataFrame

    Returns:
        {번호: 출현회수} 딕셔너리
    """
    numbers = []

    for _, row in df.iterrows():
        for i in range(1, 7):
            col = f"drwt_no{i}"
            if col in df.columns:
                numbers.append(row[col])

    return dict(Counter(numbers))


def calc_rate(df: pd.DataFrame) -> dict[int, float]:
    """번호별 출현률 계산

    Args:
        df: 당첨번호 DataFrame

    Returns:
        {번호: 출현률(%)} 딕셔너리
    """
    freq = calc_frequency(df)
    total = sum(freq.values())  # 총 추첨번호 수 (회차 * 6)

    return {num: (count / total * 100) for num, count in freq.items()}


def get_frequency_df(df: pd.DataFrame) -> pd.DataFrame:
    """빈도 분석 DataFrame 반환

    Args:
        df: 당첨번호 DataFrame

    Returns:
        번호, 출현회수, 출현률을 포함한 DataFrame
    """
    freq = calc_frequency(df)
    total = sum(freq.values())

    data = []
    for num in range(1, 46):
        count = freq.get(num, 0)
        rate = (count / total * 100) if total > 0 else 0
        data.append(
            {
                "번호": num,
                "출현회수": count,
                "출현률": round(rate, 2),
            }
        )

    result_df = pd.DataFrame(data)
    result_df = result_df.sort_values("출현회수", ascending=False)
    return result_df.reset_index(drop=True)


def filter_by_recent(df: pd.DataFrame, count: int) -> pd.DataFrame:
    """최근 N회차만 필터링

    Args:
        df: 당첨번호 DataFrame
        count: 포함할 회차 수

    Returns:
        필터링된 DataFrame
    """
    if count <= 0 or len(df) <= count:
        return df

    return df.tail(count)

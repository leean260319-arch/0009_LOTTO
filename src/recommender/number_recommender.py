"""Recommender - 번호 추천"""

import random
import pandas as pd
from typing import List


class LottoRecommender:
    """로또 번호 추천기"""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.freq_df = self._calc_frequency()

    def _calc_frequency(self) -> pd.DataFrame:
        """출현빈도 계산"""
        numbers = list(range(1, 46))
        counts = {n: 0 for n in numbers}

        for _, row in self.df.iterrows():
            for i in range(1, 7):
                num = row[f"drwt_no{i}"]
                if num and 1 <= num <= 45:
                    counts[num] += 1
            bnum = row.get("bnus_no")
            if bnum and 1 <= bnum <= 45:
                counts[bnum] += 1

        freq_df = pd.DataFrame(list(counts.items()), columns=["번호", "출현회수"])
        return freq_df.sort_values("출현회수", ascending=False)

    def recommend_by_freq(self, mode: str = "top") -> List[int]:
        """빈도 기반 추천

        Args:
            mode: "top" (상위), "bottom" (하위), "mixed" (혼합)

        Returns:
            6개 번호 리스트
        """
        if mode == "top":
            # 상위 10개 중 4개 + 중간 15개 중 1개 + 하위 10개 중 1개
            top_10 = self.freq_df.head(10)["번호"].tolist()
            mid = self.freq_df.iloc[15:30]["번호"].tolist()
            bottom_10 = self.freq_df.tail(10)["번호"].tolist()
            numbers = (
                random.sample(top_10, 4)
                + random.sample(mid, 1)
                + random.sample(bottom_10, 1)
            )

        elif mode == "bottom":
            # 하위 10개 중 4개 + 중간 15개 중 1개 + 상위 10개 중 1개
            bottom_10 = self.freq_df.tail(10)["번호"].tolist()
            mid = self.freq_df.iloc[15:30]["번호"].tolist()
            top_10 = self.freq_df.head(10)["번호"].tolist()
            numbers = (
                random.sample(bottom_10, 4)
                + random.sample(mid, 1)
                + random.sample(top_10, 1)
            )

        else:  # mixed
            # 전체에서 무작위 6개 (확률적 가중치)
            weights = self.freq_df.set_index("번호")["출현회수"]
            total = weights.sum()
            probs = weights / total
            numbers = random.choices(
                population=probs.index.tolist(), weights=probs.values, k=6
            )

        return sorted(numbers)

    def random_pick(self) -> List[int]:
        """완전 무작위 번호"""
        return sorted(random.sample(range(1, 46), 6))

    def get_hot_numbers(self, n: int = 10) -> List[int]:
        """뜨거운 번호 (최근 출현빈도 높음)"""
        return self.freq_df.head(n)["번호"].tolist()

    def get_cold_numbers(self, n: int = 10) -> List[int]:
        """차가운 번호 (최근 출현빈도 낮음)"""
        return self.freq_df.tail(n)["번호"].tolist()

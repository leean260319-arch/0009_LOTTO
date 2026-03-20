"""GUI - Tkinter 메인 윈도우"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib
import sys
import threading
import queue
from pathlib import Path

# 한글 폰트 설정
matplotlib.rcParams["font.family"] = [
    "Malgun Gothic",
    "NanumGothic",
    "Arial Unicode MS",
    "sans-serif",
]
matplotlib.rcParams["axes.unicode_minus"] = False

# 프로젝트 루트 경로를 sys.path에 추가
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.crawler.lotto_crawler import LottoCrawler
from src.storage.db import LottoStorage
from src.analyzer.frequency import get_frequency_df, filter_by_recent
from src.recommender.number_recommender import LottoRecommender


class LottoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("로또번호 분석기")
        self.root.geometry("950x750")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.storage = LottoStorage()
        self.crawler = LottoCrawler()
        self.df = None
        self.recommender = None
        self.current_filter = "전체"
        self.is_collecting = False

        self.job_queue = queue.Queue()
        self.root.after(50, self.process_queue)

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill=tk.X)

        ttk.Label(top_frame, text="데이터 관리", font=("Arial", 12, "bold")).pack(
            side=tk.LEFT
        )

        self.btn_collect = ttk.Button(
            top_frame, text="전체 수집", command=self.start_collect_all
        )
        self.btn_collect.pack(side=tk.LEFT, padx=5)

        self.btn_update = ttk.Button(
            top_frame, text="최신 업데이트", command=self.start_update_latest
        )
        self.btn_update.pack(side=tk.LEFT, padx=5)

        self.btn_cancel = ttk.Button(
            top_frame, text="취소", command=self.cancel_collect
        )
        self.btn_cancel.pack(side=tk.LEFT, padx=5)
        self.btn_cancel.config(state="disabled")

        self.progress = ttk.Progressbar(top_frame, mode="determinate", length=150)
        self.progress.pack(side=tk.LEFT, padx=5)

        self.lbl_status = ttk.Label(top_frame, text="대기중...")
        self.lbl_status.pack(side=tk.LEFT, padx=10)

        mid_frame = ttk.LabelFrame(self.root, text="분석 기준", padding=10)
        mid_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(mid_frame, text="분석 시 참조할 회차 범위:").pack(side=tk.LEFT)

        self.filter_var = tk.StringVar(value="전체")
        filter_combo = ttk.Combobox(
            mid_frame,
            textvariable=self.filter_var,
            values=["전체", "최근 100회", "최근 500회"],
            state="readonly",
            width=15,
        )
        filter_combo.pack(side=tk.LEFT, padx=5)
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.on_filter_changed())

        self.btn_analyze = ttk.Button(mid_frame, text="분석", command=self.analyze)
        self.btn_analyze.pack(side=tk.LEFT, padx=5)

        content_frame = ttk.Frame(self.root)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        left_frame = ttk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        recommend_frame = ttk.LabelFrame(left_frame, text="번호 추천", padding=10)
        recommend_frame.pack(fill=tk.X, pady=(0, 5))

        self.btn_recommend = ttk.Button(
            recommend_frame, text="추천 번호 받기", command=self.recommend
        )
        self.btn_recommend.pack(fill=tk.X, pady=5)

        self.lbl_result = ttk.Label(
            recommend_frame, text="추천 번호: -", font=("Arial", 16, "bold")
        )
        self.lbl_result.pack(pady=10)

        self.lbl_recommend_info = ttk.Label(
            recommend_frame, text="", font=("Arial", 9), foreground="gray"
        )
        self.lbl_recommend_info.pack(pady=5)

        self.analysis_frame = ttk.LabelFrame(
            left_frame, text="분석 신뢰도 정보", padding=10
        )
        self.analysis_frame.pack(fill=tk.BOTH, expand=True)

        self.txt_analysis = tk.Text(
            self.analysis_frame,
            height=12,
            width=40,
            font=("Consolas", 9),
            state="disabled",
            wrap="word",
        )
        self.txt_analysis.pack(fill=tk.BOTH, expand=True)

        right_frame = ttk.LabelFrame(content_frame, text="출현빈도", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_filter_changed(self):
        self.current_filter = self.filter_var.get()
        self.analyze()

    def load_data(self):
        try:
            self.df = self.storage.get_all()
            if len(self.df) > 0:
                self.recommender = LottoRecommender(self.df)
                self.lbl_status.config(text=f"데이터: {len(self.df)}회차 로드됨")
                self.analyze()
            else:
                self.lbl_status.config(text="데이터 없음 - 전체 수집을 실행하세요")
        except Exception as e:
            messagebox.showerror("오류", f"데이터 로드 실패: {e}")

    def cancel_collect(self):
        self.is_collecting = False
        self.lbl_status.config(text="취소 중...")

    def start_collect_all(self):
        result = messagebox.askyesno(
            "확인",
            "전체 수집을 시작합니다.\n시간이 소요될 수 있습니다.\n계속하시겠습니까?",
        )
        if not result:
            return

        self.is_collecting = True
        self.btn_collect.config(state="disabled")
        self.btn_update.config(state="disabled")
        self.btn_cancel.config(state="normal")
        self.progress.config(value=0)
        self.lbl_status.config(text="수집 중... (0/1000)")

        thread = threading.Thread(target=self.collect_all_thread, daemon=True)
        thread.start()

    def collect_all_thread(self):
        total = 1000
        saved = 0

        try:
            for drw_no in range(1, total + 1):
                if not self.is_collecting:
                    self.job_queue.put(("cancelled", "수집이 취소되었습니다."))
                    return

                progress = (drw_no / total) * 100
                status = f"{drw_no}/{total}회차 ({saved}개 저장)"
                self.job_queue.put(("progress", progress, status))

                data = self.crawler.fetch_lotto(drw_no)
                if data:
                    self.storage.save_lotto(data)
                    saved += 1

            self.job_queue.put(("complete", f"수집 완료! {saved}개 데이터 저장됨"))
        except Exception as e:
            self.job_queue.put(("error", str(e)))

    def start_update_latest(self):
        latest = self.storage.get_latest()
        start_no = (latest["drw_no"] + 1) if latest else 1

        result = messagebox.askyesno(
            "확인", f"{start_no}회차부터 최신数据进行수집합니다.\n계속하시겠습니까?"
        )
        if not result:
            return

        self.is_collecting = True
        self.btn_collect.config(state="disabled")
        self.btn_update.config(state="disabled")
        self.btn_cancel.config(state="normal")
        self.progress.config(value=0)
        self.lbl_status.config(text=f"{start_no}회차부터 업데이트 중...")

        thread = threading.Thread(
            target=self.update_latest_thread, args=(start_no,), daemon=True
        )
        thread.start()

    def update_latest_thread(self, start_no):
        try:
            saved = 0
            for drw_no in range(start_no, start_no + 50):
                if not self.is_collecting:
                    self.job_queue.put(("cancelled", "업데이트가 취소되었습니다."))
                    return

                progress = ((drw_no - start_no) / 50) * 100
                self.job_queue.put(("progress", progress, f"{drw_no}회차 확인중..."))

                data = self.crawler.fetch_lotto(drw_no)
                if data:
                    self.storage.save_lotto(data)
                    saved += 1
                else:
                    break

            self.job_queue.put(("complete", f"{saved}개 업데이트 완료!"))
        except Exception as e:
            self.job_queue.put(("error", str(e)))

    def process_queue(self):
        try:
            while True:
                msg = self.job_queue.get_nowait()
                msg_type = msg[0]

                if msg_type == "progress":
                    self.progress.config(value=msg[1])
                    self.lbl_status.config(text=msg[2])
                    self.root.update_idletasks()

                elif msg_type == "complete":
                    self.reset_ui()
                    self.lbl_status.config(text=msg[1])
                    self.load_data()
                    messagebox.showinfo("완료", msg[1])

                elif msg_type == "cancelled":
                    self.reset_ui()
                    self.lbl_status.config(text=msg[1])

                elif msg_type == "error":
                    self.reset_ui()
                    self.lbl_status.config(text="오류 발생")
                    messagebox.showerror("오류", msg[1])

        except queue.Empty:
            pass

        self.root.after(50, self.process_queue)

    def reset_ui(self):
        self.is_collecting = False
        self.btn_collect.config(state="normal")
        self.btn_update.config(state="normal")
        self.btn_cancel.config(state="disabled")
        self.progress.config(value=0)

    def analyze(self):
        if self.df is None or len(self.df) == 0:
            messagebox.showwarning(
                "경고", "데이터가 없습니다. 먼저 데이터를 수집하세요."
            )
            return

        filter_mode = self.filter_var.get()
        self.current_filter = filter_mode

        if filter_mode == "최근 100회":
            df_filtered = filter_by_recent(self.df, 100)
        elif filter_mode == "최근 500회":
            df_filtered = filter_by_recent(self.df, 500)
        else:
            df_filtered = self.df

        self.recommender = LottoRecommender(df_filtered)
        self.draw_chart(df_filtered)
        self.show_analysis_info(df_filtered)
        self.lbl_status.config(text=f"분석 완료: {len(df_filtered)}회차 기준")

    def show_analysis_info(self, df):
        total_draws = len(df)
        freq_df = get_frequency_df(df)

        total_count = int(freq_df["출현회수"].sum())
        avg_count = total_count / 45
        max_count = int(freq_df["출현회수"].max())
        min_count = int(freq_df["출현회수"].min())
        std_dev = freq_df["출현회수"].std()

        top_5 = freq_df.nlargest(5, "출현회수")
        bottom_5 = freq_df.nsmallest(5, "출현회수")

        top_text = "\n".join(
            [
                f"  {int(r['번호']):2d}번: {int(r['출현회수'])}회"
                for _, r in top_5.iterrows()
            ]
        )
        bottom_text = "\n".join(
            [
                f"  {int(r['번호']):2d}번: {int(r['출현회수'])}회"
                for _, r in bottom_5.iterrows()
            ]
        )

        info = f"""[분석 신뢰도 정보]
━━━━━━━━━━━━━━━━━━━━━━━━━━
분석 기준: {self.current_filter}
총 분석 회차: {total_draws}회차
━━━━━━━━━━━━━━━━━━━━━━━━━━

[기본 통계]
  - 총 출현: {total_count}회
  - 평균: {avg_count:.1f}회
  - 최대: {max_count}회
  - 최소: {min_count}회
  - 표준편차: {std_dev:.2f}

[상위 5번호]
{top_text}

[하위 5번호]
{bottom_text}

[신뢰도 해석]
  - 표준편차 높음 = 번호 편중
  - 최근 데이터 = 신뢰도↓
  - 전체 데이터 = 신뢰도↑
━━━━━━━━━━━━━━━━━━━━━━━━━━"""

        self.txt_analysis.config(state="normal")
        self.txt_analysis.delete("1.0", tk.END)
        self.txt_analysis.insert("1.0", info)
        self.txt_analysis.config(state="disabled")

    def draw_chart(self, df):
        self.fig.clear()
        freq_df = get_frequency_df(df)

        ax = self.fig.add_subplot(111)
        ax.bar(
            freq_df["번호"],
            freq_df["출현회수"],
            color="steelblue",
            edgecolor="white",
            linewidth=0.5,
        )

        avg = freq_df["출현회수"].mean()
        ax.axhline(
            y=avg, color="red", linestyle="--", linewidth=1.5, label=f"Avg: {avg:.1f}"
        )

        ax.set_xlabel("Lotto Number", fontsize=10)
        ax.set_ylabel("Frequency", fontsize=10)
        ax.set_title(
            f"Lotto Number Frequency (n={len(df)})", fontsize=12, fontweight="bold"
        )
        ax.set_xticks(range(1, 46, 3))
        ax.legend(loc="upper right")
        ax.grid(axis="y", alpha=0.3)

        self.fig.tight_layout()
        self.canvas.draw()

    def recommend(self):
        if self.recommender is None:
            messagebox.showwarning("경고", "데이터가 없습니다.")
            return

        import random

        modes = ["top", "bottom", "mixed", "random"]
        mode_kr = {
            "top": "상위 빈도",
            "bottom": "하위 빈도",
            "mixed": "혼합",
            "random": "무작위",
        }

        mode = random.choice(modes)

        if mode == "random":
            numbers = self.recommender.random_pick()
        else:
            numbers = self.recommender.recommend_by_freq(mode)

        self.lbl_result.config(text=f"추천 번호: {', '.join(map(str, numbers))}")
        self.lbl_recommend_info.config(text=f"({mode_kr[mode]} 전략)")

    def on_closing(self):
        self.is_collecting = False
        self.root.quit()
        self.root.destroy()
        sys.exit(0)


def main():
    root = tk.Tk()
    app = LottoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

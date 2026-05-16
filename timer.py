"""
倒计时逻辑模块
管理倒计时状态、计算剩余时间
"""

from typing import Callable, Optional


class CountdownTimer:
    """倒计时计时器

    设计为与 tkinter 的 after() 配合使用，
    通过外部周期性调用 tick() 方法来驱动倒计时。
    """

    def __init__(
        self,
        on_tick: Optional[Callable[[int, int], None]] = None,
        on_complete: Optional[Callable[[], None]] = None,
        on_cancel: Optional[Callable[[], None]] = None,
    ):
        """初始化倒计时计时器

        Args:
            on_tick: 每秒回调，参数为 (remaining_seconds, total_seconds)
            on_complete: 倒计时完成回调
            on_cancel: 倒计时取消回调
        """
        self._on_tick = on_tick
        self._on_complete = on_complete
        self._on_cancel = on_cancel

        self._total_seconds: int = 0
        self._remaining_seconds: int = 0
        self._is_running: bool = False
        self._is_paused: bool = False

    # ---- 属性 ----

    @property
    def total_seconds(self) -> int:
        """倒计时总秒数"""
        return self._total_seconds

    @property
    def remaining_seconds(self) -> int:
        """剩余秒数"""
        return self._remaining_seconds

    @property
    def is_running(self) -> bool:
        """是否正在运行（包括暂停状态）"""
        return self._is_running

    @property
    def is_paused(self) -> bool:
        """是否处于暂停状态"""
        return self._is_paused

    # ---- 方法 ----

    def start(self, hours: int = 0, minutes: int = 0, seconds: int = 0) -> None:
        """开始倒计时

        Args:
            hours: 小时数
            minutes: 分钟数
            seconds: 秒数
        """
        self._total_seconds = hours * 3600 + minutes * 60 + seconds
        if self._total_seconds <= 0:
            return

        self._remaining_seconds = self._total_seconds
        self._is_running = True
        self._is_paused = False

        # 立即触发一次 on_tick，让 UI 显示初始时间
        if self._on_tick:
            self._on_tick(self._remaining_seconds, self._total_seconds)

    def cancel(self) -> None:
        """取消倒计时"""
        if not self._is_running:
            return

        self._is_running = False
        self._is_paused = False
        self._remaining_seconds = 0

        if self._on_cancel:
            self._on_cancel()

    def tick(self) -> None:
        """每次调用减少 1 秒

        设计为被 tkinter 的 after() 周期性调用。
        当剩余时间为 0 时自动调用 on_complete 回调。
        """
        if not self._is_running or self._is_paused:
            return

        self._remaining_seconds -= 1

        if self._remaining_seconds <= 0:
            self._remaining_seconds = 0
            self._is_running = False

            # 先通知 tick（显示 00:00:00），再通知完成
            if self._on_tick:
                self._on_tick(self._remaining_seconds, self._total_seconds)
            if self._on_complete:
                self._on_complete()
        else:
            if self._on_tick:
                self._on_tick(self._remaining_seconds, self._total_seconds)

    def get_formatted_time(self) -> str:
        """返回格式化的剩余时间字符串

        Returns:
            "HH:MM:SS" 格式的时间字符串
        """
        h = self._remaining_seconds // 3600
        m = (self._remaining_seconds % 3600) // 60
        s = self._remaining_seconds % 60
        return f"{h:02d}:{m:02d}:{s:02d}"

    def get_progress(self) -> float:
        """返回倒计时进度比例（已过时间 / 总时间）

        Returns:
            0.0 ~ 1.0 的浮点数，0.0 表示刚开始，1.0 表示已完成。
            如果总秒数为 0 则返回 0.0。
        """
        if self._total_seconds <= 0:
            return 0.0
        elapsed = self._total_seconds - self._remaining_seconds
        return elapsed / self._total_seconds

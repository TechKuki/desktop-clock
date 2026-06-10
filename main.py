"""
桌面闹钟 - 主程序入口
启动后运行在系统托盘，左键点击弹出设置界面，右键退出
"""
import threading
import sys
import os
from icon_generator import create_tray_icon
from tray import TrayManager
from ui import ClockApp
from timer import CountdownTimer
from notifier import Notifier


class DesktopClock:
    """桌面闹钟主控制器，协调托盘、GUI、计时器和通知模块。"""

    def __init__(self):
        self.notifier = Notifier()
        self.timer = CountdownTimer(
            on_complete=self._on_countdown_complete
        )
        self.app = None          # GUI 稍后创建
        self.tray = None
        self.gui_thread = None
        self.timer_id = None     # 用于 tkinter after 的 ID

    # ── 托盘相关 ──────────────────────────────────────────────

    def _setup_tray(self):
        """初始化系统托盘图标和菜单。"""
        icon_image = create_tray_icon()
        self.tray = TrayManager(
            icon_image=icon_image,
            on_left_click=self._on_tray_left_click,
            on_exit=self._on_exit,
        )

    def _on_tray_left_click(self):
        """托盘图标左键点击回调（在 pystray 线程中执行）。"""
        if self.app is None:
            # GUI 尚未创建 —— 在新线程中启动
            self._start_gui()
        else:
            # GUI 已创建，通过 root.after 调度到 GUI 线程
            try:
                root = self.app.get_root()
                if self.app.is_visible():
                    # 已可见 —— 聚焦窗口
                    root.after(0, self.app.show)
                else:
                    root.after(0, self.app.show)
            except Exception:
                # 窗口可能已销毁，重新创建
                self._start_gui()

    # ── GUI 相关 ──────────────────────────────────────────────

    def _start_gui(self):
        """在新线程中创建并启动 GUI。"""
        def _run_gui():
            try:
                self.app = ClockApp(on_close_callback=lambda: self.app.hide())
                self.app.set_on_start(self._on_start_countdown)
                self.app.set_on_cancel(self._on_cancel_countdown)
                self.app.show()
                self.app.get_root().mainloop()
            except Exception as e:
                print(f"[DesktopClock] GUI 线程异常: {e}", file=sys.stderr)

        self.gui_thread = threading.Thread(target=_run_gui, daemon=True)
        self.gui_thread.start()

    # ── 倒计时控制 ────────────────────────────────────────────

    def _on_start_countdown(self, hours, minutes, seconds):
        """用户点击"开始"按钮的回调。"""
        total = hours * 3600 + minutes * 60 + seconds
        if total <= 0:
            return  # 时间不能为 0

        self.timer.start(hours, minutes, seconds)
        self._update_tray_title()
        self.app.switch_to_countdown()
        self._tick()

    def _tick(self):
        """每秒更新一次倒计时 UI。"""
        if not self.timer.is_running:
            return

        try:
            self.timer.tick()
            self.app.update_countdown(
                self.timer.remaining_seconds,
                self.timer.total_seconds,
            )
            self._update_tray_title()

            if self.timer.is_running and self.timer.remaining_seconds > 0:
                # 安排下一次 tick
                root = self.app.get_root()
                self.timer_id = root.after(1000, self._tick)
            # 注意：倒计时结束由 timer 的 on_complete 回调触发
        except Exception as e:
            print(f"[DesktopClock] tick 异常: {e}", file=sys.stderr)

    def _on_countdown_complete(self):
        """倒计时结束时触发。"""
        self._reset_tray_title()

        try:
            self.notifier.send_notification(
                "⏰ 时间到！",
                "您设置的倒计时已结束",
            )
        except Exception as e:
            print(f"[DesktopClock] 通知发送失败: {e}", file=sys.stderr)

        try:
            if self.app is not None:
                root = self.app.get_root()
                root.after(0, self.app.switch_to_setup)
        except Exception:
            pass

    def _on_cancel_countdown(self):
        """用户取消倒计时的回调。"""
        self.timer.cancel()
        self._reset_tray_title()

        # 取消 pending 的 after 调度
        if self.timer_id is not None:
            try:
                root = self.app.get_root()
                root.after_cancel(self.timer_id)
                self.timer_id = None
            except Exception:
                pass

        try:
            self.app.switch_to_setup()
        except Exception:
            pass

    # ── 托盘 title 更新 ────────────────────────────────────────

    def _update_tray_title(self):
        """更新托盘图标悬停提示为当前剩余时间。"""
        if self.tray and self.timer.is_running:
            remaining = self.timer.get_formatted_time()
            self.tray.update_title(f"桌面闹钟 - 剩余 {remaining}")

    def _reset_tray_title(self):
        """恢复托盘图标悬停提示为默认文字。"""
        if self.tray:
            self.tray.update_title("桌面闹钟")

    # ── 退出 ──────────────────────────────────────────────────

    def _on_exit(self):
        """退出程序：停止定时器、销毁 GUI、关闭托盘。

        注意：此方法在 pystray 回调线程中执行，
        不能直接操作 tkinter，必须通过 after() 调度到 GUI 线程。
        """
        # 取消倒计时
        self.timer.cancel()

        # 在 GUI 线程中安全退出 tkinter mainloop
        if self.app is not None:
            try:
                root = self.app.get_root()
                # 取消 pending 的 after 调度
                if self.timer_id is not None:
                    root.after_cancel(self.timer_id)
                    self.timer_id = None
                # 调度 quit() 让 mainloop 结束，然后 destroy
                root.after(0, root.quit)
            except Exception:
                pass

        # 等待 GUI 线程结束（给它一点时间）
        if self.gui_thread is not None and self.gui_thread.is_alive():
            self.gui_thread.join(timeout=1.0)

        # 用 os._exit 强制退出进程，避免 Tcl_AsyncDelete 跨线程清理问题
        # 注意：pystray 的 icon.stop() 不需要在这里调用，
        # 因为 os._exit 会直接终止进程
        os._exit(0)

    # ── 启动 ──────────────────────────────────────────────────

    def run(self):
        """启动桌面闹钟（阻塞主线程运行托盘）。"""
        self._setup_tray()
        self.tray.run()  # 阻塞主线程


if __name__ == "__main__":
    clock = DesktopClock()
    clock.run()

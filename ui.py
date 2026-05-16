"""
桌面闹钟 - UI界面模块
使用 tkinter 的现代深色主题倒计时设置界面
"""

import tkinter as tk
from tkinter import TclError
import math


class ClockApp:
    """桌面闹钟应用主界面"""

    # 颜色主题
    BG_COLOR = "#1a1a2e"
    CARD_COLOR = "#16213e"
    PRIMARY_COLOR = "#0f3460"
    ACCENT_COLOR = "#e94560"
    ACCENT_HOVER = "#ff6b8a"
    PROGRESS_COLOR = "#00d2ff"
    TRACK_COLOR = "#2d2d44"
    TEXT_COLOR = "#ffffff"
    TEXT_SECONDARY = "#a0a0b0"

    # 字体
    FONT_FAMILY = "Segoe UI"
    FONT_FAMILY_CN = "Microsoft YaHei UI"
    FONT_MONO = "Consolas"

    def __init__(self, on_close_callback=None):
        """初始化桌面闹钟界面
        
        Args:
            on_close_callback: 窗口关闭时的回调函数
        """
        self._on_close_callback = on_close_callback
        self._on_start_callback = None
        self._on_cancel_callback = None

        # 时间设置值
        self._hours = 0
        self._minutes = 0
        self._seconds = 0

        # 创建隐藏的根窗口
        self._root = tk.Tk()
        self._root.withdraw()
        self._root.title("桌面闹钟")

        # 创建实际显示的 Toplevel 窗口
        self.window = tk.Toplevel(self._root)
        self.window.withdraw()  # 先隐藏，防止定位完成前闪现白框
        self.window.title("桌面闹钟")
        self.window.geometry("320x400")
        self.window.resizable(False, False)
        self.window.configure(bg=self.BG_COLOR)

        # 不显示在任务栏
        self.window.attributes('-toolwindow', True)

        # 拦截关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)

        # 居中显示（此时窗口仍然隐藏，不会闪现）
        self._center_window()

        # 创建两种模式的容器
        self._setup_frame = None
        self._countdown_frame = None

        # 进度环 Canvas
        self._canvas = None
        self._time_label_countdown = None
        self._status_label = None

        # 数字显示标签
        self._hour_label = None
        self._minute_label = None
        self._second_label = None

        # 初始化设置模式
        self._create_setup_mode()
        self._create_countdown_mode()

        # 默认显示设置模式
        self.switch_to_setup()

    def _center_window(self):
        """将窗口居中显示在屏幕中央"""
        self.window.update_idletasks()
        width = 320
        height = 400
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.window.geometry(f"{width}x{height}+{x}+{y}")

    def _on_close(self):
        """处理窗口关闭事件"""
        if self._on_close_callback:
            self._on_close_callback()
        else:
            self.hide()

    def _create_setup_mode(self):
        """创建时间设置模式界面"""
        self._setup_frame = tk.Frame(self.window, bg=self.BG_COLOR)

        # 顶部标题
        title_label = tk.Label(
            self._setup_frame,
            text="⏰ 桌面闹钟",
            font=(self.FONT_FAMILY_CN, 20, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.BG_COLOR
        )
        title_label.pack(pady=(30, 20))

        # 时间选择区域
        time_frame = tk.Frame(self._setup_frame, bg=self.BG_COLOR)
        time_frame.pack(pady=10)

        # 创建时、分、秒选择器
        self._hour_label = self._create_time_spinner(time_frame, 0, "时", "hour")

        # 冒号分隔符
        colon1 = tk.Label(
            time_frame,
            text=":",
            font=(self.FONT_MONO, 36, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.BG_COLOR
        )
        colon1.grid(row=1, column=1, padx=2)

        self._minute_label = self._create_time_spinner(time_frame, 2, "分", "minute")

        # 冒号分隔符
        colon2 = tk.Label(
            time_frame,
            text=":",
            font=(self.FONT_MONO, 36, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.BG_COLOR
        )
        colon2.grid(row=1, column=3, padx=2)

        self._second_label = self._create_time_spinner(time_frame, 4, "秒", "second")

        # 开始按钮
        btn_frame = tk.Frame(self._setup_frame, bg=self.BG_COLOR)
        btn_frame.pack(pady=(30, 20))

        self._start_btn = tk.Label(
            btn_frame,
            text="开始倒计时",
            font=(self.FONT_FAMILY_CN, 14, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.ACCENT_COLOR,
            padx=30,
            pady=10,
            cursor="hand2"
        )
        self._start_btn.pack()
        self._start_btn.bind("<Button-1>", self._on_start_click)
        self._start_btn.bind("<Enter>", lambda e: self._start_btn.configure(bg=self.ACCENT_HOVER))
        self._start_btn.bind("<Leave>", lambda e: self._start_btn.configure(bg=self.ACCENT_COLOR))

    def _create_time_spinner(self, parent, col, label_text, time_type):
        """创建单个时间微调器
        
        Args:
            parent: 父容器
            col: 列位置
            label_text: 底部标签文本
            time_type: 类型 ('hour', 'minute', 'second')
            
        Returns:
            数字显示 Label
        """
        # 上箭头按钮
        up_btn = tk.Label(
            parent,
            text="▲",
            font=(self.FONT_FAMILY, 14),
            fg=self.TEXT_SECONDARY,
            bg=self.BG_COLOR,
            cursor="hand2"
        )
        up_btn.grid(row=0, column=col, padx=8)
        up_btn.bind("<Button-1>", lambda e: self._adjust_time(time_type, 1))
        up_btn.bind("<Enter>", lambda e: up_btn.configure(fg=self.TEXT_COLOR))
        up_btn.bind("<Leave>", lambda e: up_btn.configure(fg=self.TEXT_SECONDARY))

        # 数字显示
        value_label = tk.Label(
            parent,
            text="00",
            font=(self.FONT_MONO, 36, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.CARD_COLOR,
            width=2,
            padx=5,
            pady=5
        )
        value_label.grid(row=1, column=col, padx=8)

        # 鼠标滚轮绑定（数字标签上滚轮调整数值）
        scroll_handler = lambda e: self._on_mouse_wheel(e, time_type)
        value_label.bind("<MouseWheel>", scroll_handler)         # Windows
        value_label.bind("<Button-4>", scroll_handler)           # Linux scroll up
        value_label.bind("<Button-5>", scroll_handler)           # Linux scroll down
        # 上下箭头区域也支持滚轮
        up_btn.bind("<MouseWheel>", scroll_handler)
        up_btn.bind("<Button-4>", scroll_handler)
        up_btn.bind("<Button-5>", scroll_handler)

        # 下箭头按钮
        down_btn = tk.Label(
            parent,
            text="▼",
            font=(self.FONT_FAMILY, 14),
            fg=self.TEXT_SECONDARY,
            bg=self.BG_COLOR,
            cursor="hand2"
        )
        down_btn.grid(row=2, column=col, padx=8)
        down_btn.bind("<Button-1>", lambda e: self._adjust_time(time_type, -1))
        down_btn.bind("<Enter>", lambda e: down_btn.configure(fg=self.TEXT_COLOR))
        down_btn.bind("<Leave>", lambda e: down_btn.configure(fg=self.TEXT_SECONDARY))
        down_btn.bind("<MouseWheel>", scroll_handler)
        down_btn.bind("<Button-4>", scroll_handler)
        down_btn.bind("<Button-5>", scroll_handler)

        # 底部标签
        unit_label = tk.Label(
            parent,
            text=label_text,
            font=(self.FONT_FAMILY_CN, 10),
            fg=self.TEXT_SECONDARY,
            bg=self.BG_COLOR
        )
        unit_label.grid(row=3, column=col, padx=8, pady=(5, 0))
        unit_label.bind("<MouseWheel>", scroll_handler)
        unit_label.bind("<Button-4>", scroll_handler)
        unit_label.bind("<Button-5>", scroll_handler)

        return value_label

    def _adjust_time(self, time_type, delta):
        """调整时间值
        
        Args:
            time_type: 'hour', 'minute', 或 'second'
            delta: 变化量 (+1 或 -1)
        """
        if time_type == "hour":
            self._hours = (self._hours + delta) % 24
            self._hour_label.configure(text=f"{self._hours:02d}")
        elif time_type == "minute":
            self._minutes = (self._minutes + delta) % 60
            self._minute_label.configure(text=f"{self._minutes:02d}")
        elif time_type == "second":
            self._seconds = (self._seconds + delta) % 60
            self._second_label.configure(text=f"{self._seconds:02d}")

    def _on_mouse_wheel(self, event, time_type):
        """鼠标滚轮事件处理
        
        Args:
            event: 滚轮事件
            time_type: 'hour', 'minute', 或 'second'
        """
        # Windows: event.delta > 0 表示向上滚动, < 0 表示向下滚动
        # Linux: Button-4 为向上, Button-5 为向下
        if event.num == 4:
            delta = 1
        elif event.num == 5:
            delta = -1
        elif event.delta > 0:
            delta = 1
        else:
            delta = -1
        self._adjust_time(time_type, delta)

    def _on_start_click(self, event=None):
        """开始按钮点击处理"""
        if self._on_start_callback:
            self._on_start_callback(self._hours, self._minutes, self._seconds)

    def _create_countdown_mode(self):
        """创建倒计时模式界面"""
        self._countdown_frame = tk.Frame(self.window, bg=self.BG_COLOR)

        # 进度环 Canvas
        canvas_size = 220
        self._canvas = tk.Canvas(
            self._countdown_frame,
            width=canvas_size,
            height=canvas_size,
            bg=self.BG_COLOR,
            highlightthickness=0
        )
        self._canvas.pack(pady=(40, 10))

        # 绘制初始进度环
        self._draw_progress_ring(1.0)

        # 进度环中央时间显示
        self._time_label_countdown = tk.Label(
            self._countdown_frame,
            text="00:00:00",
            font=(self.FONT_MONO, 28, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.BG_COLOR
        )
        self._time_label_countdown.place(in_=self._canvas, relx=0.5, rely=0.5, anchor="center")

        # 状态文字
        self._status_label = tk.Label(
            self._countdown_frame,
            text="倒计时中...",
            font=(self.FONT_FAMILY_CN, 12),
            fg=self.TEXT_SECONDARY,
            bg=self.BG_COLOR
        )
        self._status_label.pack(pady=(10, 20))

        # 取消按钮
        cancel_btn = tk.Label(
            self._countdown_frame,
            text="取消",
            font=(self.FONT_FAMILY_CN, 13, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.ACCENT_COLOR,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        cancel_btn.pack(pady=(10, 20))
        cancel_btn.bind("<Button-1>", self._on_cancel_click)
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.configure(bg=self.ACCENT_HOVER))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.configure(bg=self.ACCENT_COLOR))

    def _draw_progress_ring(self, progress):
        """绘制进度环
        
        Args:
            progress: 进度值 0.0 ~ 1.0
        """
        try:
            self._canvas.delete("progress_ring")

            canvas_size = 220
            padding = 20
            line_width = 8
            x0 = padding
            y0 = padding
            x1 = canvas_size - padding
            y1 = canvas_size - padding

            # 绘制背景圆环（完整圆）
            self._canvas.create_arc(
                x0, y0, x1, y1,
                start=0, extent=360,
                style="arc",
                outline=self.TRACK_COLOR,
                width=line_width,
                tags="progress_ring"
            )

            # 绘制进度弧（从12点方向顺时针）
            if progress > 0:
                extent = -progress * 360
                self._canvas.create_arc(
                    x0, y0, x1, y1,
                    start=90,
                    extent=extent,
                    style="arc",
                    outline=self.PROGRESS_COLOR,
                    width=line_width,
                    tags="progress_ring"
                )
        except TclError:
            pass

    def _on_cancel_click(self, event=None):
        """取消按钮点击处理"""
        if self._on_cancel_callback:
            self._on_cancel_callback()

    # ===== 对外接口方法 =====

    def show(self):
        """显示窗口"""
        try:
            self.window.deiconify()
            self.window.attributes('-topmost', True)
            self._center_window()
            self.window.after(100, lambda: self.window.attributes('-topmost', False))
        except TclError:
            pass

    def hide(self):
        """隐藏窗口"""
        try:
            self.window.withdraw()
        except TclError:
            pass

    def is_visible(self):
        """返回窗口是否可见"""
        try:
            return self.window.state() != "withdrawn" and self.window.winfo_viewable()
        except TclError:
            return False

    def switch_to_setup(self):
        """切换到设置模式"""
        try:
            self._countdown_frame.pack_forget()
            self._setup_frame.pack(fill="both", expand=True)
        except TclError:
            pass

    def switch_to_countdown(self):
        """切换到倒计时模式"""
        try:
            self._setup_frame.pack_forget()
            self._countdown_frame.pack(fill="both", expand=True)
        except TclError:
            pass

    def update_countdown(self, remaining_seconds, total_seconds):
        """更新倒计时显示和进度环
        
        Args:
            remaining_seconds: 剩余秒数
            total_seconds: 总秒数
        """
        try:
            # 计算时间显示
            hours = remaining_seconds // 3600
            minutes = (remaining_seconds % 3600) // 60
            seconds = remaining_seconds % 60
            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

            # 更新时间标签
            self._time_label_countdown.configure(text=time_str)

            # 计算并更新进度
            if total_seconds > 0:
                progress = remaining_seconds / total_seconds
            else:
                progress = 0
            self._draw_progress_ring(progress)

            # 更新状态文字
            if remaining_seconds <= 0:
                self._status_label.configure(text="倒计时结束！")
            else:
                self._status_label.configure(text="倒计时中...")
        except TclError:
            pass

    def set_on_start(self, callback):
        """设置"开始倒计时"按钮的回调
        
        Args:
            callback: 回调函数，接收 (hours, minutes, seconds) 参数
        """
        self._on_start_callback = callback

    def set_on_cancel(self, callback):
        """设置"取消"按钮的回调
        
        Args:
            callback: 回调函数，无参数
        """
        self._on_cancel_callback = callback

    def destroy(self):
        """销毁窗口和根窗口"""
        try:
            self.window.destroy()
        except TclError:
            pass
        try:
            self._root.destroy()
        except TclError:
            pass

    def get_root(self):
        """返回隐藏的根窗口（用于 after() 调度）
        
        Returns:
            tkinter.Tk 根窗口实例
        """
        return self._root


# 测试代码
if __name__ == "__main__":
    def on_start(h, m, s):
        print(f"开始倒计时: {h:02d}:{m:02d}:{s:02d}")
        app.switch_to_countdown()
        total = h * 3600 + m * 60 + s
        app.update_countdown(total, total)

    def on_cancel():
        print("取消倒计时")
        app.switch_to_setup()

    def on_close():
        print("窗口关闭")
        app.hide()

    app = ClockApp(on_close_callback=on_close)
    app.set_on_start(on_start)
    app.set_on_cancel(on_cancel)
    app.show()
    app.get_root().mainloop()

"""
系统托盘管理模块
使用 pystray 实现系统托盘图标、左键弹窗、右键退出
"""
import pystray
from pystray import MenuItem as item
import threading


class TrayManager:
    def __init__(self, icon_image, on_left_click=None, on_exit=None):
        """
        初始化系统托盘管理器

        Args:
            icon_image: PIL Image 对象，托盘图标
            on_left_click: 左键点击回调函数
            on_exit: 退出回调函数
        """
        self.on_left_click = on_left_click
        self.on_exit = on_exit

        # 创建右键菜单
        # 第一个"打开设置" 设为 default=True, visible=False 实现左键单击触发
        # 第二个"打开设置" 是右键菜单中可见的菜单项
        # Menu.SEPARATOR 作为分隔线
        # "退出" 调用 _exit 方法
        menu = pystray.Menu(
            item('打开设置', self._on_left_click, default=True, visible=False),
            item('打开设置', self._on_left_click),
            pystray.Menu.SEPARATOR,
            item('退出', self._on_exit_click)
        )

        self.icon = pystray.Icon(
            name="desktop-clock",
            icon=icon_image,
            title="桌面闹钟",
            menu=menu
        )

    def _on_left_click(self, icon, item):
        """左键点击处理"""
        if self.on_left_click:
            self.on_left_click()

    def _on_exit_click(self, icon, item):
        """退出菜单点击处理"""
        self._exit()

    def _exit(self):
        """退出处理：调用退出回调并停止托盘图标"""
        if self.on_exit:
            self.on_exit()
        self.icon.stop()

    def run(self):
        """启动托盘图标事件循环（阻塞调用，通常在主线程运行）"""
        self.icon.run()

    def stop(self):
        """停止托盘图标"""
        self.icon.stop()

    def update_icon(self, new_image):
        """
        更新托盘图标图片

        Args:
            new_image: 新的 PIL Image 对象
        """
        self.icon.icon = new_image

    def update_title(self, title):
        """
        更新悬停提示文字

        Args:
            title: 新的提示文字
        """
        self.icon.title = title

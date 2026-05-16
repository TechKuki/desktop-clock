# 🕐 桌面闹钟 Desktop Clock

一款轻量级 Windows 桌面倒计时闹钟应用，启动后仅在系统托盘运行，不占用任务栏空间。

## ✨ 功能介绍

- **系统托盘驻留**：程序启动后直接最小化到系统托盘，任务栏无窗口显示
- **左键弹出设置界面**：左键点击托盘图标弹出深色主题的倒计时设置窗口
- **倒计时功能**：支持设置小时/分钟/秒，实时显示进度环和剩余时间
- **Windows 通知**：倒计时结束后弹出 Windows 系统原生通知提醒
- **右键退出菜单**：右键点击托盘图标可打开设置或退出程序
- **精美界面**：深色主题 + Canvas 进度环，现代简约风格

## 📦 安装步骤

### 1. 克隆项目

```bash
git clone <repo-url>
cd desktop-clock
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

> **Python 版本要求**：Python 3.8 及以上

## 🚀 运行方式

```bash
python main.py
```

运行后程序将出现在系统托盘中：
- **左键** 托盘图标 → 打开倒计时设置界面
- **右键** 托盘图标 → 弹出菜单（打开设置 / 退出）

## 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| **Python 3** | 主要编程语言 |
| **tkinter** | GUI 界面（Python 内置） |
| **pystray** | 系统托盘图标与菜单 |
| **Pillow** | 闹钟图标动态绘制 |
| **plyer** | Windows 系统原生通知 |

## 📁 项目结构

```
desktop-clock/
├── main.py              # 程序入口，协调各模块
├── ui.py                # GUI 界面模块（深色主题 + 进度环）
├── tray.py              # 系统托盘模块（pystray）
├── timer.py             # 倒计时逻辑模块
├── notifier.py          # Windows 通知模块（plyer）
├── icon_generator.py    # 托盘图标生成模块（Pillow）
├── requirements.txt     # 依赖声明
└── README.md            # 项目说明
```

## 📄 License

MIT License

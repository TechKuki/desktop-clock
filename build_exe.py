"""
一键打包脚本 - 将桌面闹钟打包为单个 exe 文件
使用方法: python build_exe.py
"""

import subprocess
import sys
import os

# 确保在项目根目录下运行
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_pyinstaller():
    """检查并安装 PyInstaller"""
    try:
        import PyInstaller
        print(f"✓ PyInstaller {PyInstaller.__version__} 已安装")
    except ImportError:
        print("⏳ 正在安装 PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller 安装完成")


def generate_ico():
    """使用项目自带的 icon_generator 生成 .ico 文件"""
    from icon_generator import create_tray_icon

    ico_path = os.path.join(os.path.dirname(__file__), "app_icon.ico")

    # 生成多尺寸图标（Windows .ico 推荐包含多种尺寸）
    sizes = [16, 24, 32, 48, 64, 128, 256]
    images = []
    for s in sizes:
        images.append(create_tray_icon(size=s))

    # 保存为 .ico（Pillow 支持多尺寸 .ico 写入）
    images[0].save(
        ico_path,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:],
    )
    print(f"✓ 图标已生成: {ico_path}")
    return ico_path


def build():
    """执行 PyInstaller 打包"""
    ico_path = generate_ico()

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",          # 覆盖之前的构建
        "--onefile",            # 打包为单个 exe
        "--windowed",           # 不显示控制台窗口 (等效于 --noconsole)
        f"--icon={ico_path}",   # 应用图标
        "--name=桌面闹钟",       # 输出文件名
        # 隐式导入（pystray 和 Pillow 部分模块可能需要）
        "--hidden-import=pystray._win32",
        "--hidden-import=PIL._tkinter_finder",
        # 入口
        "main.py",
    ]

    print("\n⏳ 开始打包...")
    print(f"  命令: {' '.join(cmd)}\n")

    result = subprocess.run(cmd)

    if result.returncode == 0:
        exe_path = os.path.join("dist", "桌面闹钟.exe")
        abs_path = os.path.abspath(exe_path)
        size_mb = os.path.getsize(abs_path) / (1024 * 1024)
        print(f"\n{'='*50}")
        print(f"✅ 打包成功！")
        print(f"   文件: {abs_path}")
        print(f"   大小: {size_mb:.1f} MB")
        print(f"{'='*50}")
    else:
        print(f"\n❌ 打包失败，返回码: {result.returncode}")
        sys.exit(1)


if __name__ == "__main__":
    print("=" * 50)
    print("  桌面闹钟 - 打包工具")
    print("=" * 50)
    print()

    check_pyinstaller()
    build()

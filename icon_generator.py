"""
图标生成模块 - 使用 Pillow 生成闹钟样式的托盘图标和通知图标
"""

import math
import os
import tempfile
from PIL import Image, ImageDraw


def create_tray_icon(size=64):
    """
    创建闹钟样式的系统托盘图标。

    Args:
        size: 图标尺寸（像素），默认 64x64

    Returns:
        PIL.Image.Image: 生成的闹钟图标
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    center_x = size // 2
    center_y = size // 2
    margin = max(size // 16, 1)

    # ── 深色圆形背景 ──
    bg_radius = size // 2 - margin
    draw.ellipse(
        [center_x - bg_radius, center_y - bg_radius,
         center_x + bg_radius, center_y + bg_radius],
        fill=(45, 45, 60, 255),
    )

    # ── 绘制参数 ──
    line_color = (240, 240, 255, 255)
    thin = max(size // 32, 1)
    thick = max(size // 20, 1)

    # ── 顶部两个铃铛（小圆弧） ──
    bell_radius = int(bg_radius * 0.28)
    bell_offset_x = int(bg_radius * 0.52)
    bell_offset_y = int(bg_radius * 0.58)

    # 左铃铛
    left_bell_cx = center_x - bell_offset_x
    left_bell_cy = center_y - bell_offset_y
    draw.arc(
        [left_bell_cx - bell_radius, left_bell_cy - bell_radius,
         left_bell_cx + bell_radius, left_bell_cy + bell_radius],
        start=200, end=20,
        fill=line_color, width=thin,
    )

    # 右铃铛
    right_bell_cx = center_x + bell_offset_x
    right_bell_cy = center_y - bell_offset_y
    draw.arc(
        [right_bell_cx - bell_radius, right_bell_cy - bell_radius,
         right_bell_cx + bell_radius, right_bell_cy + bell_radius],
        start=160, end=340,
        fill=line_color, width=thin,
    )

    # ── 表盘外圈 ──
    dial_radius = int(bg_radius * 0.62)
    draw.ellipse(
        [center_x - dial_radius, center_y - dial_radius,
         center_x + dial_radius, center_y + dial_radius],
        outline=line_color, width=thick,
    )

    # ── 刻度（12 个小点） ──
    for i in range(12):
        angle = math.radians(i * 30 - 90)
        tick_outer = dial_radius - thick
        tick_inner = int(tick_outer * 0.82)
        x1 = center_x + int(tick_inner * math.cos(angle))
        y1 = center_y + int(tick_inner * math.sin(angle))
        x2 = center_x + int(tick_outer * math.cos(angle))
        y2 = center_y + int(tick_outer * math.sin(angle))
        draw.line([(x1, y1), (x2, y2)], fill=line_color, width=thin)

    # ── 时针（指向 10 点方向） ──
    hour_angle = math.radians(10 * 30 - 90)  # 10 点
    hour_len = int(dial_radius * 0.45)
    hx = center_x + int(hour_len * math.cos(hour_angle))
    hy = center_y + int(hour_len * math.sin(hour_angle))
    draw.line([(center_x, center_y), (hx, hy)], fill=line_color, width=thick)

    # ── 分针（指向 2 点方向） ──
    min_angle = math.radians(2 * 30 - 90)  # 10 分（2 的位置）
    min_len = int(dial_radius * 0.65)
    mx = center_x + int(min_len * math.cos(min_angle))
    my = center_y + int(min_len * math.sin(min_angle))
    draw.line([(center_x, center_y), (mx, my)], fill=line_color, width=thin)

    # ── 中心圆点 ──
    dot_r = max(thick, 2)
    draw.ellipse(
        [center_x - dot_r, center_y - dot_r,
         center_x + dot_r, center_y + dot_r],
        fill=line_color,
    )

    # ── 底部支脚 ──
    foot_y_start = center_y + dial_radius + thick
    foot_y_end = center_y + bg_radius - margin
    foot_spread = int(dial_radius * 0.55)

    # 左支脚
    draw.line(
        [(center_x - int(dial_radius * 0.3), foot_y_start),
         (center_x - foot_spread, foot_y_end)],
        fill=line_color, width=thin,
    )
    # 右支脚
    draw.line(
        [(center_x + int(dial_radius * 0.3), foot_y_start),
         (center_x + foot_spread, foot_y_end)],
        fill=line_color, width=thin,
    )

    return img


def create_notification_icon(size=128):
    """
    创建用于系统通知的大尺寸闹钟图标，保存为临时文件。

    Args:
        size: 图标尺寸（像素），默认 128x128

    Returns:
        str: 临时图标文件的绝对路径
    """
    icon = create_tray_icon(size=size)

    # 保存到临时文件（不会自动删除，调用者可自行清理）
    tmp_dir = tempfile.gettempdir()
    icon_path = os.path.join(tmp_dir, "desktop_clock_notification.png")
    icon.save(icon_path, format="PNG")

    return icon_path


# ── 供直接运行时预览 ──
if __name__ == "__main__":
    tray = create_tray_icon(64)
    tray.save("tray_icon_preview.png")
    print("托盘图标已保存: tray_icon_preview.png")

    notif_path = create_notification_icon(128)
    print(f"通知图标已保存: {notif_path}")

"""
Windows 系统通知模块
使用 Windows 原生方式发送 Toast 通知，避免在系统托盘残留图标
"""

import subprocess
import threading


class Notifier:
    """Windows 系统通知封装类（无残留托盘图标）"""

    def __init__(self, app_name: str = "桌面闹钟"):
        self.app_name = app_name

    def send_notification(self, title: str, message: str, timeout: int = 10) -> None:
        """发送 Windows 系统通知

        使用 PowerShell 调用 Windows Toast 通知 API，
        不会在系统托盘产生残留图标。

        Args:
            title: 通知标题
            message: 通知内容
            timeout: 通知显示时长（秒），默认 10 秒
        """
        # 在后台线程中发送通知，避免阻塞调用者
        thread = threading.Thread(
            target=self._send_toast,
            args=(title, message, timeout),
            daemon=True
        )
        thread.start()

    def _send_toast(self, title: str, message: str, timeout: int) -> None:
        """通过 PowerShell 发送 Windows Toast 通知

        使用 .NET 的 Windows.UI.Notifications API，
        这是 Windows 10/11 原生 Toast 通知机制，不会创建额外托盘图标。
        """
        # 转义 PowerShell 中的特殊字符
        title_escaped = title.replace("'", "''").replace('"', '`"')
        message_escaped = message.replace("'", "''").replace('"', '`"')

        ps_script = f'''
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom, ContentType = WindowsRuntime] | Out-Null

$template = @"
<toast duration="short">
    <visual>
        <binding template="ToastGeneric">
            <text>{title_escaped}</text>
            <text>{message_escaped}</text>
        </binding>
    </visual>
    <audio src="ms-winsoundevent:Notification.Default"/>
</toast>
"@

$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml($template)

$appId = '{{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}}\\WindowsPowerShell\\v1.0\\powershell.exe'
$toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($appId).Show($toast)
'''

        try:
            subprocess.run(
                ['powershell', '-NoProfile', '-NonInteractive', '-Command', ps_script],
                capture_output=True,
                timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except subprocess.TimeoutExpired:
            print(f"[通知] Toast 通知发送超时")
        except FileNotFoundError:
            # PowerShell 不可用，使用 fallback
            self._fallback_notification(title, message)
        except Exception as e:
            print(f"[通知] Toast 通知发送失败: {e}")
            self._fallback_notification(title, message)

    def _fallback_notification(self, title: str, message: str) -> None:
        """Fallback：使用 Windows msg 命令或控制台输出"""
        try:
            # 尝试使用 Windows balloon tip (VBScript 方式)
            vbs_script = (
                f'Set objShell = CreateObject("WScript.Shell")\n'
                f'objShell.Popup "{message}", 10, "{title}", 64'
            )
            subprocess.run(
                ['cscript', '//nologo', '//e:vbscript', '/dev/stdin'],
                input=vbs_script,
                capture_output=True,
                timeout=12,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except Exception:
            # 最终 fallback：打印到控制台
            print(f"[通知] {title}: {message}")


# 模块级默认实例
_default_notifier = Notifier()


def notify(title: str, message: str, timeout: int = 10) -> None:
    """模块级便捷函数，使用默认 Notifier 实例发送通知

    Args:
        title: 通知标题
        message: 通知内容
        timeout: 通知显示时长（秒），默认 10 秒
    """
    _default_notifier.send_notification(title, message, timeout)

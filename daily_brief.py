"""每日一言/天气早报脚本(macOS 桌面通知版)。"""

import argparse
import json
import random
import subprocess
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

WTTR_BASE = "https://wttr.in"

QUOTES = [
    "生活不是等待风暴过去,而是学会在雨中起舞。",
    "The best way to get started is to quit talking and begin doing.",
    "既然选择了远方,便只顾风雨兼程。",
    "Success is not final, failure is not fatal: it is the courage to continue that counts.",
    "不要因为走得太远,忘记为什么出发。",
    "The only way to do great work is to love what you do.",
    "山高路远,步履不停。",
    "It does not matter how slowly you go as long as you do not stop.",
    "愿你走出半生,归来仍是少年。",
    "Believe you can and you're halfway there.",
    "所有的胜利,与征服自己的胜利比起来,都微不足道。",
    "The future belongs to those who believe in the beauty of their dreams.",
    "不要等待机会,而要创造机会。",
    "Life is 10% what happens to you and 90% how you react to it.",
    "阳光总在风雨后,请相信有彩虹。",
    "Do what you can, with what you have, where you are.",
    "心之所向,素履以往。",
    "Every accomplishment starts with the decision to try.",
    "路虽远,行则将至;事虽难,做则必成。",
    "You are never too old to set another goal or to dream a new dream.",
    "静水流深,沧笙踏歌。",
    "Great things are done by a series of small things brought together.",
    "把每一个平凡的日子,都过成想要的生活。",
    "The best time to plant a tree was 20 years ago. The second best time is now.",
    "愿你眼中总有光芒,活成心中的向往。",
    "Difficult roads often lead to beautiful destinations.",
    "人生海海,山山而川,不过尔尔。",
    "Start where you are. Use what you have. Do what you can.",
    "但行好事,莫问前程。",
    "A year from now you may wish you had started today.",
    "愿岁月可回首,且以深情共白头。",
    "The harder you work for something, the greater you'll feel when you achieve it.",
]


def pick_quote() -> str:
    """随机返回一条内置一言。"""
    return random.choice(QUOTES)


def fetch_weather(city: Optional[str], timeout: float = 5.0) -> dict:
    """调用 wttr.in 获取天气信息,失败时返回带 error 字段的字典。"""
    url = f"{WTTR_BASE}/{city or ''}?format=j1"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status != 200:
                return {"error": f"HTTP {resp.status}"}
            data = json.loads(resp.read().decode("utf-8"))
        current = data["current_condition"][0]
        return {
            "temp_c": current["temp_C"],
            "feels_like_c": current["FeelsLikeC"],
            "desc": current["weatherDesc"][0]["value"],
            "humidity": current["humidity"],
            "wind_kmph": current["windspeedKmph"],
        }
    except (urllib.error.URLError, TimeoutError) as e:
        return {"error": f"网络请求失败: {e}"}
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        return {"error": f"数据解析失败: {e}"}


def format_report(weather: dict, quote: str, city: Optional[str]) -> str:
    """拼装早报文本:日期 + 一言 + 天气。"""
    now = datetime.now()
    lines = [
        f"===== 每日早报 {now.strftime('%Y-%m-%d %A %H:%M')} =====",
        "",
        f"一言: {quote}",
        "",
    ]
    if "error" in weather:
        lines.append(f"天气信息获取失败: {weather['error']}")
    else:
        location = city or "当前位置"
        lines.append(
            f"天气({location}): {weather['desc']}, "
            f"温度 {weather['temp_c']}°C(体感 {weather['feels_like_c']}°C), "
            f"湿度 {weather['humidity']}%, 风速 {weather['wind_kmph']} km/h"
        )
    return "\n".join(lines)


def format_notification_parts(weather: dict, quote: str, city: Optional[str]) -> Tuple[str, str, str]:
    """返回 (title, subtitle, message),分别对应通知的标题/副标题/正文。

    副标题只保留最核心的天气信息(避免过长被截断),
    次要信息(湿度、风速)放进正文,和一言一起展示。
    """
    now = datetime.now()
    title = f"每日早报 {now.strftime('%Y-%m-%d %A')}"
    if "error" in weather:
        subtitle = "天气信息获取失败"
        message = f"{weather['error']}\n{quote}"
    else:
        location = city or "当前位置"
        subtitle = f"{location} {weather['desc']} {weather['temp_c']}°C(体感{weather['feels_like_c']}°C)"
        message = f"湿度{weather['humidity']}% 风速{weather['wind_kmph']}km/h\n{quote}"
    return title, subtitle, message


def write_log(report: str, log_path: Path) -> None:
    """将早报文本追加写入日志文件。"""
    with log_path.open("a", encoding="utf-8") as f:
        f.write(report + "\n\n")


def _escape_applescript(text: str) -> str:
    """转义 AppleScript 字符串中的反斜杠、双引号和换行符。"""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return escaped.replace("\n", "\\n")


def send_notification(title: str, subtitle: str, message: str) -> bool:
    """通过 osascript 调用 macOS 系统通知中心弹出桌面通知。

    返回 True 表示 osascript 命令本身执行成功(不代表通知一定被用户看到,
    但至少排除了命令执行失败、找不到 osascript 等问题)。
    失败时在终端打印明确的排查提示。
    """
    script = (
        f'display notification "{_escape_applescript(message)}" '
        f'with title "{_escape_applescript(title)}" '
        f'subtitle "{_escape_applescript(subtitle)}"'
    )
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"[通知发送异常] {e}")
        return False

    if result.returncode != 0:
        print(
            "[通知发送失败] osascript 返回非零退出码,"
            f"stderr: {result.stderr.strip() or '(空)'}\n"
            "请检查: 系统设置 -> 通知 中是否已允许触发该脚本的应用(如脚本编辑器/终端)发送通知,"
            "以及是否处于专注模式(勿扰模式)。"
        )
        return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="每日一言/天气早报(macOS 桌面通知)")
    parser.add_argument("--city", default=None, help="城市名(英文,如 Beijing);不传则自动按 IP 定位")
    parser.add_argument("--log", action="store_true", help="追加写入 daily_brief.log")
    parser.add_argument("--timeout", type=float, default=5.0, help="天气请求超时时间(秒)")
    args = parser.parse_args()

    weather = fetch_weather(args.city, args.timeout)
    quote = pick_quote()
    report = format_report(weather, quote, args.city)

    print(report)

    title, subtitle, message = format_notification_parts(weather, quote, args.city)
    notified = send_notification(title, subtitle, message)
    if not notified:
        print("[提示] 桌面通知未能确认发送成功,以上终端输出可作为早报内容的备选查看方式。")

    if args.log:
        write_log(report, Path(__file__).parent / "daily_brief.log")


if __name__ == "__main__":
    main()

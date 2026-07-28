# 每日一言/天气早报(macOS 桌面通知版)

一个零依赖的小脚本:运行后自动弹出 macOS 桌面通知,内容包含一条随机一言 + 当前天气简报。同时终端会打印同样内容,方便调试。

## 依赖

仅需系统自带的 Python 3(macOS 自带)和 macOS 系统命令 `osascript`,无需 `pip install` 任何第三方包。

## 使用方法

```bash
# 自动按 IP 定位天气,弹出桌面通知
python3 daily_brief.py

# 指定城市(英文名,多单词用 + 连接,如 "New+York")
python3 daily_brief.py --city Beijing

# 同时把早报内容追加写入 daily_brief.log
python3 daily_brief.py --log

# 自定义天气请求超时时间(默认 5 秒)
python3 daily_brief.py --timeout 8
```

首次弹出通知时,macOS 可能会请求"允许终端/Python 发送通知"的权限,请在系统设置 → 通知 中允许对应应用发送通知,否则不会看到弹窗(但终端打印和 `--log` 写入不受影响)。

## 配合 crontab 定时执行

编辑 crontab:

```bash
crontab -e
```

添加一行,例如每天早上 8:00 自动弹出早报通知,并把执行日志追加到 `cron.log` 便于排查问题:

```
0 8 * * * /usr/bin/python3 /path/to/daily-brief/daily_brief.py --log >> /path/to/daily-brief/cron.log 2>&1
```

注意事项:

- crontab 任务的 `PATH` 环境变量比交互式终端更精简,建议使用 Python 的绝对路径(可用 `which python3` 查看)
- macOS 出于安全策略,cron 任务触发的通知有时需要先手动运行一次脚本、并在系统设置里给 Terminal(或 cron 关联的进程)开启通知权限,才能确保定时任务也能正常弹窗
- 如果长期不使用 `--log`,日志文件不会生成;首次使用 `--log` 会自动在脚本同目录创建 `daily_brief.log`

## 断网/接口异常处理

天气数据来自 [wttr.in](https://wttr.in),网络异常或接口返回异常时,通知和终端输出中天气部分会显示具体失败原因(如"网络请求失败: ..."),不影响一言部分正常展示,脚本不会因此崩溃退出。

## 常见问题排查

桌面通知没有弹出、crontab 定时任务未生效等问题,参见 [QA.md](./QA.md)。

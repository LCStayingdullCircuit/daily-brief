# 常见问题排查 (QA)

## 桌面通知没有弹出

`--log` 生成的 `daily_brief.log` 和终端输出始终包含完整早报内容,所以即使通知没弹出,内容也不会丢失。如果发现没有弹出通知,按顺序排查:

1. **确认 osascript 本身能否弹通知**(排除脚本问题):
   ```bash
   osascript -e 'display notification "测试内容" with title "测试标题"'
   ```
   如果这条命令也没有弹窗,说明是系统权限问题,不是脚本问题。

2. **检查通知权限归属**:macOS 上 `osascript` 触发的通知权限归属于实际执行 `osascript` 的进程(常见是"脚本编辑器" Script Editor,而不是 Terminal)。打开"系统设置 → 通知",查找是否有"脚本编辑器"或类似条目,确认已允许通知。如果列表里找不到该条目,说明它从未成功发送过通知(先有鸡还是先有蛋问题)——需要先在"脚本编辑器"App 里手动运行一次 `display notification "test"`,触发系统权限请求弹窗并同意。

3. **检查专注模式(勿扰模式)**:控制中心里如果开启了专注模式,所有通知会被静默拦截且不报错。检查右上角控制中心图标。

4. **查看脚本自身的报错提示**:脚本内部对 `osascript` 调用做了返回码检查,如果发送失败会在终端(或 `--log`/`cron.log` 对应的重定向文件里)打印类似:
   ```
   [通知发送失败] osascript 返回非零退出码, stderr: ...
   ```
   的提示,可以据此判断是权限问题还是命令本身报错。

## crontab 定时任务未触发

如果连终端打印的早报内容都没有出现在 `cron.log` 里,问题不在通知,而在 cron 任务本身没跑起来。常见原因是 macOS 的"完全磁盘访问权限"限制了 `cron`,需要去"系统设置 → 隐私与安全性 → 完全磁盘访问权限"中添加 `/usr/sbin/cron`。

## 天气信息一直获取失败

- 检查网络连接是否正常
- 手动访问 `https://wttr.in/?format=j1` 确认接口是否可用(有时服务端限流或临时不可用)
- 城市名包含空格时(如 "New York"),用 `+` 连接单词,如 `--city New+York`

## Python 报错 `unsupported operand type(s) for |: 'type' and 'NoneType'`

这是 Python 版本过低导致的。`str | None` 这种写法(PEP 604)需要 Python 3.10+。脚本已改为使用 `typing.Optional`/`typing.Tuple`,兼容 Python 3.8+,如果仍报此错误,请确认使用的是脚本最新版本。

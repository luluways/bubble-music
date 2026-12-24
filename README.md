# 虹彩呼吸 · Iridescent Breath

对着一口气吹出的泡泡乐团：参与者对着行空板 K10 吹气，网页里升起一串透明虹彩的泡泡；
摄像头（MediaPipe）识别挥手与手掌停留——挥手是气流，手掌停留是隐形的阻挡物。
泡泡彼此碰撞、撞墙、撞上阻挡物时触发音符，力度决定强弱，碰撞类型决定音色，
网页同时生成和弦与伴奏，让随机的音符落进一段持续变化的音乐。

技术：p5.js 1.11.3 · MediaPipe Tasks Vision 0.10.21（HandLandmarker）· Web Audio API（全部合成，无音频文件）·
UNIHIKER K10（MicroPython，AHT20 温湿度传感器检测吹气，USB 串口 / Web Serial 连接网页）· 电脑麦克风作为备用吹气输入。

在线：https://luluways.github.io/bubble-music/ （电脑版 Chrome / Edge；点"开始"后允许摄像头和麦克风，K10 芯片上点"连接"选 COM 口）

## 操作

| 输入 | 效果 |
|---|---|
| 对 K10 右上角传感器吹气 / 对电脑麦克风吹 / 点按 / 空格（按住 = 连吹） | 升起 1–3 个泡泡，越用力越多越快 |
| 挥手（手掌快速移动） | 一阵气流，把附近泡泡推走 |
| 手掌停住 0.35 秒 | 隐形的圆形阻挡物，泡泡撞上会弹开并响一声玻璃铃 |
| 泡泡 ↔ 泡泡 | 水滴音（FM）；泡泡 ↔ 边界：拨弦（Karplus-Strong）；越用力越响越亮 |
| F | 全屏 |

## 本地运行

```
node tools/serve.js        # http://127.0.0.1:8765/ ，演出时用，不依赖网络加载页面本身
```

## K10 固件（`k10/main.py`）

MicroPython v0.9.2 固件（skill `unihiker-k10-micropython/firmware/`），用 esptool 刷到 0x0；
`mpremote connect COMx cp k10/main.py :main.py` 上传，板子自动运行。
串口每 200 ms 输出一行 `{"c":吹气次数,"s":强度,"h":湿度,"t":毫秒}`，网页按 `c` 的增量生成泡泡。
刷写前的原厂 16 MB 备份在 `k10/backup/`（不入库）。

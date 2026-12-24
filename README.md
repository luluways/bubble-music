# 虹彩呼吸 · Iridescent Breath

对着一口气吹出的泡泡乐团：参与者对着行空板 K10 吹气，网页里升起一串透明虹彩的泡泡；
摄像头（MediaPipe）识别挥手与手掌停留——挥手是气流，手掌停留是隐形的阻挡物。
泡泡彼此碰撞、撞墙、撞上阻挡物时触发音符，力度决定强弱，碰撞类型决定音色，
网页同时生成和弦与伴奏，让随机的音符落进一段持续变化的音乐。

技术：p5.js 1.11.3 · MediaPipe Tasks Vision（HandLandmarker）· Web Audio API（全部合成，无音频文件）·
UNIHIKER K10（MicroPython，AHT20 温湿度传感器检测吹气，USB 串口 / Web Serial 连接网页）· 电脑麦克风作为备用吹气输入。

在线：https://luluways.github.io/bubble-music/

# 呼吸花园 Breathing Garden · K10 吹气传感器 — UNIHIKER K10, MicroPython v0.9.2
#
# 作用：读板载 AHT20 湿度 → 检测"吹气"（湿度在 1.5 秒内比窗口最低值高出 ≥ 阈值）
#       → USB 串口输出一行 JSON → 三颗 RGB 闪一下 → 屏幕局部刷新
#
# 串口协议（每行一个 JSON，网页用 Web Serial 读取，按 c 的增量生成泡泡）：
#   {"c":吹气次数,"s":强度0.6-1.5,"h":湿度%RH,"t":开机毫秒}
#   平时每 200 ms 发一行心跳，吹气瞬间立刻发一行。
#
# 上传：mpremote connect COMx cp main.py :main.py   然后按 RST 或 mpremote reset

from unihiker_k10 import screen, rgb, temp_humi
import time, sys

# ---------- 可调参数 ----------
SAMPLE_MS        = 120    # 湿度采样间隔（毫秒）
WINDOW_MS        = 1500   # 滑动窗口：和这段时间内的最低湿度比较
RISE_THRESH      = 3.0    # %RH，窗口内升高超过此值 = 一次吹气
RISE_THRESH_FAST = 2.0    # 刚吹过（6 秒内）再吹，用更低的阈值，连续吹气更容易被识别
REFRACT_MS       = 700    # 两次吹气最短间隔
HEARTBEAT_MS     = 200    # 心跳间隔
BAR_MIN, BAR_MAX = 30.0, 80.0   # 屏幕湿度条的范围 %RH

# ---------- 屏幕布局（240x320, dir=2） ----------
BG      = 0x000000
WHITE   = 0xFFFFFF
CYAN    = 0x7EF0D0
BLUE    = 0x7FB8FF
DIM     = 0x6F7A99
PINK    = 0xFF9AD5
BAR_X, BAR_Y, BAR_W, BAR_H = 10, 118, 220, 16

def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v

def text_rect(y, h=30):                      # 用背景色盖住一行，再写新内容（局部刷新）
    screen.draw_rect(x=0, y=y, w=240, h=h, bcolor=BG, fcolor=BG)

def draw_static():
    screen.show_bg(color=BG)
    screen.draw_text(text="呼吸花园", x=10, y=8, font_size=24, color=WHITE)
    screen.draw_text(text="对着右上角", x=10, y=232, font_size=24, color=DIM)
    screen.draw_text(text="的传感器吹气", x=10, y=260, font_size=24, color=DIM)
    screen.draw_rect(x=BAR_X, y=BAR_Y, w=BAR_W, h=BAR_H, bcolor=DIM)
    screen.show_draw()

# ---------- 初始化 ----------
rgb.brightness(6)
rgb.write(color=0x000000)
screen.init(dir=2)
draw_static()

win = []                 # [(t_ms, humi)] 滑动窗口
floor = None             # 上次吹气后的基线：只随湿度回落而下降，防止同一口气触发两次
count = 0
last_blow = -10000
last_beat = 0
last_h = None
last_bar = -1
last_cnt = -1
last_flash = 0
flash_on = False
t0 = time.ticks_ms()

def emit(strength, h):
    global last_beat
    sys.stdout.write('{"c":%d,"s":%.2f,"h":%.1f,"t":%d}\n' % (count, strength, h, time.ticks_diff(time.ticks_ms(), t0)))
    last_beat = time.ticks_ms()

def flash():
    global flash_on, last_flash
    rgb.write(color=0x9FDFFF)
    flash_on = True
    last_flash = time.ticks_ms()
    text_rect(185)
    screen.draw_text(text="● 吹气！ +1", x=10, y=185, font_size=24, color=PINK)
    screen.show_draw()

def unflash():
    global flash_on
    rgb.write(color=0x000000)
    flash_on = False
    text_rect(185)
    screen.show_draw()

def loop():
    global win, floor, count, last_blow, last_beat, last_h, last_bar, last_cnt
    while True:
        now = time.ticks_ms()
        try:
            h = float(temp_humi.read_humi())
        except Exception as e:
            h = None

        if h is not None and h > 0:
            if floor is None:
                floor = h
            floor = min(floor, h)          # 基线只会跟着湿度回落往下走
            win.append((now, h))
            while win and time.ticks_diff(now, win[0][0]) > WINDOW_MS:
                win.pop(0)
            lo = max(min(w[1] for w in win), floor)
            rise = h - lo
            thresh = RISE_THRESH_FAST if time.ticks_diff(now, last_blow) < 6000 else RISE_THRESH
            if rise >= thresh and time.ticks_diff(now, last_blow) > REFRACT_MS and time.ticks_diff(now, last_blow) >= 0:
                count += 1
                last_blow = now
                floor = h                   # 这口气已经被计入，下一口必须比现在更高
                strength = clamp(0.6 + (rise - thresh) / 6.0, 0.6, 1.5)
                emit(strength, h)
                flash()

            # --- 局部刷新：只有数值变了才重画 ---
            if last_h is None or abs(h - last_h) >= 0.1:
                text_rect(44)
                screen.draw_text(text="湿度 %.1f %%" % h, x=10, y=44, font_size=24, color=CYAN)
                last_h = h
            bar = int(clamp((h - BAR_MIN) / (BAR_MAX - BAR_MIN), 0, 1) * (BAR_W - 2))
            if bar != last_bar:
                screen.draw_rect(x=BAR_X + 1, y=BAR_Y + 1, w=max(1, last_bar if last_bar > 0 else 1), h=BAR_H - 2, bcolor=BG, fcolor=BG)
                screen.draw_rect(x=BAR_X + 1, y=BAR_Y + 1, w=max(1, bar), h=BAR_H - 2, fcolor=BLUE)
                last_bar = bar
            if count != last_cnt:
                text_rect(80)
                screen.draw_text(text="吹气 x%d" % count, x=10, y=80, font_size=24, color=WHITE)
                last_cnt = count
                text_rect(150)
                screen.draw_text(text="上升 %+.1f %%" % rise, x=10, y=150, font_size=24, color=DIM)
            screen.show_draw()

        # RGB 闪 250 ms 后熄灭
        if flash_on and time.ticks_diff(now, last_flash) > 250:
            unflash()

        # 心跳
        if time.ticks_diff(now, last_beat) >= HEARTBEAT_MS:
            emit(0, h if h is not None else 0)

        time.sleep_ms(SAMPLE_MS)

try:
    loop()
except KeyboardInterrupt:
    rgb.write(color=0x000000)
    screen.clear()

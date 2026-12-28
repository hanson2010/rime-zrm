"""Generate the Trime theme zrm.trime.yaml.

Usage: python scripts/gen_theme.py [OUTPUT]  (default: zrm.trime.yaml in the project root)
"""
import sys
from pathlib import Path

FONT = "LXGWWenKai-Medium.ttf"
KEY_FONT = "ComicNeue-Bold.ttf"


def q(s):
    """YAML single-quoted scalar."""
    return "'" + s.replace("'", "''") + "'"


def key(**kw):
    parts = []
    for k, v in kw.items():
        if isinstance(v, str):
            parts.append(f"{k}: {q(v)}" if not v.isidentifier() else f"{k}: {v}")
        else:
            parts.append(f"{k}: {v}")
    return "      - {" + ", ".join(parts) + "}\n"


def letter(ch, sym, mode, sym_label=None, width=None):
    extra = {"label_symbol": sym_label} if sym_label else {}
    if width:
        extra["width"] = width
    return key(click=ch, long_click=sym, swipe_up=sym, **extra,
               key_back_color=f"{mode}_key_back_color", key_text_size=KEY,
               key_text_offset_y=TEXT_DOWN)


# 第三行：⇧ 和 ⌫ 各 12.5，7 个字母平分其余宽度（比其他行的字母略宽，减少误触）
ROW3_SIDE = 12.5
ROW3_LETTER = round((100 - 2 * ROW3_SIDE) / 7, 3)
ROW2_SPACER = round((100 - 9 * ROW3_LETTER) / 2, 3)


KEY = 22  # 单字符键（字母、数字、标点、⇧、⌫）字号
TEXT_DOWN = 3  # 字母键的字母下移（sp），与上方的长按符号拉开距离
FUNC = 18  # 功能键字号，与 key_text_size、key_long_text_size 相同
BAR = 15  # 底部切换行字号
BAR_HEIGHT = 44  # 底部切换行行高（其他行 50）
# 中英文、数字键盘都是 4×50 + 44 = 244，按 keyboard_height 等比缩放
GEO = """    width: 10
    height: 50
    keyboard_height: 270
    keyboard_height_land: 190
    horizontal_gap: 6
    vertical_gap: 8
    round_corner: 9
"""


def main_keyboard(name, title, mode, transform, z_sym, z_label, mode_key, mode_hint,
                  toggle, comma, period, num_key, sym_key, num_c, sym_c, shift, space, emoji_c,
                  mode_c):
    out = f"""  {name}:
    name: {title}
    author: Hanson Hu
    ascii_mode: 0
    reset_ascii_mode: true
    label_transform: {transform}
    lock: true
@@GEO@@    keys:
"""
    # 第一行长按数字用 zrm_digit_N（text 动作）：锁定大写时提示不变成 !@#…，长按也不会输入 Shift+数字
    for ch, s in zip("qwertyuiop", "1234567890"):
        out += letter(ch, f"zrm_digit_{s}", mode)
    # 第二行字母与第三行同宽，两端留出余下的宽度
    out += f"      - {{width: {ROW2_SPACER}}}\n"
    # 中文键盘上长按输出与按键不同的字符（见 zrm.schema.yaml 的 punctuator），键上提示显示实际输出
    # 中文键盘：A X C V 为编辑功能（同 Ctrl 快捷键）；S 叹号，D 斜杠，F 连字符（-），
    # G 弹出连接号（U+2013）、破折号（U+2014）候选，H 间隔号，J–L 成对标点；第三行 B–M 冒号、分号、问号。
    # “” 占一键，交替输出前后两半。
    if mode == "zh":
        row2, row3 = ["zrm_select_all", "!", "/", "^", "_", "*", '"', "(", ")"], \
                     ["zrm_cut", "zrm_copy", "zrm_paste", ":", ";", "?"]
        sym_labels = {"s": "！", "f": "-", "g": "– —", "h": "·", "j": "“”",
                      "k": "（", "l": "）", "b": "：", "n": "；", "m": "？"}
    else:
        # 按电脑键盘数字行上档字符的顺序（省略 $ ^）
        row2, row3, sym_labels = list("~!@#%&*()"), list("/-_:;?"), {}
    for ch, s in zip("asdfghjkl", row2):
        out += letter(ch, s, mode, sym_labels.get(ch), ROW3_LETTER)
    out += f"      - {{width: {ROW2_SPACER}}}\n"
    out += key(click=shift, key_text_size=KEY, key_back_color=f"{mode}_func_back_color", width=ROW3_SIDE)
    out += letter("z", z_sym, mode, z_label, ROW3_LETTER)
    for ch, s in zip("xcvbnm", row3):
        out += letter(ch, s, mode, sym_labels.get(ch), ROW3_LETTER)
    out += key(click="zrm_backspace", key_text_size=KEY, key_back_color=f"{mode}_func_back_color", width=ROW3_SIDE)
    # 第四行与第三行对齐：123 在 ⇧ 下、逗号在 Z 下、空格在 X–N 下、句号在 M 下、回车在 ⌫ 下
    out += key(click=num_key, composing=num_c, key_text_size=FUNC, key_back_color=f"{mode}_func_back_color", width=ROW3_SIDE)
    out += key(click=",", key_text_size=KEY, **({"label": comma} if comma != "," else {}),
               key_back_color=f"{mode}_key_back_color", width=ROW3_LETTER)
    out += key(click=space, swipe_left="Left", swipe_right="Right",
               key_text_size=FUNC, key_back_color=f"{mode}_key_back_color", width=round(5 * ROW3_LETTER, 3))
    out += key(click=".", key_text_size=KEY, **({"label": period} if period != "." else {}),
               key_back_color=f"{mode}_key_back_color", width=ROW3_LETTER)
    out += key(click="Return", composing="zrm_return_raw", key_text_size=FUNC, width=ROW3_SIDE,
               key_back_color=f"{mode}_accent_color", key_text_color="accent_text_color")
    # 底部切换行：较矮（行高由首键决定）、用当前键盘强调色的浅色底。
    # 只用两角：左角（123、逗号下方）为中/英切换和简繁或单词/字母，右角（句号、回车下方）为符号面板和表情；
    # 空格键正下方留空，避免按空格偏下时误触。
    bar = {"key_back_color": f"{mode}_bar_back_color", "key_text_color": f"{mode}_bar_text_color",
           "key_text_size": BAR}
    out += key(click=mode_key, composing=mode_c, height=BAR_HEIGHT, width=14, **bar)
    out += key(click=toggle, width=11, **bar)
    out += "      - {width: 50}\n"
    out += key(click=sym_key, composing=sym_c, width=12.5, **bar)
    out += key(click="zrm_emoji", composing=emoji_c, width=12.5, **bar)
    return out


def number_keyboard():
    out = """  zrm_number:
    name: 数字
    author: Hanson Hu
    ascii_mode: 1
    reset_ascii_mode: true
@@GEO@@    keys:
"""
    # 与中英文键盘相同的框架：4 行主键区 + 底部薄荷色矮行（只用两角，中间留空）；
    # 配色同中文键盘（按键底色、青色回车键），单字符键与字母键一样下移
    c = "zh_key_back_color"
    rows = [
        ("+", "="), ("1",), ("2",), ("3",), (",", "@"),
        ("-", "_"), ("4",), ("5",), ("6",), (":", ";"),
        ("*", "%"), ("7",), ("8",), ("9",), ("zrm_backspace",),
        ("/", "\\"), ("zrm_space_num",), ("0",), (".",), ("Return",),
    ]
    widths = [15, 23, 23, 23, 16]
    for i, r in enumerate(rows):
        w = widths[i % 5]
        if r[0] == "zrm_backspace":
            out += key(click="zrm_backspace", key_text_size=KEY, width=w)
        elif r[0] == "zrm_space_num":
            out += key(click="zrm_space_num", key_text_size=FUNC, key_back_color=c, width=w)
        elif r[0] == "Return":
            out += key(click="Return", key_text_size=FUNC, key_back_color="zh_accent_color",
                       key_text_color="accent_text_color", width=w)
        elif len(r) == 2:
            out += key(click=r[0], long_click=r[1], swipe_up=r[1], key_back_color=c, key_text_size=KEY,
                       key_text_offset_y=TEXT_DOWN, width=w)
        else:
            out += key(click=r[0], key_back_color=c, key_text_size=KEY, key_text_offset_y=TEXT_DOWN, width=w)
    # 底部行：左角「返回」（与「中」「英」键同位，都是离开当前模式），右角「符」「表情」（与中英文键盘相同）
    bar = {"key_back_color": "zh_bar_back_color", "key_text_color": "zh_bar_text_color",
           "key_text_size": BAR}
    out += key(click="Keyboard_default", height=BAR_HEIGHT, width=25, **bar)
    out += "      - {width: 50}\n"
    out += key(click="zrm_symbols_ascii", width=12.5, **bar)
    out += key(click="zrm_emoji", width=12.5, **bar)
    return out


def scheme(name, label, link_key, link, c):
    lines = [f"  {name}:", f"    name: {label}", f"    {link_key}: {link}"]
    for k, v in c:
        if k.startswith("#"):
            lines.append(f"    {k}")
        else:
            lines.append(f"    {k}: {v}")
    return "\n".join(lines) + "\n"


# 冷色调：石板灰底色，中文和数字键盘青色（薄荷色底部行），英文蓝色
LIGHT = [
    ("# 候选栏", None),
    ("back_color", "0xeef3f8"),
    ("border_color", "0xeef3f8"),
    ("candidate_text_color", "0x1e293b"),
    ("comment_text_color", "0x64748b"),
    ("label_color", "0x64748b"),
    ("candidate_separator_color", "0xd5dee8"),
    ("hilited_candidate_back_color", "0xdcebf3"),
    ("hilited_candidate_text_color", "0x0e7490"),
    ("hilited_comment_text_color", "0x0e7490"),
    ("hilited_label_color", "0x0e7490"),
    ("hilited_candidate_button_color", "0xd5dee8"),
    ("text_color", "0x1e293b"),
    ("text_back_color", "0xf8fbfd"),
    ("hilited_text_color", "0x0e7490"),
    ("hilited_back_color", "0xeef3f8"),
    ("# 键盘", None),
    ("keyboard_back_color", "0xd9e6e8"),      # 中文配色：青灰（英文配色见 EN_LIGHT）
    ("key_back_color", "0xf8fbfd"),
    ("key_text_color", "0x1e293b"),
    ("key_symbol_color", "0x5b7a80"),         # 长按提示
    ("hilited_key_back_color", "0xc5d1de"),
    ("hilited_key_text_color", "0x1e293b"),
    ("hilited_key_symbol_color", "0x5b7a80"),
    ("off_key_back_color", "0xc9d4e0"),
    ("off_key_text_color", "0x1e293b"),
    ("hilited_off_key_back_color", "0xf8fbfd"),
    ("hilited_off_key_text_color", "0x1e293b"),
    ("on_key_back_color", "0xbf5c0f"),       # 激活的键（单击或锁定的 ⇧、开启的 繁、字母）：暖橙色，与中英文配色都不冲突
    ("on_key_text_color", "0xffffff"),
    ("hilited_on_key_back_color", "0x9a4a0c"),
    ("hilited_on_key_text_color", "0xffffff"),
    ("preview_back_color", "0xf8fbfd"),
    ("preview_text_color", "0x1e293b"),
    ("shadow_color", "0x000000"),
    ("# 各键盘的按键底色与强调色（回车键）", None),
    ("zh_key_back_color", "0xf5fbfb"),       # 淡薄荷色
    ("zh_accent_color", "0x0f7f8f"),
    ("en_key_back_color", "0xf6f9fe"),
    ("en_func_back_color", "0xc6d5ee"),      # 英文键盘的 ⇧、⌫、123
    ("zh_func_back_color", "0xc8dfe2"),      # 中文键盘的 ⇧、⌫、123：青灰
    ("en_accent_color", "0x2f6fd1"),
    ("# 底部切换行：当前键盘强调色的浅色底", None),
    ("zh_bar_back_color", "0xd4ecef"),
    ("zh_bar_text_color", "0x0b5d69"),
    ("en_bar_back_color", "0xd8e4f7"),
    ("en_bar_text_color", "0x234f97"),
    ("accent_text_color", "0xffffff"),
]

DARK = [
    ("# 候选栏", None),
    ("back_color", "0x111a24"),
    ("border_color", "0x111a24"),
    ("candidate_text_color", "0xe2e8f0"),
    ("comment_text_color", "0x8193a7"),
    ("label_color", "0x8193a7"),
    ("candidate_separator_color", "0x223140"),
    ("hilited_candidate_back_color", "0x1d2c3a"),
    ("hilited_candidate_text_color", "0x5fd4e0"),
    ("hilited_comment_text_color", "0x5fd4e0"),
    ("hilited_label_color", "0x5fd4e0"),
    ("hilited_candidate_button_color", "0x223140"),
    ("text_color", "0xe2e8f0"),
    ("text_back_color", "0x1a2633"),
    ("hilited_text_color", "0x5fd4e0"),
    ("hilited_back_color", "0x111a24"),
    ("# 键盘", None),
    ("keyboard_back_color", "0x0b1619"),
    ("key_back_color", "0x1f2b38"),
    ("key_text_color", "0xe2e8f0"),
    ("key_symbol_color", "0x93b9bf"),
    ("hilited_key_back_color", "0x2d3d4e"),
    ("hilited_key_text_color", "0xe2e8f0"),
    ("hilited_key_symbol_color", "0x93b9bf"),
    ("off_key_back_color", "0x16212c"),
    ("off_key_text_color", "0xe2e8f0"),
    ("hilited_off_key_back_color", "0x1f2b38"),
    ("hilited_off_key_text_color", "0xe2e8f0"),
    ("on_key_back_color", "0xe08a2e"),       # 激活的键：琥珀色配深色文字
    ("on_key_text_color", "0x0c131b"),
    ("hilited_on_key_back_color", "0xc27420"),
    ("hilited_on_key_text_color", "0x0c131b"),
    ("preview_back_color", "0x2d3d4e"),
    ("preview_text_color", "0xe2e8f0"),
    ("shadow_color", "0x000000"),
    ("# 各键盘的按键底色与强调色（回车键）", None),
    ("zh_key_back_color", "0x1c2d33"),
    ("zh_accent_color", "0x1395a6"),
    ("en_key_back_color", "0x1e2a3d"),
    ("en_func_back_color", "0x1a2a44"),      # 英文键盘的 ⇧、⌫、123
    ("zh_func_back_color", "0x15303a"),      # 中文键盘的 ⇧、⌫、123
    ("en_accent_color", "0x3b7be0"),
    ("zh_bar_back_color", "0x143840"),
    ("zh_bar_text_color", "0x7fd8e2"),
    ("en_bar_back_color", "0x1a2c48"),
    ("en_bar_text_color", "0x93b8f5"),
    ("accent_text_color", "0xffffff"),
]

# 英文配色：候选栏、键盘底色和长按提示为与英文键盘相同的蓝色系（其余颜色同中文配色）
EN_LIGHT = {
    "back_color": "0xeaf0fa",
    "border_color": "0xeaf0fa",
    "candidate_separator_color": "0xd3dff2",
    "hilited_candidate_back_color": "0xd8e4f7",
    "hilited_candidate_text_color": "0x234f97",
    "hilited_comment_text_color": "0x234f97",
    "hilited_label_color": "0x234f97",
    "hilited_candidate_button_color": "0xd3dff2",
    "text_back_color": "0xf6f9fe",
    "hilited_text_color": "0x234f97",
    "hilited_back_color": "0xeaf0fa",
    "keyboard_back_color": "0xdae3f0",
    "key_symbol_color": "0x5f7394",
    "hilited_key_symbol_color": "0x5f7394",
}
EN_DARK = {
    "back_color": "0x101a2a",
    "border_color": "0x101a2a",
    "candidate_separator_color": "0x1f2e45",
    "hilited_candidate_back_color": "0x1a2c48",
    "hilited_candidate_text_color": "0x93b8f5",
    "hilited_comment_text_color": "0x93b8f5",
    "hilited_label_color": "0x93b8f5",
    "hilited_candidate_button_color": "0x1f2e45",
    "text_back_color": "0x1e2a3d",
    "hilited_text_color": "0x93b8f5",
    "hilited_back_color": "0x101a2a",
    "keyboard_back_color": "0x0b1320",
    "key_symbol_color": "0x9fb2cf",
    "hilited_key_symbol_color": "0x9fb2cf",
}


def with_overrides(base, overrides):
    assert set(overrides) <= {k for k, _ in base}, set(overrides) - {k for k, _ in base}
    return [(k, overrides.get(k, v)) for k, v in base]


HEADER = f"""# Trime theme
# encoding: utf-8
#
# 自然码主题：在同文自带主题 trime.yaml 基础上，提供中文、英文、数字三个键盘、分类符号面板、
# 浅色和深色两套冷色调配色，以及霞鹜文楷字体（fonts/{FONT}）。
# 本文件由 scripts/gen_theme.py 生成：修改主题请改该脚本后重新生成，不要直接编辑本文件。
# 键盘 zrm、zrm_en 分别与方案 zrm、zrm_en 同名，切换到该方案时自动使用。

__include: trime:/

config_version: "3.0"
name: 自然码
author: Hanson Hu

style:
  # 字体：放在用户数据文件夹的 fonts/ 中；缺少字体文件时使用系统字体。
  # 按键上的字母、数字和英文符号用粗体 Comic Neue Bold（字形与霞鹜文楷的西文相近），汉字用霞鹜文楷。
  # latin_font 会排在每种字体之前，因此留空，否则按键字母也会使用霞鹜文楷。
  key_font: [ {KEY_FONT}, {FONT} ]
  label_font: {FONT}
  symbol_font: {FONT}
  preview_font: {FONT}
  popup_font: {FONT}
  candidate_font: {FONT}
  comment_font: {FONT}
  text_font: {FONT}
  latin_font: []
  hanb_font: {FONT}
  # 字号与尺寸
  # 按键字号：单字符键 22（在各键上单独设置），文字标签（「123」「回车」「自然码」等）18。
  key_text_size: 24          # 符号面板的符号和底部按键的字号（同文据此决定符号格的高度）；键盘上的键都单独设置字号
  key_long_text_size: 18     # 多字标签
  symbol_text_size: 14       # 键上方的长按符号
  label_text_size: 14        # 候选序号
  candidate_text_size: 20    # 候选字；也用于符号面板的分类标签
  comment_text_size: 12
  candidate_view_height: 34
  preview_text_size: 36
  preview_height: 64
  round_corner: 9
  enter_labels:
    go: 前往
    done: 完成
    next: 下一项
    pre: 上一项
    search: 搜索
    send: 发送
    default: 换行

# 输入中不显示候选栏上方的输入码行（同文没有隐藏它的选项，设为全透明）
preedit:
  alpha: 0

# 候选栏空闲时的按钮：左侧「设置」；右侧从右往左依次为收起键盘、剪贴板、表情、光标右移、光标左移
# （长按光标键到行尾、行首）。第一个按钮固定在最右端、输入中也显示，其余按钮从右往左排列。
tool_bar:
  button_font: {FONT}
  primary_button:
    foreground:
      style: "ic@cog_outline"
    action: Settings
    long_press_action: Menu
  buttons:
    - foreground:
        style: "ic@keyboard_close"
      action: Hide
    - foreground:
        style: "ic@clipboard"
      action: clipboard_window
    - foreground:
        style: "ic@emoticon"
      action: zrm_emoji
    - foreground:
        style: "ic@chevron_right"
      action: Right
      long_press_action: End
    - foreground:
        style: "ic@chevron_left"
      action: Left
      long_press_action: Home

preset_color_schemes:
"""

LIQUID = r"""
# 符号面板（也是表情、剪贴板面板）：上方为分类标签，底部为返回、空格、退格、回车
liquid_keyboard:
  single_width: 39           # 加上两侧各 2 的间距为 43：宽 393dp 的屏幕每行 9 个，基本占满
  key_height: 44             # 同文不使用此值：符号格高度由字号决定
  margin_x: 2
  fixed_key_bar:
    position: bottom
    keys: [zrm_liquid_exit, zrm_liquid_space, zrm_liquid_backspace, zrm_liquid_return]
  keyboards: [history, zrm_cn, zrm_ascii, zrm_math, zrm_unit, zrm_list, zrm_shape, emoji, yanwenzi]
  history:
    name: 常用
    type: HISTORY
  zrm_cn:
    name: 中文
    type: SINGLE
    keys: ["，", "。", "、", "？", "！", "：", "；", "“", "”", "‘", "’", "（", "）", "《", "》", "〈", "〉", "【", "】", "「", "」", "『", "』", "〔", "〕", "……", "——", "·", "～", "￥"]
  zrm_ascii:
    name: 英文
    type: SINGLE
    keys: [',', '.', '?', '!', ':', ';', '''', '"', '(', ')', '[', ']', '{', '}', '<', '>', '@', '#', '$', '%', '&', '*', '+', '-', '=', '/', '\', '|', '_', '~', '^', '`']
  zrm_math:
    name: 数学
    type: SINGLE
    keys: "+−×÷=≠≈±<>≤≥%‰√∞π°′″∑∏∫∠⊥∥∈∉∩∪⊂⊃∴∵∀∃¬∧∨αβγδθλμσφω"
  zrm_unit:
    name: 单位
    type: SINGLE
    keys: "￥$€£¥¢₩₽₹℃℉㎡㎥㎜㎝㎞㎎㎏㏄㎖¹²³⁴ⁿ₁₂₃½⅓¼¾№℡™©®"
  zrm_list:
    name: 序号
    type: SINGLE
    keys: "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳⑴⑵⑶⑷⑸⑹⑺⑻⑼⑽⒈⒉⒊⒋⒌⒍⒎⒏⒐⒑㈠㈡㈢㈣㈤㈥㈦㈧㈨㈩ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ"
  zrm_shape:
    name: 图形
    type: SINGLE
    keys: "→←↑↓↔↕⇒⇐⇔↗↘↙↖★☆●○◎◆◇■□▲△▼▽※§¶†‡✓✗✔✘♠♥♦♣♪♫☀☁☂☎✉✂☑☒♀♂"
  emoji:
    name: 表情
  yanwenzi:
    name: 颜文字

"""

KEYS = """
preset_keys:
  # 符号面板底部的按键：字号与符号相同（同文不能单独设置），用单个符号作标签以显得较小。
  # 按键宽度随标签：两侧各加一个全角空格 U+3000，使按键加宽且宽度相近（只差符号本身的宽度）。
  # ⌨（U+2328）后加 U+FE0E，要求显示为文字符号而不是彩色表情
  zrm_liquid_exit: {label: "\\u3000\\u2328\\uFE0E\\u3000", send: FUNCTION, command: liquid_keyboard, option: "-1"}   # 返回键盘
  zrm_liquid_space: {label: "\\u3000\\u2423\\u3000", repeatable: false, functional: false, send: space}             # ␣
  zrm_liquid_backspace: {label: "\\u3000\\u232B\\u3000", repeatable: true, send: BackSpace}                         # ⌫
  zrm_liquid_return: {label: "\\u3000\\u23CE\\u3000", send: Return}                                                 # ⏎
  zrm_shift: {label: "⇧", send: Shift_L, shift_lock: click}      # 中文键盘：单击锁定大写，再按解除
  zrm_shift_en: {label: "⇧", send: Shift_L, shift_lock: long}    # 英文键盘：单击只大写下一个字母，长按锁定
  zrm_backspace: {label: "⌫", repeatable: true, send: BackSpace}
  zrm_space_zh: {label: 自然码, repeatable: false, functional: false, send: space}
  zrm_space_en: {label: English, repeatable: false, functional: false, send: space}
  zrm_space_num: {label: 空格, repeatable: false, functional: false, send: space}
  zrm_return_raw: {label: 回车, send: Return}
  # 中文键盘长按的编辑功能（同文自带的同名功能为繁体标签）
  zrm_select_all: {label: 全选, send: Control+a}
  zrm_cut: {label: 剪切, send: Control+x}
  zrm_copy: {label: 复制, send: Control+c}
  zrm_paste: {label: 粘贴, send: Control+v}
  # 字母键第一行的长按数字：text 动作不带 Shift，标签固定
""" + "".join(f'  zrm_digit_{d}: {{label: "{d}", text: "{d}"}}\n' for d in "1234567890") + """
  # 切换方案（zrm ↔ zrm_en），同时把配色切换为对应的中文或英文配色（候选栏颜色不同）
  zrm_to_en: {label: 中, text: "{Control+Shift+F12}{zrm_color_en}"}
  zrm_to_zh: {label: 英, text: "{Control+Shift+F12}{zrm_color_zh}"}
  zrm_color_en: {send: FUNCTION, command: set_color_scheme, option: zrm_en}
  zrm_color_zh: {send: FUNCTION, command: set_color_scheme, option: default}
  zrm_trad: {toggle: traditionalization, send: SWITCH_CHARSET, states: [ 简, 繁 ], sticky: true}   # 显示当前状态，单击切换
  # sticky：每次单击切换按键的激活颜色（繁、字母时为橙色）；同文只记录点击次数，不读取选项本身
  zrm_en_raw: {toggle: en_raw, send: SWITCH_CHARSET, states: [ 单词, 字母 ], sticky: true}
  zrm_number: {label: "123", send: Eisu_toggle, select: zrm_number}
  # 符号面板：option 为要打开的分类名称
  zrm_symbols: {label: 符, send: FUNCTION, command: liquid_keyboard, option: 中文}
  zrm_symbols_ascii: {label: 符, send: FUNCTION, command: liquid_keyboard, option: 英文}
  zrm_emoji: {label: 表情, send: FUNCTION, command: liquid_keyboard, option: 表情}
  # 输入中途按键时先上屏：中文上屏首选，英文上屏原始字母
  # 123 上屏后切换到数字键盘（text 序列中切换键盘是安全的）
  zrm_number_zh: {label: "123", text: "{space}{zrm_number}"}
  zrm_number_en: {label: "123", text: "{Return}{zrm_number}"}
  # 符、表情只上屏，再按一次才打开面板：同文 3.3.13 在后台线程执行 text 序列中的各项，
  # 在其中打开符号面板会崩溃（CalledFromWrongThreadException）
  zrm_symbols_zh: {label: 符, send: space}
  zrm_symbols_en: {label: 符, send: Return}
  zrm_emoji_zh: {label: 表情, send: space}
  zrm_emoji_en: {label: 表情, send: Return}
  zrm_to_en_zh: {label: 中, text: "{space}{zrm_to_en}"}
  zrm_to_zh_en: {label: 英, text: "{Return}{zrm_to_zh}"}

# 键盘：zrm 中文，zrm_en 英文，zrm_number 数字（符号在符号面板 liquid_keyboard 中）
preset_keyboards:
  number:                       # 应用请求数字输入时使用
    import_preset: zrm_number
"""


def main():
    out = HEADER.replace("preset_color_schemes:\n", LIQUID.lstrip("\n") + "preset_color_schemes:\n")
    out += scheme("default", "自然码／浅色", "dark_scheme", "zrm_dark", LIGHT)
    out += "\n"
    out += scheme("zrm_dark", "自然码／深色", "light_scheme", "default", DARK)
    out += "\n"
    # 英文配色：只有候选栏换成蓝色，由 中/英 键切换（见 KEYS 中的 zrm_color_*）
    out += scheme("zrm_en", "自然码／浅色（英文）", "dark_scheme", "zrm_en_dark", with_overrides(LIGHT, EN_LIGHT))
    out += "\n"
    out += scheme("zrm_en_dark", "自然码／深色（英文）", "light_scheme", "zrm_en", with_overrides(DARK, EN_DARK))
    out += KEYS
    out += main_keyboard("zrm", "自然码双拼", "zh", "uppercase", "\\", "、", "zrm_to_en", "/英",
                         "zrm_trad", "，", "。", "zrm_number", "zrm_symbols",
                         "zrm_number_zh", "zrm_symbols_zh", "zrm_shift", "zrm_space_zh", "zrm_emoji_zh",
                         "zrm_to_en_zh")
    out += main_keyboard("zrm_en", "英文", "en", "none", "'", None, "zrm_to_zh", "中/",
                         "zrm_en_raw", ",", ".", "zrm_number", "zrm_symbols_ascii",
                         "zrm_number_en", "zrm_symbols_en", "zrm_shift_en", "zrm_space_en", "zrm_emoji_en",
                         "zrm_to_zh_en")
    out += number_keyboard()
    out = out.replace("@@GEO@@", GEO)
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "zrm.trime.yaml"
    output.write_text(out, encoding="utf-8", newline="\n")


main()

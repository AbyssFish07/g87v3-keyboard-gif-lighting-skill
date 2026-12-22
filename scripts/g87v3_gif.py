#!/usr/bin/env python3
"""Render per-key LED GIFs for the MCHOSE G87 V3 only.

Usage:
  python3 g87v3_gif.py animation.json output.gif
  python3 g87v3_gif.py --verify output.gif
  python3 g87v3_gif.py --list-keys

Requires Python 3 and Pillow. The bundled keymap is intentionally not
interchangeable with other keyboard models.
"""

import argparse
import bisect
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError as exc:
    raise SystemExit("缺少 Pillow，请先安装：python3 -m pip install Pillow") from exc

SKILL_DIR = Path(__file__).resolve().parents[1]
KEYMAP_PATH = SKILL_DIR / "assets" / "g87v3-keymap.json"
MAX_GIF_BYTES = 15 * 1024 * 1024
ROW_GROUPS = ["f-row", "number-row", "q-row", "home-row", "z-row", "bottom-row"]
SYMBOL_ALIASES = {
    "`": "Backquote", "-": "Minus", "=": "Equal", "[": "LBracket",
    "]": "RBracket", "\\": "Backslash", ";": "Semicolon", "'": "Quote",
    ",": "Comma", ".": "Period", "/": "Slash",
}


def parse_color(value):
    if not isinstance(value, str):
        raise ValueError(f"颜色必须是 #RGB 或 #RRGGBB 字符串，收到：{value!r}")
    text = value.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(ch * 2 for ch in text)
    if len(text) != 6:
        raise ValueError(f"无效颜色：{value!r}")
    try:
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError as exc:
        raise ValueError(f"无效颜色：{value!r}") from exc


class G87V3Keymap:
    def __init__(self, path=KEYMAP_PATH):
        self.data = json.loads(Path(path).read_text(encoding="utf-8"))
        if self.data.get("model") != "MCHOSE G87 V3":
            raise ValueError("键位图型号不是 MCHOSE G87 V3，已停止渲染")
        self.width = self.data["canvas"]["width"]
        self.height = self.data["canvas"]["height"]
        if (self.width, self.height) != (639, 240):
            raise ValueError("G87 V3 模板画布必须为 639×240")
        self.keys = self.data["keys"]
        if len(self.keys) != 87:
            raise ValueError("G87 V3 键位图必须恰好包含 87 个按键")
        self.by_id = {key["id"]: index for index, key in enumerate(self.keys)}
        self.by_label = {key["label"]: index for index, key in enumerate(self.keys)}
        self.by_label.update({alias: self.by_label[label] for alias, label in SYMBOL_ALIASES.items()})
        self.lookup = dict(self.by_id)
        self.lookup.update(self.by_label)
        self.lookup_lower = {name.lower(): index for name, index in self.lookup.items()}

    def expand(self, selector):
        if not isinstance(selector, str) or not selector.strip():
            raise ValueError(f"按键或分组名称无效：{selector!r}")
        name = selector.strip()
        if name == "all":
            return list(range(87))
        if name in ROW_GROUPS:
            row = ROW_GROUPS.index(name)
            return [i for i, key in enumerate(self.keys) if key["row"] == row]
        if name.startswith("row") and name[3:].isdigit():
            row = int(name[3:])
            if not 0 <= row <= 5:
                raise ValueError(f"行号超出范围：{name}")
            return [i for i, key in enumerate(self.keys) if key["row"] == row]
        if name == "arrows":
            return [self.by_label[label] for label in ("Up", "Left", "Down", "Right")]
        if name == "nav":
            labels = ("PrtScr", "Scroll", "Pause", "Insert", "Home", "PgUp", "Delete", "End", "PgDn")
            return [self.by_label[label] for label in labels]
        if name in self.lookup:
            return [self.lookup[name]]
        if name.lower() in self.lookup_lower:
            return [self.lookup_lower[name.lower()]]
        raise ValueError(f"未知按键或分组：{name!r}；可用 --list-keys 查看键位")

    def expand_many(self, selectors):
        if isinstance(selectors, str):
            selectors = [selectors]
        if not isinstance(selectors, list) or not selectors:
            raise ValueError("keys 或 groups 必须是非空字符串或数组")
        result = []
        seen = set()
        for selector in selectors:
            for index in self.expand(selector):
                if index not in seen:
                    seen.add(index)
                    result.append(index)
        return result

    def render_frame(self, frame_spec, default_color, canvas_background):
        base = parse_color(frame_spec.get("base", default_color))
        image = Image.new("RGB", (self.width, self.height), canvas_background)
        for key in self.keys:
            x0, y0, x1, y1 = key["rect"]
            image.paste(base, (x0, y0, x1, y1))
        for paint in frame_spec.get("paint", []):
            if not isinstance(paint, dict):
                raise ValueError("paint 的每一项都必须是对象")
            selectors = []
            if "keys" in paint:
                selectors.extend(paint["keys"] if isinstance(paint["keys"], list) else [paint["keys"]])
            if "groups" in paint:
                selectors.extend(paint["groups"] if isinstance(paint["groups"], list) else [paint["groups"]])
            if not selectors:
                raise ValueError("paint 项必须包含 keys 或 groups")
            if "color" not in paint:
                raise ValueError("paint 项必须包含 color")
            color = parse_color(paint["color"])
            for index in self.expand_many(selectors):
                x0, y0, x1, y1 = self.keys[index]["rect"]
                image.paste(color, (x0, y0, x1, y1))
        return image

    def list_keys(self):
        for row in range(6):
            row_keys = [key for key in self.keys if key["row"] == row]
            print(f"第 {row} 行 / {ROW_GROUPS[row]}（{len(row_keys)} 键）")
            for key in row_keys:
                print(f"  {key['id']:5s}  {key['label']:10s}  rect={key['rect']}")


def load_spec(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or not isinstance(spec.get("frames"), list) or not spec["frames"]:
        raise ValueError("规格文件必须包含非空 frames 数组")
    if len(spec["frames"]) > 600:
        raise ValueError("单个灯效最多 600 帧，请减少帧数或延长单帧时长")
    return spec


def save_animation(keymap, frames, durations, output):
    if len(frames) != len(durations) or not frames:
        raise ValueError("帧与时长数量不一致")
    if any(not isinstance(value, int) or value < 20 for value in durations):
        raise ValueError("每帧 duration_ms 必须是大于或等于 20 的整数")
    for index, frame in enumerate(frames):
        if frame.size != (639, 240):
            raise ValueError(f"第 {index + 1} 帧尺寸错误")
        if frame.getcolors(maxcolors=256) is None:
            raise ValueError(f"第 {index + 1} 帧超过 GIF 单帧 256 色上限")

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    palettes = [
        frame.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for frame in frames
    ]
    palettes[0].save(
        output, save_all=True, append_images=palettes[1:], duration=durations,
        loop=0, optimize=True, disposal=1,
    )
    verify_against_source(output, frames, durations)
    size = output.stat().st_size
    if size > MAX_GIF_BYTES:
        output.unlink(missing_ok=True)
        raise ValueError("GIF 超过 15 MiB，已停止交付；请减少帧数、缩短时长或减少颜色变化")
    check = Image.open(output)
    print(
        f"已生成并校验：{output}\n"
        f"型号：MCHOSE G87 V3；画布：639×240；源帧数：{len(frames)}；"
        f"GIF 状态数：{check.n_frames}；总时长：{sum(durations) / 1000:g} 秒；"
        f"大小：{size / 1024:.1f} KiB；循环：是"
    )


def verify_against_source(output, frames, durations):
    check = Image.open(output)
    expected_total = sum(durations)
    cumulative = []
    total = 0
    for value in durations:
        total += value
        cumulative.append(total)
    actual_total = 0
    for index in range(check.n_frames):
        check.seek(index)
        start = actual_total
        source_index = bisect.bisect_right(cumulative, start)
        if source_index >= len(frames):
            raise ValueError("GIF 时间轴超出源动画")
        if ImageChops.difference(check.convert("RGB"), frames[source_index]).getbbox() is not None:
            raise ValueError(f"GIF 第 {index + 1} 个画面与源动画不一致")
        actual_total += check.info.get("duration", 0)
    if actual_total != expected_total:
        raise ValueError(f"GIF 总时长不一致：期望 {expected_total} ms，实际 {actual_total} ms")
    if check.info.get("loop") != 0:
        raise ValueError("GIF 未设置为无限循环")


def render_spec(spec_path, output):
    keymap = G87V3Keymap()
    spec = load_spec(spec_path)
    default_color = spec.get("default_color", "#000000")
    parse_color(default_color)
    canvas_background = parse_color(spec.get("background", keymap.data["canvas"]["background"]))
    frames = []
    durations = []
    for index, frame_spec in enumerate(spec["frames"]):
        if not isinstance(frame_spec, dict):
            raise ValueError(f"第 {index + 1} 帧必须是对象")
        duration = frame_spec.get("duration_ms")
        if not isinstance(duration, int):
            raise ValueError(f"第 {index + 1} 帧缺少整数 duration_ms")
        frames.append(keymap.render_frame(frame_spec, default_color, canvas_background))
        durations.append(duration)
    save_animation(keymap, frames, durations, output)


def verify_gif(path):
    check = Image.open(path)
    if check.format != "GIF":
        raise ValueError("目标文件不是 GIF")
    if check.size != (639, 240):
        raise ValueError(f"尺寸必须为 639×240，实际为 {check.size}")
    durations = []
    for index in range(check.n_frames):
        check.seek(index)
        durations.append(check.info.get("duration", 0))
    if any(value <= 0 for value in durations):
        raise ValueError("存在未设置时长的画面")
    if check.info.get("loop") != 0:
        raise ValueError("GIF 未设置为无限循环")
    size = Path(path).stat().st_size
    if size > MAX_GIF_BYTES:
        raise ValueError("GIF 超过 15 MiB")
    print(
        f"校验通过：{path}\n尺寸 639×240；状态数 {check.n_frames}；"
        f"总时长 {sum(durations) / 1000:g} 秒；大小 {size / 1024:.1f} KiB；无限循环"
    )


def main():
    parser = argparse.ArgumentParser(description="迈从 G87 V3 逐键 GIF 灯效生成器")
    parser.add_argument("spec", nargs="?", help="动画 JSON 规格文件")
    parser.add_argument("output", nargs="?", help="输出 GIF 路径")
    parser.add_argument("--verify", metavar="GIF", help="校验已有 GIF 的尺寸、时长、循环和大小")
    parser.add_argument("--list-keys", action="store_true", help="列出 87 个键位及可用名称")
    args = parser.parse_args()
    try:
        if args.list_keys:
            G87V3Keymap().list_keys()
            return
        if args.verify:
            verify_gif(args.verify)
            return
        if not args.spec or not args.output:
            parser.error("渲染时需要同时提供 spec 和 output")
        render_spec(args.spec, args.output)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f"错误：{exc}") from exc


if __name__ == "__main__":
    main()

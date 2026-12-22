# g87v3-keyboard-gif-lighting-skill

为迈从 **MCHOSE G87 V3** 设计、生成和校验可导入 M HUB 的逐键 GIF 键盘灯效。

> **适用型号声明**：本项目内置的键位图、模板和渲染脚本仅适用于迈从 MCHOSE G87 V3（639×240 画布、87 键、6 行）。**其他型号并非不能使用本项目的方法和脚本，但需要先获取对应型号的官方模板，重新核对画布与键位并完成适配后再使用。** 即使同为 87 键也可能布局不同，不要直接照搬内置键位图或官方模板。

## 功能

- 按唯一键位 ID、键名、行或分组逐键设置颜色。
- 支持格子填色、像素图案、多帧切换与循环动画。
- 输出适合 M HUB 自定义灯效的无限循环 GIF。
- 自动校验画布尺寸、键名、时间轴、循环设置和 15 MiB 大小上限。
- 内置高亮设计规范，避免暗背景、低闪烁下限导致灯效偏暗。
- 附带 G87 V3 官方 AI/PSD 模板与可运行的动画示例。

## 目录结构

GitHub 仓库根目录：

```text
g87v3-keyboard-gif-lighting-skill
├── README.md
├── SKILL.md
├── assets
│   ├── g87v3-keymap.json
│   ├── g87v3-template.ai
│   ├── g87v3-template.psd
│   └── naiwa.example.json
├── references
│   ├── animation-spec.md
│   └── g87v3-layout.md
└── scripts
    └── g87v3_gif.py
```

如果从压缩包上传，请把 `source/` **里面的内容**放到仓库根目录，不要把外层 `source/` 一起保留。GitHub 网页不会自动解压 ZIP，不建议直接上传压缩包本体。

## 环境要求

- 使用方式：在各家 AI 的“云电脑”模式即可，本地电脑非必须。
- Python 3
- Pillow

```bash
python3 -m pip install pillow
```

## 快速开始

在仓库根目录执行：

```bash
# 渲染示例「奶蛙」GIF
python3 scripts/g87v3_gif.py assets/naiwa.example.json out/奶蛙.gif

# 校验生成的 GIF
python3 scripts/g87v3_gif.py --verify out/奶蛙.gif

# 查看 87 个键位及可用名称
python3 scripts/g87v3_gif.py --list-keys
```

## 动画规格示例

```json
{
  "name": "示例",
  "default_color": "#FFD22D",
  "background": "#FFFFFF",
  "frames": [
    {
      "duration_ms": 500,
      "paint": [
        {"keys": ["Q", "W", "E"], "color": "#00E65F"},
        {"groups": ["arrows"], "color": "#FFFFFF"}
      ]
    },
    {
      "duration_ms": 500,
      "paint": [
        {"keys": ["Q", "W", "E"], "color": "#000000"}
      ]
    }
  ]
}
```

- `default_color`：所有帧的默认键色。
- `base`：覆盖当前帧的默认键色。
- `background`：键位之外的背景颜色。
- `duration_ms`：当前画面的持续时间（毫秒）。
- `paint`：按顺序覆盖颜色，后面的项覆盖前面的项。
- `keys`：键名、键位 ID 或数组；`groups`：分组名或数组。

键位名称、坐标和分组详见 [`references/g87v3-layout.md`](references/g87v3-layout.md)，JSON 字段与高亮规范详见 [`references/animation-spec.md`](references/animation-spec.md)。

## 高亮规范

除非用户明确要求暗色效果：

- 主色至少一个 RGB 通道接近 230–255。
- 背景键保留可见的主题色，不使用大面积近黑底色。
- 主图案的呼吸或闪烁亮度下限建议不低于最大亮度的约 70%。
- 黑色只用于少量图案镂空、眨眼或必要对比。
- 避免用暗棕、暗红承担大面积主图案，可替换为暖橙、亮红。
- 检查实际 GIF 抽帧，而不是只看带黑底辉光的预览。

## 导入 M HUB

1. 在电脑上打开 M HUB，进入键盘的灯光设置。
2. 选择 **GIF 灯效 → 自定义**，上传生成的 `.gif` 文件。
3. 教程建议使用有线模式以获得更稳定的体验；GIF 名称建议不超过 5 个字、文件建议不超过 15 MB，具体限制以当前 M HUB 版本提示为准。

本项目只生成 GIF 文件，不直接连接或控制键盘；实际亮度和颜色以键盘及 M HUB 的显示为准。

## 许可与声明

- 官方 AI/PSD 模板及 MCHOSE、G87 V3 等相关名称和素材的权利归其原权利人所有，本项目与迈从官方无关。
- 代码原则上可供个人学习和灯效创作使用；公开仓库前请确认官方模板的再分发范围，如无明确授权可考虑不公开模板文件。
- 内置键位图仅适用于迈从 MCHOSE G87 V3；其他型号需先获取对应型号的官方模板，重新核对画布与键位并完成适配后再使用，不要直接套用内置键位数据或模板。
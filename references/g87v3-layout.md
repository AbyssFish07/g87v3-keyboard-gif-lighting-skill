# G87 V3 键位与模板

## 硬性参数

- 仅适用于 **迈从 MCHOSE G87 V3**。
- 官方模板画布：**639×240**，共 **87 个按键、6 行**。
- 模板外背景为白色；按键纯黑通常表示灯灭。不要为了好看删除或移动键位。
- `assets/g87v3-template.psd` 和 `assets/g87v3-template.ai` 是原始模板；`assets/g87v3-keymap.json` 是从模板提取的逐键矩形，供渲染脚本使用。
- 其他型号不得直接沿用此键位图。先取得对应型号的官方模板，再重新提取每个键的矩形和中心点。

## 行与键名

`id` 采用 `r行号c列号`，行列均从 0 开始。脚本同时接受下表中的键名。

| 行 | 分组名 | 数量 | 键名（从左到右） |
|---|---|---:|---|
| 0 | `f-row` / `row0` | 16 | Esc, F1–F12, PrtScr, Scroll, Pause |
| 1 | `number-row` / `row1` | 17 | Backquote, 1–0, Minus, Equal, Backspace, Insert, Home, PgUp |
| 2 | `q-row` / `row2` | 17 | Tab, Q–P, LBracket, RBracket, Backslash, Delete, End, PgDn |
| 3 | `home-row` / `row3` | 13 | CapsLock, A–L, Semicolon, Quote, Enter |
| 4 | `z-row` / `row4` | 13 | LShift, Z–M, Comma, Period, Slash, RShift, Up |
| 5 | `bottom-row` / `row5` | 11 | LCtrl, Win, LAlt, Space, RAlt, Fn, Menu, RCtrl, Left, Down, Right |

脚本还接受常用符号作为别名：`` ` ``、`-`、`=`、`[`、`]`、`\`、`;`、`'`、`,`、`.`、`/`。

特殊分组：`all` 表示全部 87 键，`arrows` 表示四个方向键，`nav` 表示右侧九颗功能/导航键。

## 坐标约定

每个键在 keymap 中包含：

- `rect`：`[左, 上, 右, 下]`，右下坐标不包含在填充范围内。
- `center`：键帽中心点，供视频采样或像素画定位。
- `row`、`col`：稳定的逻辑位置。

宽键（如 Space、Enter、Backspace）也是一个灯效单元，必须整体填色，不要把一个宽键拆成多个虚拟灯珠。

## M HUB 注意事项

根据随附教程的客户端提示：GIF 建议不超过 15 MB，名称最多 5 个字，自定义上传数量以客户端实际限制为准。教程建议用有线模式体验 GIF 灯效；2.4G 模式下灯光可能偶尔不稳定。不同客户端版本的限制可能变化，以当前 M HUB 弹窗为准。

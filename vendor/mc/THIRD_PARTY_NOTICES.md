# Third-Party Notices

本项目（**erDuo-MotionCraft / MotionCraft Templates**）以 **MIT License** 开源（Copyright © 2026 耳朵Kerber）。部分算法思路、缓动公式、转场、质感与光效设计参考或借鉴自下列开源项目，涉及项目均采用宽松开源许可（**MIT License** 或 **Apache License 2.0**）；其中混合授权的上游仓库（`lemo-opuscar`）**仅借鉴其 MIT 许可的代码思路与 `style.json` 元数据**，绝不包含任何 CC BY-NC 4.0 文档、提示词或未授权素材。

各上游项目的完整许可原文已随仓库保存于 [`LICENSES/`](./LICENSES/) 目录中。

---

## 1. huashu-art-motion

- Repository: https://github.com/alchaincyf/huashu-art-motion
- License: **MIT License**（全文见 [LICENSES/MIT-huashu-art-motion.txt](./LICENSES/MIT-huashu-art-motion.txt)）
- Copyright: `Copyright (c) 2026 alchaincyf (花叔 · 花生)`
- 涉及模块（已按本项目纯 Canvas2D 确定性契约重新实现/改写）：
  - 缓动、弹簧、步进与时间函数思路（`sdk/core/easing.js`，参考 `lib/motion.js`）
  - 相机运镜与对数缩放模型（`sdk/templates/camera.js`，参考 `lib/camera.js` 与镜头语言概念）
  - 文字动效入场、打字机、荧光笔与等宽数字（`sdk/templates/typography.js`，参考 `lib/typo.js`）
  - 多款转场效果算法思路（`sdk/templates/transitions.js`，参考 `transitions.js`）
  - 镜头光晕、泛光、胶片层与 VHS 后期思路（`sdk/templates/lighting.js`，参考 `lib/post.js` 与 `lib/finish.js`）
  - 拼贴纸片与毛玻璃光扫动效思路（`sdk/templates/motion.js`，参考 `lib/collage.js` 与 `lib/ui.js`）

---

## 2. vibe-knowledge-film

- Repository: https://github.com/HeyChengC/vibe-knowledge-film
- License: **MIT License**（全文见 [LICENSES/MIT-vibe-knowledge-film.txt](./LICENSES/MIT-vibe-knowledge-film.txt)）
- Copyright: `Copyright (c) 2026`
- 涉及模块（**仅参考其 MIT 许可的引擎代码思路，不含任何参考短片的片名、字幕或画面设计**）：
  - 鎏金暗场光池与失焦浮尘颗粒算法思路（`sdk/templates/lighting.js`、`sdk/templates/motion.js`，参考 `engine/vk.js`）
  - 彗星光轨与双色光点渲染思路（`sdk/templates/motion.js`，参考 `engine/vk.js`）
  - 鎏金渐显片名卡与双语高光字幕标记 `{词}` / `{!词}` 语法（`sdk/templates/typography.js`，参考 `engine/vk-kit.js`）

---

## 3. AI 表演与提示词方法论参考

以下 MIT 开源项目为本项目 Prompt 配方卡的结构化字段与镜头叙事方法提供了灵感参考（未拷贝源码或提示词原文）：

- **generative-media-skills** (`performance-direction`) — MIT License, https://github.com/calesthio/generative-media-skills
- **act-skill** (`direct-ai-actor-performance`) — MIT License, https://github.com/yuyolin/act-skill
- **facial-expression-prompting** — MIT License, https://github.com/zhouwei713/facial-expression-prompting
- **creator-generalist** (`animate-characters`, `rig-characters`) — MIT License, https://github.com/codepawl/creator-generalist

---

## 4. mg-styles-15

- Repository: https://github.com/Vincentwei1021/mg-styles-15
- License: **MIT License**（全文见 [LICENSES/MIT-mg-styles-15.txt](./LICENSES/MIT-mg-styles-15.txt)）
- Copyright: `Copyright (c) 2026 Vincentwei1021`
- 涉及模块（已用本项目 Canvas2D 契约重新实现/改写）：
  - 综艺花字爆炸框、逐字弹跳与 Ken Burns 卡点微推（`typo.hanazi-burst`, `typo.hanazi-char-bounce`, `cam.kenburns-punch`, `prompt.style.variety-hanazi`）
  - 逐帧线条沸腾、液态融球、多边形形变、包豪斯几何、等轴 2.5D 方块阵列（`motion.line-boil`, `motion.liquid-blobs`, `motion.shape-morph`, `motion.bauhaus-shapes`, `motion.isometric-build`）
  - 撕纸毛边、Bayer 像素消融、液态波浪转场（`trans.paper-tear`, `trans.pixel-dissolve`, `trans.liquid-wipe`）
  - 复古落日网格与极光磨砂玻璃光效（`light.synthwave-sun-grid`, `light.aurora-glass`）
  - 纸纹质感与风格 Prompt 配方（`tex.paper-grain`, `prompt.style.flat-vector`, `prompt.style.cel-line-boil`, `prompt.style.isometric-25d`, `prompt.style.paper-collage`, `prompt.style.synthwave`）

---

## 5. anidoodle（概念启发 · 独立重写）

- Repository: https://github.com/alexgreensh/anidoodle
- License: **Apache License 2.0**（全文见 [LICENSES/Apache-2.0.txt](./LICENSES/Apache-2.0.txt)）
- Copyright: `Copyright 2026 Alex Greenshpun`
- NOTICE 保留声明：
  - This product includes software developed as an original work by Alex Greenshpun, licensed under the Apache License, Version 2.0.
  - 本项目**未包含** anidoodle 的 TypeScript / Three.js 源码、可选声音包（VCSL / OpenAIR）或任何音频/图片二进制资产。
- **独立重写说明**：下列条目在模板元数据中已标注为 `source.type: "inspired"`（**概念启发 · 独立重写**）。所有代码与 Prompt 均由 **耳朵Kerber** 以零依赖原生 Canvas2D JS 从零独立编写（采用通用图形学技法如 AM 半调网点、Bayer 矩阵、线条抖动与排线），并非 Apache-2.0 衍生代码；此处仍礼貌保留完整 Apache-2.0 文本与 `NOTICE` 致谢：
  - 手写笔锋花字（`typo.hand-lettering`）
  - 线条沸腾、三阶段铅笔构线→描边→排线、蜡笔涂抹、多边形重采样形变（`motion.line-boil`, `motion.pencil-draw-on`, `motion.scribble-fill`, `motion.shape-morph`）
  - 撕纸毛边与半调网点扩散转场（`trans.paper-tear`, `trans.halftone-dissolve`）
  - 纸纹、AM 半调网点、彩铅排线、针管笔点画、水彩洇边质感（`tex.paper-grain`, `tex.halftone`, `tex.pencil-hatch`, `tex.stipple`, `tex.watercolor-bleed`）
  - 4 套风格 Prompt 配方（`prompt.style.coloured-pencil`, `prompt.style.scratchboard`, `prompt.style.embroidery`, `prompt.style.paper-craft`）

---

## 6. lemo-opuscar（仅 MIT 代码概念启发 · 严格隔离非商用文档）

- Upstream Credit: **Lemo-Opuscar by Lemomo (LemoLab)** — https://github.com/lemomo-ai/lemo-opuscar
- License（**混合授权，已严格隔离**）：
  - 代码 / 数据 / `core` / `tools` / demo 代码：**MIT License**（全文见 [LICENSES/MIT-lemo-opuscar.txt](./LICENSES/MIT-lemo-opuscar.txt)）
  - Copyright: `Copyright (c) 2026 SecondFirst Pty Ltd, trading as LemoLab (created by Lemomo)`
  - 上游仓库内所有 `*.md` 文档（`STYLE.md`、`DEMO.md`、`SKILL.md`）与 `styles/*/demo/prompts/` 为 CC BY-NC 4.0（非商用）。
- **严格合规声明**：
  - 本仓库**已移除任何上游风格全量对照表**，仅保留本项目实际独立实现的条目；所有相关条目在元数据中均标注为 `source.type: "inspired"`（**概念启发 · 独立重写**）。
  - **未包含、未复制、未近似改写任何 CC BY-NC 4.0 的 Markdown 文档或提示词文字**；
  - **未包含**任何第三方角色（如 Clawd）、未授权配音音轨、演示视频/海报截图、第三方产品界面、品牌标识或商标。
  - 代码概念启发（Canvas2D 独立重写）：`typo.silent-intertitle`, `typo.spy-title`, `trans.text-flash-cuts`, `trans.pixel-dissolve`, `light.neon-tube-glow`, `cam.tilt-shift-mini`, `tex.risograph`, `tex.one-bit-dither`, `tex.crt-phosphor`, `tex.watercolor-bleed`, `motion.bauhaus-shapes`
  - 独立撰写配方与原创 Canvas2D 风格示意图：`prompt.style.ink-wash`, `prompt.style.risograph`, `prompt.style.silent-film`, `prompt.style.tilt-shift-miniature`, `prompt.style.neon-street`

---

本仓库核心源码不包含上述任何上游项目的二进制字体、音频、视频或图片资产；预览画廊全部使用零依赖系统字体栈与程序化矢量演示底图。

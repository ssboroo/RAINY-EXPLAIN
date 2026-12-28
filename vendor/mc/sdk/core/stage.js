/**
 * MotionCraft Core — Aspect presets, responsive layout scaling, and font stacks.
 */

export const ASPECT_PRESETS = {
  '16:9': { width: 1920, height: 1080, label: '16:9 横屏 (1920×1080)' },
  '9:16': { width: 1080, height: 1920, label: '9:16 竖屏 (1080×1920)' },
  '1:1':  { width: 1080, height: 1080, label: '1:1 方屏 (1080×1080)' },
};

export const FONT_STACKS = {
  sans: '"Microsoft YaHei", "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Helvetica Neue", Arial, sans-serif',
  serif: '"Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", Georgia, "Times New Roman", serif',
  mono: '"JetBrains Mono", "Cascadia Mono", "SFMono-Regular", Consolas, "Liberation Mono", "Microsoft YaHei", monospace',
  display: '"Impact", "Microsoft YaHei", "PingFang SC", "Noto Sans SC", "Arial Black", sans-serif',
};

export function resolveStage(aspect = '16:9', customWidth = null, customHeight = null) {
  const preset = ASPECT_PRESETS[aspect] || ASPECT_PRESETS['16:9'];
  const width = customWidth ? Number(customWidth) : preset.width;
  const height = customHeight ? Number(customHeight) : preset.height;
  const minSide = Math.min(width, height);
  const maxSide = Math.max(width, height);
  const diag = Math.hypot(width, height);
  const isPortrait = height > width;
  const isSquare = width === height;
  // Base unit: 1 at 1080p short edge so typography/strokes stay balanced across 16:9, 9:16, 1:1.
  const u = minSide / 1080;
  return {
    aspect,
    width,
    height,
    cx: width / 2,
    cy: height / 2,
    minSide,
    maxSide,
    diag,
    isPortrait,
    isSquare,
    u,
    safeX: width * (isPortrait ? 0.08 : 0.06),
    safeY: height * (isPortrait ? 0.1 : 0.07),
  };
}

export function fontSpec(familyKey = 'sans', sizePx = 48, weight = '800', style = '') {
  const fam = FONT_STACKS[familyKey] || FONT_STACKS.sans;
  const st = style ? `${style} ` : '';
  return `${st}${weight} ${Math.round(sizePx)}px ${fam}`;
}

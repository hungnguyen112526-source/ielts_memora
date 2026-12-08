// Cấu hình Tailwind cho engine làm bài. Chạy tools/tailwind/build.sh sau khi sửa class trong engine/reader/index.html.
const palette = require('./palette');
module.exports = {
  darkMode: 'class',
  content: ['../../engine/reader/index.html'],
  theme: {
    colors: { transparent: 'transparent', current: 'currentColor', ...palette, gray: { 400: palette.slate[400] } },
    boxShadow: {
      sm: '0 1px 2px 0 oklch(var(--c-black) / .05)',
      DEFAULT: '0 1px 3px 0 oklch(var(--c-black) / .1), 0 1px 2px -1px oklch(var(--c-black) / .1)',
      md: '0 4px 6px -1px oklch(var(--c-black) / .1), 0 2px 4px -2px oklch(var(--c-black) / .1)',
      lg: '0 10px 15px -3px oklch(var(--c-black) / .1), 0 4px 6px -4px oklch(var(--c-black) / .1)',
      xl: '0 20px 25px -5px oklch(var(--c-black) / .1), 0 8px 10px -6px oklch(var(--c-black) / .1)',
      '2xl': '0 25px 50px -12px oklch(var(--c-black) / .25)',
      none: 'none',
    },
    ringColor: { DEFAULT: 'currentColor' },
    ringOffsetColor: { DEFAULT: 'oklch(var(--c-white) / 1)' },
    fontFamily: { sans: ['var(--e-font)'] },
    extend: {},
  },
};

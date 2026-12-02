// tailwind.config.cjs
// Utility-only build: retain the existing static dashboard's baseline styles.
module.exports = {
  content: ['./dashboard/index.html', './dashboard/*.mjs'],
  prefix: 'tw-',
  corePlugins: { preflight: false },
  theme: { extend: {} },
  plugins: [],
};

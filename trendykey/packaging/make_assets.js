// Renders the icon set. Needs Playwright and Noto Sans Sinhala:
//   node packaging/make_assets.js
const { chromium } = require("playwright");
const path = require("path");
const out = (f) => path.join(__dirname, "..", "assets", f);

const icon = (size, letter, top, side, ink) => `
<body style="margin:0;background:transparent">
<svg width="${size}" height="${size}" viewBox="0 0 100 100">
  <rect x="7" y="9" width="86" height="86" rx="21" fill="${side}"/>
  <rect x="7" y="5" width="86" height="80" rx="21" fill="${top}"/>
  <text x="50" y="${letter === "A" ? 68 : 58}" text-anchor="middle" fill="${ink}"
    font-family="Noto Sans Sinhala, Noto Sans" font-weight="800" font-size="${letter === "A" ? 64 : 74}">${letter}</text>
</svg></body>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const shot = async (file, size, ...args) => {
    await page.setViewportSize({ width: size, height: size });
    await page.setContent(icon(size, ...args));
    await page.screenshot({ path: out(file), omitBackground: true });
  };
  const maroon = ["#8e1f33", "#5c1020", "#ffc94d"];
  const grey = ["#6b6b72", "#45454b", "#ffffff"];
  await shot("icon.png", 1024, "අ", ...maroon);
  await shot("tray_si.png", 64, "අ", ...maroon);
  await shot("tray_en.png", 64, "A", ...grey);
  await browser.close();
})();

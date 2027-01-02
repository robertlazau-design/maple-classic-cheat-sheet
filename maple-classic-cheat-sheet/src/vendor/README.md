# Vendored libraries

Copied here so the site never loads code from another server. `build.py` copies this folder to `/vendor/`.
`site.js` loads each file only during a season (see `SEASON` in build.py), only when it's needed, and never
for visitors who ask for reduced motion.

| File | Library | Version | License | Source |
|---|---|---|---|---|
| `snowflakes.min.js` | magic-snowflakes (falling snow, CSS transform animations; for Maplemas, not loaded since Jan 2, 2027) | 7.1.0 | MIT (`snowflakes-LICENSE.txt`) | https://github.com/hcodes/snowflakes (npm `dist/snowflakes.min.js`, unchanged) |
| `confetti.min.js` | canvas-confetti (the quest-complete burst and the New Year fireworks) | 1.9.4 | ISC (`confetti-LICENSE.txt`) | https://github.com/catdad/canvas-confetti (npm `dist/confetti.browser.js`, minified with terser) |

To update one: `npm pack <name>@<version>`, copy the file in, keep the license next to it and change the version here.

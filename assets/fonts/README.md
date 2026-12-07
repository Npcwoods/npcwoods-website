# Self-hosted fonts

Latin-only `.woff2` files, first for the homepage plate (do not load Google Fonts on `/`) and now for static landing pages via `scripts/self-host-fonts.py`.

| File | Face | License |
|---|---|---|
| `dm-serif-display-400.woff2` | DM Serif Display 400 (H1 preload) | SIL OFL 1.1 |
| `dm-serif-display-400-italic.woff2` | DM Serif Display italic | SIL OFL 1.1 |
| `dm-sans-400-600.woff2` | DM Sans (variable file; the same one Google serves for every weight, so pages use it for 400–800) | SIL OFL 1.1 |
| `inter-latin-var.woff2` | Inter variable, latin subset (v20, same file Google serves for weights 400–900) | SIL OFL 1.1 |

Copyright 2014–2019 Indian Type Foundry / Google LLC. Keep this notice with the files.
This tree is what the Vercel look plate copies to `/assets/fonts/`.

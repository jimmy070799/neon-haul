# Neon Haul · 霓虹疾行

Night courier. Steel truck. A city that never stops raining.

**Play:** https://jimmy070799.github.io/neon-haul/

Drive an original lantern-faced night hauler through Lumen Bay, a rainy neon city, taking jobs from the dispatcher Relay: deliveries, a race against rival couriers, a drift challenge, a drone chase and a city-wide blackout finale. Five chapters, an ending, then free roam with side jobs.

- Keyboard: WASD / arrows drive · Space handbrake drift · Shift boost · R reset · C camera · Esc pause · M mute
- Touch controls on phones and tablets, portrait or landscape
- Original synthwave score and synthesised effects, with music and sound switches on the title and pause screens
- English and 简体中文 · Graphics High / Low
- Progress saves in your browser

The game is `index.html`. three.js, pmndrs postprocessing, n8ao and Rapier physics load from the jsDelivr CDN. The city is procedural; vehicles, street dressing and landmarks are Blender models in `assets/`, and if one fails to load the game falls back to built-in shapes. Music loads one track at a time, when a scene needs it.

Rebuild the assets:

```bash
Blender -b --factory-startup --python-exit-code 1 -P tools/build_models.py
node tools/music.mjs   # needs ffmpeg
```

![Title](shots/title.png)
![Downtown](shots/g_downtown.png)

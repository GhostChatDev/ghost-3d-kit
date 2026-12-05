---
name: 3d-world-look
description: A short checklist for agents building 3D scenes (three.js, game levels, dioramas) so the result has a clear look and depth, not a flat, plastic one. Use it before and after building any 3D world.
---

# 3D World Look

A 3D scene made from defaults looks flat: grey surfaces, light from everywhere,
one bright green, nothing in the distance. Go through this list before you build
and again before you say you are done.

## 1. Pick an art direction first
- Write one sentence for the look, for example "misty pine valley at sunrise" or "hand-painted paper town".
- Choose it before writing any code. Every later choice (light, colour, fog) must serve it.
- If two ideas fight each other, drop one.

## 2. One light angle
- One main light (sun or moon) at one clear angle, low enough to throw long shadows.
- Give it a warm or cool tint that fits the mood. Pure white light looks like a tech demo.
- Fill light is weak and comes from the sky colour. No second sun.

## 3. Fog and depth
- Add fog or haze so far things fade toward the sky colour.
- Make the fog colour match the horizon, not a random grey.
- Build in layers: something close, something in the middle, something far.

## 4. A limited palette
- Pick 4 to 6 colours and keep to them. One is the accent, used rarely.
- Vary shade inside each colour, not the hue.
- Check nothing is a pure, fully bright primary colour.

## 5. No default flat grey
- Replace every untouched grey or white default material.
- Give surfaces small variation: colour shifts, roughness changes, a little noise or texture.
- Sky, ground and water each get their own colour. None of them is plain grey.

## 6. One reference mood
- Name one reference: a photo, painting or film frame. Not three.
- Compare your screenshot to it for light direction, colour and how far you can see.
- Fix the biggest difference first, then look again.

## Before you call it done
- [ ] You can state the art direction in one sentence.
- [ ] There is one main light, and shadows fall one way.
- [ ] Distant objects fade into fog; you can see near, middle and far.
- [ ] The scene uses a small set of colours, with one accent.
- [ ] No surface is left at the default grey.
- [ ] You opened the scene, took screenshots from at least two camera spots, and compared them to the reference.
- [ ] You say plainly what you did not check (other devices, slow computers, motion).

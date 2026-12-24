<div align="center">

# Better Minecraft Graphics

**Realistic light, water, sky and creatures for Minecraft Java Edition 26.4 and newer. It draws directly with the renderer of the game and needs neither Iris nor Sodium nor a shader pack.**

Free and open source · Only needs Fabric Loader

[![Download](https://img.shields.io/github/v/release/nikolastjepanovic/better-minecraft-graphics?style=for-the-badge&label=download&color=2ea44f)](https://github.com/nikolastjepanovic/better-minecraft-graphics/releases/latest)

[![Downloads](https://img.shields.io/github/downloads/nikolastjepanovic/better-minecraft-graphics/total)](https://github.com/nikolastjepanovic/better-minecraft-graphics/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
![Minecraft](https://img.shields.io/badge/minecraft-26.4%20and%20newer-3C8527)
![Loader](https://img.shields.io/badge/loader-Fabric-DBB69B)

**[Download](https://github.com/nikolastjepanovic/better-minecraft-graphics/releases/latest)** · [What it does](#what-it-does) · [Installation](#how-to-install) · [Requirements](#requirements) · [Limits](#limits) · [Build](#build) · [License](#license)

![Sunset over a lagoon](docs/sunset.jpg)

| Day | Rain |
| --- | --- |
| ![A lagoon in the jungle by day](docs/day.jpg) | ![Rain with drops on the screen](docs/rain.jpg) |

| Cherry grove | Forest | Night |
| --- | --- | --- |
| ![Cherry trees in bloom](docs/cherry.jpg) | ![Trees above the water](docs/trees.jpg) | ![Clouds and stars at night](docs/night.jpg) |

All pictures were taken in the game with version 0.2.0 and `realistic-blocks`.

### Items, before and now

![24 items, each with the picture of the game and the new one](docs/items.jpg)

More than 800 item pictures are new. The ones on the left are from the game and belong to Mojang, they are only shown here to compare.

</div>

## What it does

- **Sun and moon:** soft shadows from blocks and creatures, sun rays, red evenings and a real night
- **Sky:** clouds with volume that also shade the ground, stars and phases of the moon
- **Water:** waves, reflections and depth that swallows the light
- **Rain:** drops that run down the screen like on glass, puddles and rings on the water
- **Lava and magma:** glowing melt under a dark crust instead of a flat picture
- **Blocks:** relief, gloss and metal from the pictures of the resource pack, light that bounces between blocks, dark corners
- **Trees and plants:** leaves that stick out of the block, moved by the wind
- **Nether and End:** a light of their own
- **Speed:** blocks are drawn in few large orders, and light is only counted for what is visible

## How to install

1. Install [Fabric Loader](https://fabricmc.net/use/installer/) for your Minecraft version.
2. Download `better-minecraft-graphics-<version>.jar` and `realistic-blocks.zip` from the releases.
3. Put the jar into the `mods` folder of your Minecraft folder, and the zip into `resourcepacks`, without unpacking it.
4. Remove Iris and Sodium. They replace the same parts of the game, so they cannot run together with this mod.
5. In the game, turn on `realistic-blocks` in Options, Resource Packs. Any other pack in the LabPBR format works too. Without one the light works, but blocks stay flat.

## Requirements

A graphics card that runs Minecraft with Vulkan. The mod was developed and measured on a GeForce RTX 5070 Ti at 2560x1440. Weaker cards have not been tested.

## Limits

- No hardware ray tracing. Reflections show what is on the screen
- Shader packs for Iris or OptiFine do not work with it
- Some pictures, such as paintings and a part of the blocks, creatures and particles, are still the ones of the game

## Build

```
./gradlew build
```

The jar is written to `build/libs`.

This repository holds only code, the textures come with the releases. The shaders of the game belong to Mojang, so they are not in the repository and not in the jar either: `GameShaders.java` takes them from the game of the player while it starts and adds our light to them.

## License

The code: [MIT](LICENSE). Where the photos for the pictures come from: [SOURCES.md](SOURCES.md).

NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.

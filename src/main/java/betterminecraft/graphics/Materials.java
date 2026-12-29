package betterminecraft.graphics;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.regex.Pattern;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.data.AtlasIds;

/** What the blocks are made of. A small picture next to the picture of all blocks: red moves in the wind, green glows, blue is smooth, alpha is metal. */
final class Materials {
    /** So many pixels of the picture of all blocks share one of ours. */
    private static final int CELL = 4;

    private record Rule(Pattern name, int channel, float value) {
        Rule(String name, int channel, double value) {
            this(Pattern.compile(name), channel, (float) value);
        }
    }

    // Later rules win
    private static final Rule[] RULES = {
        new Rule(".*_leaves|vine|cave_vines.*|weeping_vines.*|twisting_vines.*|hanging_roots|pale_hanging_moss.*", 0, 0.25),
        new Rule(".*_leaves_bush", 0, 0.33),
        new Rule("short_grass|fern|dandelion|golden_dandelion|poppy|blue_orchid|allium|azure_bluet|.*_tulip|oxeye_daisy|cornflower|lily_of_the_valley|wither_rose|torchflower.*"
            + "|sweet_berry_bush_stage\\d|(wheat|carrots|potatoes|beetroots)_stage\\d|dead_bush|.*_sapling|seagrass|nether_sprouts|(crimson|warped)_roots|bush|firefly_bush"
            + "|(short|tall)_dry_grass|(open|closed)_eyeblossom|(tall_grass|tall_seagrass|large_fern|sunflower|lilac|rose_bush|peony)_bottom", 0, 0.5),
        new Rule("(tall_grass|tall_seagrass|large_fern|sunflower|lilac|rose_bush|peony)_top", 0, 0.75),

        new Rule(".*jack_o_lantern|.*_front_on|.*torch|.*fire_\\d|(soul_)?campfire_fire|.*candle_lit|end_rod", 1, 0.95),
        new Rule(".*fire_\\d|(soul_)?campfire_fire", 1, 0.97), // only light, without any shadow
        new Rule("lava_(still|flow)", 1, 1.0), // drawn by lava.glsl
        new Rule("magma", 1, 0.56), // as well
        new Rule("redstone_torch_off", 1, 0.0),
        new Rule("glowstone|shroomlight|redstone_lamp_on|.*lantern|beacon|ochre_froglight.*|verdant_froglight.*|pearlescent_froglight.*|.*_lit(_powered)?|campfire_log_lit|nether_portal", 1, 0.75),
        new Rule("sea_lantern|respawn_anchor_top|respawn_anchor_side[1-4]|crying_obsidian|firefly_bush_emissive|open_eyeblossom_emissive|glow_lichen|.*creaking_heart.*awake|conduit", 1, 0.5),
        new Rule("sculk.*|calibrated_sculk.*|enchanting_table_top|end_portal_frame_eye|amethyst_cluster", 1, 0.25),

        new Rule(".*concrete", 2, 0.6),
        new Rule(".*smooth_stone.*|.*planks|.*cut_sandstone|.*deepslate_tiles|.*prismarine.*|bricks|.*nether_bricks|.*mosaic|dried_kelp.*|bookshelf|.*_table_top|.*terracotta", 2, 0.35),
        new Rule("polished_.*|.*_polished_.*|.*quartz.*|purpur.*|.*lapis_block|redstone_block|coal_block|calcite_pillar.*|slime_block|.*amethyst.*|.*purpur_pillar.*|bone_block.*|end_portal_frame.*", 2, 0.62),
        new Rule(".*glazed_terracotta|diamond_block|emerald_block|.*obsidian|honey_block.*|packed_ice|chiseled_packed_ice|sea_lantern|beacon", 2, 0.8),
        new Rule("quartz_ore|nether_quartz_ore", 2, 0.2),
        new Rule(".*glass.*|ice|blue_ice|frosted_ice.*|brittle_ice.*", 2, 0.95),
        new Rule("iron_block|gold_block|netherite_block|raw_gold_block|.*copper(_block)?|.*cut_copper|.*chiseled_copper|.*copper_grate|.*copper_(trap)?door.*|iron_(trap)?door.*|anvil.*|.*_anvil_top"
            + "|hopper.*|cauldron.*|.*bars|.*chain|bell.*|heavy_core|.*lightning_rod.*", 2, 0.7),
        new Rule("gold_block|iron_block", 2, 0.85),
        new Rule("iron_block|gold_block|netherite_block|.*copper(_block)?|.*cut_copper|.*chiseled_copper|.*copper_grate|.*copper_(trap)?door.*|iron_(trap)?door.*|bell.*|.*bars|.*chain|heavy_core|.*lightning_rod.*", 3, 1.0),
    };

    private static GpuTexture blocks;
    private static GpuTextureView view;

    private Materials() {
    }

    static byte glow(String name) {
        float value = 0;
        for (Rule rule : RULES) {
            if (rule.channel == 1 && rule.name.matcher(name).matches()) {
                value = rule.value;
            }
        }
        return (byte) Math.round(value * 255);
    }

    static GpuTextureView view() {
        return view;
    }

    /** Must not run while something is being drawn. The picture is made again when the textures were loaded again. */
    static void update() {
        TextureAtlas atlas = Minecraft.getInstance().getAtlasManager().getAtlasOrThrow(AtlasIds.BLOCKS);
        GpuTexture now;
        try {
            now = Minecraft.getInstance().getTextureManager().getTexture(TextureAtlas.LOCATION_BLOCKS).textureView().texture();
        } catch (IllegalStateException e) {
            now = null;
        }
        if (view != null && now == blocks) {
            Surfaces.upload();
            return;
        }
        int width = now == null ? 1 : Math.max(1, now.getWidth(0) / CELL), height = now == null ? 1 : Math.max(1, now.getHeight(0) / CELL);
        ByteBuffer pixels = ByteBuffer.allocateDirect(width * height * 4).order(ByteOrder.nativeOrder());
        if (now != null) {
            byte[] values = new byte[4];
            for (TextureAtlasSprite sprite : atlas.sprites) {
                java.util.Arrays.fill(values, (byte) 0);
                String name = sprite.contents().name().getPath();
                name = name.substring(name.lastIndexOf('/') + 1);
                boolean special = false;
                for (Rule rule : RULES) {
                    if (rule.name.matcher(name).matches()) {
                        values[rule.channel] = (byte) Math.round(rule.value * 255);
                        special = true;
                    }
                }
                if (special) {
                    int x0 = (int) Math.floor(sprite.getU0() * width), x1 = Math.min(width, (int) Math.ceil(sprite.getU1() * width));
                    int y0 = (int) Math.floor(sprite.getV0() * height), y1 = Math.min(height, (int) Math.ceil(sprite.getV1() * height));
                    for (int y = y0; y < y1; y++) {
                        for (int x = x0; x < x1; x++) {
                            pixels.put((y * width + x) * 4, values);
                        }
                    }
                }
            }
        }
        if (view != null) {
            GpuTexture old = view.texture();
            view.close();
            old.close();
        }
        GpuTexture texture = RenderSystem.getDevice().createTexture("Materials", GpuTexture.USAGE_COPY_DST | GpuTexture.USAGE_TEXTURE_BINDING, GpuFormat.RGBA8_UNORM, width, height, 1, 1);
        RenderSystem.getDevice().createCommandEncoder().writeToTexture(texture, pixels, 0, 0, 0, 0, width, height);
        view = RenderSystem.getDevice().createTextureView(texture);
        blocks = now;
        if (now != null) {
            Surfaces.load(atlas.sprites, now.getWidth(0), now.getHeight(0));
        }
    }
}

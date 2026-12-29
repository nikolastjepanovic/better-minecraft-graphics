package betterminecraft.graphics;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.commands.CommandEncoder;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.List;
import java.util.Optional;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Util;

/**
 * Depth and shine of the blocks. Packs may have two more pictures of a block, in the common LabPBR format:
 * name_n.png (red, green: slope, blue: how open a place is, alpha: height) and name_s.png (red: smoothness, green: metal, alpha: glow).
 * They are laid out exactly like the picture of all blocks, so the same coordinates fit.
 */
final class Surfaces {
    private static final int LEVELS = 5;
    private static final int EACH_FRAME = 48;
    private static final int CELLS = 16;
    private static Pictures relief;
    private static Pictures shine;
    private static int generation;

    private record Pictures(GpuTexture texture, GpuTextureView view) {
        static Pictures create(String name, int width, int height) {
            GpuTexture texture = RenderSystem.getDevice().createTexture(name, GpuTexture.USAGE_COPY_DST | GpuTexture.USAGE_TEXTURE_BINDING | GpuTexture.USAGE_RENDER_ATTACHMENT,
                GpuFormat.RGBA8_UNORM, width, height, 1, LEVELS);
            return new Pictures(texture, RenderSystem.getDevice().createTextureView(texture));
        }

        void close() {
            view.close();
            texture.close();
        }
    }

    private record Part(boolean ofRelief, int x, int y, int width, int height, ByteBuffer[] levels, int generation) {
    }

    private static final Queue<Part> READY = new ConcurrentLinkedQueue<>();

    private Surfaces() {
    }

    static GpuTextureView relief() {
        return relief == null ? null : relief.view;
    }

    static GpuTextureView shine() {
        return shine == null ? null : shine.view;
    }

    /** The pictures are read by other threads, so the game does not wait for them. */
    static void load(List<TextureAtlasSprite> sprites, int width, int height) {
        generation++;
        READY.clear();
        if (relief != null) {
            relief.close();
            shine.close();
        }
        width = Math.max(width, 1 << LEVELS);
        height = Math.max(height, 1 << LEVELS);
        relief = Pictures.create("Relief of blocks", width, height);
        shine = Pictures.create("Shine of blocks", width / 2, height / 2);
        CommandEncoder encoder = RenderSystem.getDevice().createCommandEncoder();
        encoder.clearColorTexture(relief.texture, new org.joml.Vector4f(0.5f, 0.5f, 1, 1));
        encoder.clearColorTexture(shine.texture, new org.joml.Vector4f(0, 0, 0, 0));
        ResourceManager resources = Minecraft.getInstance().getResourceManager();
        int now = generation;
        AtomicInteger next = new AtomicInteger();
        int threads = Math.clamp(Runtime.getRuntime().availableProcessors() / 2, 1, 6);
        List<TextureAtlasSprite> all = List.copyOf(sprites);
        for (int i = 0; i < threads; i++) {
            Util.backgroundExecutor().execute(() -> {
                for (int k; (k = next.getAndIncrement()) < all.size() && now == generation; ) {
                    TextureAtlasSprite sprite = all.get(k);
                    boolean[] moving = sprite.contents().isAnimated() ? moving(resources, sprite) : null;
                    if (moving != null && moving.length == 0) {
                        continue;
                    }
                    read(resources, sprite, "_n", true, now, moving);
                    read(resources, sprite, "_s", false, now, moving);
                }
            });
        }
    }

    /** In the files 255 means no glow. A picture that says nothing about it gets the value of its name. */
    private static void glow(ByteBuffer pixels, String name) {
        boolean known = false;
        for (int i = 3; i < pixels.position(); i += 4) {
            known |= pixels.get(i) != -1;
        }
        byte all = known ? 0 : Materials.glow(name); // 0 is left for blocks without such pictures
        for (int i = 3; i < pixels.position(); i += 4) {
            byte value = pixels.get(i) == -1 ? all : pixels.get(i);
            pixels.put(i, value == 0 ? 1 : value);
        }
    }

    /**
     * The two extra pictures show only the first moment of an animation. On a flame that has moved on they would leave lines and dark
     * edges that belong to nothing. This finds the parts whose shape changes. Null: none, empty: almost everything moves.
     */
    private static boolean[] moving(ResourceManager resources, TextureAtlasSprite sprite) {
        Identifier name = sprite.contents().name();
        Optional<Resource> file = resources.getResource(name.withPath("textures/" + name.getPath() + ".png"));
        int width = sprite.contents().width(), height = sprite.contents().height();
        if (file.isEmpty()) {
            return null;
        }
        try (InputStream in = file.get().open(); NativeImage image = NativeImage.read(in)) {
            int across = image.getWidth() / width, frames = across * (image.getHeight() / height), used = 0, count = 0;
            boolean[] cells = new boolean[CELLS * CELLS];
            for (int cell = 0; cell < cells.length; cell++) {
                int x0 = cell % CELLS * width / CELLS, x1 = (cell % CELLS + 1) * width / CELLS, y0 = cell / CELLS * height / CELLS, y1 = (cell / CELLS + 1) * height / CELLS;
                int changed = 0;
                boolean something = false;
                for (int y = y0; y < y1; y++) {
                    for (int x = x0; x < x1; x++) {
                        int low = 255, high = 0;
                        for (int f = 0; f < frames; f++) {
                            int alpha = image.getPixel(f % across * width + x, f / across * height + y) >>> 24;
                            low = Math.min(low, alpha);
                            high = Math.max(high, alpha);
                        }
                        something |= high > 127;
                        changed += high - low > 60 ? 1 : 0;
                    }
                }
                cells[cell] = changed * 50 > (x1 - x0) * (y1 - y0);
                used += something || cells[cell] ? 1 : 0;
                count += cells[cell] ? 1 : 0;
            }
            return count == 0 ? null : count * 5 > used * 3 ? new boolean[0] : cells;
        } catch (Exception e) {
            return null;
        }
    }

    private static void read(ResourceManager resources, TextureAtlasSprite sprite, String end, boolean ofRelief, int now, boolean[] moving) {
        Identifier name = sprite.contents().name();
        Optional<Resource> file = resources.getResource(name.withPath("textures/" + name.getPath() + end + ".png"));
        if (file.isEmpty()) {
            return;
        }
        int shrink = ofRelief ? 1 : 2;
        int width = Math.max(1, sprite.contents().width() / shrink), height = Math.max(1, sprite.contents().height() / shrink);
        try (InputStream in = file.get().open(); NativeImage image = NativeImage.read(in)) {
            // Only the first picture of an animation
            float step = image.getWidth() / (float) width;
            ByteBuffer[] levels = new ByteBuffer[LEVELS];
            levels[0] = ByteBuffer.allocateDirect(width * height * 4).order(ByteOrder.nativeOrder());
            for (int y = 0; y < height; y++) {
                for (int x = 0; x < width; x++) {
                    int pixel = image.getPixel(Math.min((int) ((x + 0.5f) * step), image.getWidth() - 1), Math.min((int) ((y + 0.5f) * step), image.getHeight() - 1));
                    if (moving != null && moving[y * CELLS / height * CELLS + x * CELLS / width]) {
                        pixel = ofRelief ? 0xFF8080FF : 0; // flat, and as if there was no such picture
                    }
                    levels[0].put((byte) (pixel >> 16)).put((byte) (pixel >> 8)).put((byte) pixel).put((byte) (pixel >>> 24));
                }
            }
            if (!ofRelief) {
                glow(levels[0], name.getPath().substring(name.getPath().lastIndexOf('/') + 1));
                for (int i = 0; moving != null && i < width * height; i++) {
                    if (moving[i / width * CELLS / height * CELLS + i % width * CELLS / width]) {
                        levels[0].putInt(i * 4, 0);
                    }
                }
            }
            levels[0].flip();
            int w = width, h = height, count = 1;
            for (; count < LEVELS && w % 2 == 0 && h % 2 == 0; count++) {
                levels[count] = half(levels[count - 1], w, h);
                w /= 2;
                h /= 2;
            }
            if (sprite.getX() % shrink == 0 && sprite.getY() % shrink == 0) {
                READY.add(new Part(ofRelief, Math.round(sprite.getU0() * (ofRelief ? relief : shine).texture.getWidth(0)), Math.round(sprite.getV0() * (ofRelief ? relief : shine).texture.getHeight(0)),
                    width, height, levels, now));
            }
        } catch (Exception e) {
            // A broken picture only means a flat block
        }
    }

    private static ByteBuffer half(ByteBuffer from, int width, int height) {
        ByteBuffer to = ByteBuffer.allocateDirect(width * height).order(ByteOrder.nativeOrder());
        for (int y = 0; y < height; y += 2) {
            for (int x = 0; x < width; x += 2) {
                int at = (y * width + x) * 4;
                for (int c = 0; c < 4; c++) {
                    to.put((byte) ((from.get(at + c) & 255) + (from.get(at + 4 + c) & 255) + (from.get(at + width * 4 + c) & 255) + (from.get(at + width * 4 + 4 + c) & 255) + 2 >> 2));
                }
            }
        }
        return to.flip();
    }

    /** A few pictures in every frame. Must not run while something is being drawn. */
    static void upload() {
        CommandEncoder encoder = null;
        Part part;
        for (int i = 0; i < EACH_FRAME && (part = READY.poll()) != null; i++) {
            if (part.generation != generation) {
                continue;
            }
            if (encoder == null) {
                encoder = RenderSystem.getDevice().createCommandEncoder();
            }
            GpuTexture texture = (part.ofRelief ? relief : shine).texture;
            for (int level = 0; level < LEVELS && part.levels[level] != null; level++) {
                encoder.writeToTexture(texture, part.levels[level], level, 0, part.x >> level, part.y >> level, part.width >> level, part.height >> level);
            }
        }
    }
}

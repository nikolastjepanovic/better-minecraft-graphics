package betterminecraft.graphics;

import com.mojang.blaze3d.pipeline.RenderPipeline;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.Random;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderPassLayouts;

/** Air, sun, moon, stars and clouds. The clouds have a picture of their own, so that the sky can smooth out their grain. */
public final class Sky {
    private static final int NOISE = 256;
    private static final RenderPipeline CLOUDS = Post.pipeline("clouds", null, Post.layout("Sun", "Noise"));
    private static final RenderPipeline SKY = Post.pipeline("sky", null, Post.layout("Sun", "Noise", "CloudPicture"));

    private static final RenderPipeline END = Post.pipeline("end", null, Post.layout("Sun", "Noise"));

    private static GpuTextureView noise;
    private static GpuTexture cloudTexture;
    private static GpuTextureView clouds;
    private static boolean active;

    private Sky() {
    }

    public static boolean isActive() {
        return active;
    }

    static void paintClouds(boolean wanted) {
        active = wanted && Post.isReady(SKY, RenderPassLayouts.COLOR_ONLY) && Post.isReady(CLOUDS, Post.PICTURE);
        if (!active) {
            return;
        }
        // Clouds are soft, so half the size looks the same
        int width = Math.max(1, Minecraft.getInstance().getWindow().getWidth() / 2), height = Math.max(1, Minecraft.getInstance().getWindow().getHeight() / 2);
        if (cloudTexture == null || cloudTexture.getWidth(0) != width || cloudTexture.getHeight(0) != height) {
            if (cloudTexture != null) {
                clouds.close();
                cloudTexture.close();
            }
            cloudTexture = RenderSystem.getDevice().createTexture("Clouds", GpuTexture.USAGE_RENDER_ATTACHMENT | GpuTexture.USAGE_TEXTURE_BINDING, GpuFormat.RGBA16_FLOAT, width, height, 1, 1);
            clouds = RenderSystem.getDevice().createTextureView(cloudTexture);
        }
        Post.paint(CLOUDS, Post.PICTURE, clouds, pass -> { });
    }

    public static void draw(RenderPass pass) {
        pass.setPipeline(RenderSystem.getCompiledPipeline(SKY, pass.activeSubpass()));
        Lighting.bindSun(pass);
        pass.setUniform("CloudPicture", clouds, RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR));
        pass.draw(3, 1, 0, 0);
    }

    public static boolean isEnd() {
        var level = Minecraft.getInstance().level;
        return level != null && level.dimensionType().skybox() == net.minecraft.world.level.dimension.DimensionType.Skybox.END && Post.isReady(END, RenderPassLayouts.COLOR_ONLY);
    }

    /** The sky of the End: gas, stars and a black hole. */
    public static boolean drawEnd(RenderPass pass) {
        if (!Post.isReady(END, RenderPassLayouts.COLOR_ONLY)) {
            return false;
        }
        pass.setPipeline(RenderSystem.getCompiledPipeline(END, pass.activeSubpass()));
        Lighting.bindSun(pass);
        pass.draw(3, 1, 0, 0);
        return true;
    }

    /** Random numbers in red and green, soft hills in blue and alpha. Repeats without a seam. */
    static GpuTextureView noise() {
        if (noise == null) {
            Random random = new Random(7);
            byte[] white = new byte[NOISE * NOISE];
            random.nextBytes(white);
            float[] hills = hills(random), others = hills(random);
            ByteBuffer pixels = ByteBuffer.allocateDirect(NOISE * NOISE * 4).order(ByteOrder.nativeOrder());
            for (int y = 0; y < NOISE; y++) {
                for (int x = 0; x < NOISE; x++) {
                    int at = y * NOISE + x;
                    // Green is red a step away, so that one look gives two layers of three dimensional noise
                    pixels.put(white[at]).put(white[(y + 17) % NOISE * NOISE + (x + 37) % NOISE]);
                    pixels.put((byte) (hills[at] * 255)).put((byte) (others[at] * 255));
                }
            }
            GpuTexture texture = RenderSystem.getDevice().createTexture("Noise", GpuTexture.USAGE_COPY_DST | GpuTexture.USAGE_TEXTURE_BINDING, GpuFormat.RGBA8_UNORM, NOISE, NOISE, 1, 1);
            RenderSystem.getDevice().createCommandEncoder().writeToTexture(texture, pixels.flip(), 0, 0, 0, 0, NOISE, NOISE);
            noise = RenderSystem.getDevice().createTextureView(texture);
        }
        return noise;
    }

    private static float[] hills(Random random) {
        float[] sum = new float[NOISE * NOISE];
        float strength = 1;
        for (int cells = 4; cells <= 64; cells *= 2, strength *= 0.55f) {
            float[] grid = new float[cells * cells];
            for (int i = 0; i < grid.length; i++) {
                grid[i] = random.nextFloat();
            }
            for (int y = 0; y < NOISE; y++) {
                for (int x = 0; x < NOISE; x++) {
                    float gx = (float) x * cells / NOISE, gy = (float) y * cells / NOISE;
                    int x0 = (int) gx, y0 = (int) gy, x1 = (x0 + 1) % cells, y1 = (y0 + 1) % cells;
                    float fx = gx - x0, fy = gy - y0;
                    fx = fx * fx * (3 - 2 * fx);
                    fy = fy * fy * (3 - 2 * fy);
                    float top = grid[y0 * cells + x0] * (1 - fx) + grid[y0 * cells + x1] * fx;
                    float bottom = grid[y1 * cells + x0] * (1 - fx) + grid[y1 * cells + x1] * fx;
                    sum[y * NOISE + x] += (top * (1 - fy) + bottom * fy) * strength;
                }
            }
        }
        float low = Float.MAX_VALUE, high = -Float.MAX_VALUE;
        for (float f : sum) {
            low = Math.min(low, f);
            high = Math.max(high, f);
        }
        for (int i = 0; i < sum.length; i++) {
            sum[i] = (sum[i] - low) / (high - low);
        }
        return sum;
    }
}

package betterminecraft.graphics;

import com.mojang.blaze3d.buffers.Std140Builder;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.buffers.GpuBuffer;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuSampler;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import java.util.function.BiFunction;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MappableRingBuffer;
import net.minecraft.client.renderer.ViewArea;
import net.minecraft.client.renderer.chunk.ChunkSectionsToRender;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher.RenderSection;
import net.minecraft.client.renderer.state.level.LevelRenderState;
import net.minecraft.client.renderer.state.level.SkyRenderState;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.data.AtlasIds;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4fc;
import org.joml.Vector3f;

/** Where the sun is, how bright everything is, and the shadows. The shaders get it as "Sun". */
public final class Lighting {
    public static final BindGroupLayout LAYOUT = Post.layout("Sun", "Noise", "ShadowNear", "ShadowFar", "ShadowThings", "Kinds", "SceneColor", "SceneDepth", "Relief", "Shine");
    public static final BindGroupLayout THINGS = Post.layout("Sun", "Noise", "ShadowNear", "ShadowFar", "ShadowThings");
    public static final BindGroupLayout RAIN = Post.layout("SceneColor", "SceneDepth");
    private static final int SIZE = 8 * 64 + 12 * 16;
    private static final Shadows NEAR = new Shadows("Near shadows", 4096, 48, 4);
    private static final Shadows FAR = new Shadows("Far shadows", 4096, 224, 16);
    private static final Shadows CREATURES = new Shadows("Shadows of creatures", 4096, 48, 1);
    private static MappableRingBuffer buffer;
    private static boolean sunny;
    private static org.joml.Matrix4f lastToScreen;
    private static Vec3 lastCamera;
    private static float drops;
    private static double dropsAt;
    private static boolean wasWet;

    private Lighting() {
    }

    public static void prepare(LevelRenderState state, ViewArea area, boolean multiDraw, BiFunction<Matrix4fc, ObjectArrayList<RenderSection>, ChunkSectionsToRender> chunks,
        net.minecraft.client.renderer.feature.FeatureRenderDispatcher.PreparedFrame things) {
        Vec3 camera = state.cameraRenderState.pos;
        SkyRenderState sky = state.skyRenderState;
        Vector3f direction = new Vector3f(0, 1, 0);
        Vector3f sunColor = new Vector3f(), skyColor = new Vector3f();
        float strength = 0;
        boolean end = sky.skybox == DimensionType.Skybox.END;
        if (end) {
            direction.set(-0.62f, 0.40f, 0.67f).normalize();
        }
        if ((end || sky.skybox == DimensionType.Skybox.OVERWORLD) && area != null && multiDraw && Shadows.isReady()) {
            float height = end ? 1 : Mth.cos(sky.sunAngle);
            boolean day = height > 0;
            float angle = day ? sky.sunAngle : sky.moonAngle;
            if (!end) {
                direction.set(-Mth.sin(angle), Mth.cos(angle), 0);
            }
            strength = Math.clamp(direction.y * 8, 0.0f, 1.0f);
            float noon = smooth(direction.y / 0.5f);
            float clear = 0.03f + 0.97f * sky.rainBrightness * sky.rainBrightness;
            if (day) {
                sunColor.set(1.0f, 0.42f, 0.14f).lerp(new Vector3f(1.0f, 0.91f, 0.78f), noon).mul((2.5f + 1.9f * noon) * strength * clear);
            } else {
                sunColor.set(0.42f, 0.56f, 0.85f).mul(1.05f * strength * clear);
            }
            skyColor.set(0.034f, 0.050f, 0.088f).lerp(new Vector3f(0.43f, 0.485f, 0.60f), smooth((height + 0.12f) / 0.4f));
            // Clouds let the light through from everywhere, without color
            float gray = (skyColor.x + skyColor.y + skyColor.z) / 3;
            skyColor.lerp(new Vector3f(0.94f * gray, gray, 1.07f * gray).mul(0.92f), 1 - sky.rainBrightness);
            if (end) {
                // The glowing gas around the black hole
                sunColor.set(1.75f, 1.02f, 2.15f);
                skyColor.set(0.115f, 0.070f, 0.180f);
            }
            // The lowest sun would need shadows without end
            direction.y = Math.max(direction.y, 0.12f);
            direction.normalize();
            NEAR.draw(camera, direction, Minecraft.getInstance().level, area, chunks);
            FAR.draw(camera, direction, Minecraft.getInstance().level, area, chunks);
            CREATURES.aim(camera, direction);
            Timer.mark("shadows");
        }
        sunny = strength > 0;
        buffer.rotate();
        org.joml.Matrix4f toScreen = new org.joml.Matrix4f(state.cameraRenderState.projectionMatrix).mul(state.cameraRenderState.viewRotationMatrix);
        // What was seen a moment ago is still good enough for a mirror
        boolean known = lastCamera != null && lastCamera.distanceToSqr(camera) < 64;
        if (!known) {
            lastCamera = camera;
            lastToScreen = toScreen;
        }
        var light = Minecraft.getInstance().gameRenderer.gameRenderState().lightmapRenderState;
        Vector3f ambient = switch (sky.skybox) {
            case OVERWORLD -> new Vector3f(0.014f, 0.017f, 0.024f);
            case END -> sunny ? new Vector3f(0.085f, 0.068f, 0.130f) : new Vector3f(0.36f, 0.31f, 0.50f);
            default -> new Vector3f(0.46f, 0.27f, 0.20f);
        };
        ambient.mul(0.7f + 0.6f * light.brightness).mul(1 - 0.85f * Math.clamp(light.darknessEffectScale, 0.0f, 1.0f));
        ambient.add(new Vector3f(0.42f, 0.46f, 0.55f).mul(light.nightVisionEffectIntensity));
        boolean wet = state.cameraRenderState.fogType == net.minecraft.world.level.material.FogType.WATER;
        Post.prepare();
        Minecraft minecraft = Minecraft.getInstance();
        double seconds = minecraft.level == null ? 0 : (minecraft.level.getGameTime() + minecraft.getDeltaTracker().getGameTimeDeltaPartialTick(false)) / 20.0;
        // Drops on the eye: they come with the rain or after a dive and dry slowly
        boolean rained = minecraft.level != null && minecraft.level.isRainingAt(net.minecraft.core.BlockPos.containing(camera));
        float passed = (float) Math.clamp(seconds - dropsAt, 0, 0.5);
        dropsAt = seconds;
        drops = wasWet && !wet ? 1 : rained ? Math.min(1, drops + passed * 0.5f) : Math.max(0, drops - passed * 0.22f);
        wasWet = wet;
        TextureAtlas atlas = minecraft.getAtlasManager().getAtlasOrThrow(AtlasIds.BLOCKS);
        TextureAtlasSprite still = atlas.getSprite(Identifier.withDefaultNamespace("block/water_still")), flow = atlas.getSprite(Identifier.withDefaultNamespace("block/water_flow")),
            rock = atlas.getSprite(Shadows.id("block/volcanic_rock"));
        try (GpuBufferSlice.MappedView view = buffer.currentBuffer().map(false, true)) {
            Std140Builder.intoBuffer(view.data())
                .putMat4f(strength > 0 ? NEAR.matrix(camera) : new org.joml.Matrix4f())
                .putMat4f(strength > 0 ? FAR.matrix(camera) : new org.joml.Matrix4f())
                .putMat4f(new org.joml.Matrix4f(toScreen).invert())
                .putMat4f(toScreen)
                .putMat4f(new org.joml.Matrix4f(state.cameraRenderState.viewRotationMatrix).invert())
                .putMat4f(lastToScreen)
                .putMat4f(new org.joml.Matrix4f(lastToScreen).invert())
                .putMat4f(strength > 0 ? CREATURES.matrix(camera) : new org.joml.Matrix4f())
                .putVec4(direction.x, direction.y, direction.z, strength)
                .putVec4(sunColor.x, sunColor.y, sunColor.z, sky.skybox == DimensionType.Skybox.OVERWORLD ? 1 : 0)
                .putVec4(skyColor.x, skyColor.y, skyColor.z, sky.rainBrightness)
                .putVec4(2 * NEAR.radius / NEAR.size, 2 * FAR.radius / FAR.size, (float) (seconds % 3600), sky.moonPhase.index() / 8.0f)
                .putVec4(-Mth.sin(sky.sunAngle), Mth.cos(sky.sunAngle), 0, sky.starBrightness)
                .putVec4((float) ((camera.x + seconds * 2.2) % 7168), (float) (camera.z % 7168), 1, (float) camera.y)
                .putVec4(still.getU0(), still.getV0(), still.getU1(), still.getV1())
                .putVec4(flow.getU0(), flow.getV0(), flow.getU1(), flow.getV1())
                .putVec4((float) (camera.x - lastCamera.x), (float) (camera.y - lastCamera.y), (float) (camera.z - lastCamera.z), known ? 1 : 0)
                .putVec4(ambient.x, ambient.y, ambient.z, wet ? 1 : 0)
                .putVec4((float) Math.floorMod((long) Math.floor(camera.x), 1024L) + (float) (camera.x - Math.floor(camera.x)),
                    (float) Math.floorMod((long) Math.floor(camera.z), 1024L) + (float) (camera.z - Math.floor(camera.z)), 2 * CREATURES.radius / CREATURES.size, wet ? 0 : drops)
                .putVec4(rock.getU0(), rock.getV0(), rock.getU1(), rock.getV1());
        }
        lastCamera = camera;
        lastToScreen = toScreen;
        if (sunny) {
            CREATURES.drawThings(things);
        }
        Timer.mark("thing shadows");
        Sky.paintClouds(sky.skybox == DimensionType.Skybox.OVERWORLD);
        Timer.mark("clouds");
    }

    private static float smooth(float x) {
        x = Math.clamp(x, 0.0f, 1.0f);
        return x * x * (3 - 2 * x);
    }

    static void bindSun(RenderPass pass) {
        pass.setUniform("Sun", buffer.currentBuffer());
        pass.setUniform("Noise", Sky.noise(), RenderSystem.getSamplerCache().getRepeat(FilterMode.LINEAR));
    }

    static void bindShadows(RenderPass pass) {
        GpuSampler sampler = RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST);
        pass.setUniform("ShadowNear", NEAR.view(), sampler);
        pass.setUniform("ShadowFar", FAR.view(), sampler);
        pass.setUniform("ShadowThings", CREATURES.view(), sampler);
    }

    static boolean isSunny() {
        return sunny;
    }

    /** Nothing may be created while something is being drawn, so it happens before the frame starts. */
    public static void create() {
        if (buffer == null) {
            buffer = new MappableRingBuffer(() -> "Sun", GpuBuffer.USAGE_UNIFORM | GpuBuffer.USAGE_MAP_WRITE, SIZE);
            try (GpuBufferSlice.MappedView view = buffer.currentBuffer().map(false, true)) {
                while (view.data().hasRemaining()) {
                    view.data().put((byte) 0);
                }
            }
        }
        Sky.noise();
        Materials.update();
        NEAR.view();
        FAR.view();
        CREATURES.view();
    }

    public static void bindForAll(RenderPass pass) {
        if (buffer == null || Materials.view() == null) {
            return;
        }
        bindSun(pass);
        pass.setUniform("Kinds", Materials.view(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
        if (!Shadows.isDrawing()) {
            bindShadows(pass);
        }
        bindSurfaces(pass);
    }

    public static void bind(RenderPass pass) {
        bindSun(pass);
        bindShadows(pass);
        Post.bindScene(pass);
        bindSurfaces(pass);
    }

    private static void bindSurfaces(RenderPass pass) {
        if (Surfaces.relief() != null) {
            GpuSampler sampler = RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR, true);
            pass.setUniform("Relief", Surfaces.relief(), sampler);
            pass.setUniform("Shine", Surfaces.shine(), sampler);
        }
    }
}

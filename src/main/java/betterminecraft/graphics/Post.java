package betterminecraft.graphics;

import com.mojang.blaze3d.pipeline.RenderPipeline;
import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.commands.CommandEncoder;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.commands.RenderPassDescriptor;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.pipeline.RenderPassLayout;
import com.mojang.renderpearl.api.pipeline.UniformType;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderPassLayouts;

/** What happens with the finished picture: rays of the sun, darker corners and a glow around bright things. */
public final class Post {
    static final RenderPassLayout PICTURE = RenderPassLayout.simple("Picture", GpuFormat.RGBA16_FLOAT);
    private static final int GLOWS = 5;

    private static final RenderPipeline RAYS = pipeline("rays", null, layout("Sun", "Noise", "ShadowNear", "ShadowFar", "ShadowThings", "SceneDepth"));
    private static final RenderPipeline BOUNCE = pipeline("bounce", null, layout("Sun", "Noise", "SceneColor", "SceneDepth"));
    private static final RenderPipeline SMOOTH = pipeline("smooth", null, layout("Sun", "Noise", "Picture"));
    private static final RenderPipeline GLOW_FIRST = pipeline("glow", "FIRST", layout("Sun", "Noise", "Picture"));
    private static final RenderPipeline GLOW = pipeline("glow", null, layout("Sun", "Noise", "Picture"));
    private static final RenderPipeline FINISH = pipeline("finish", null, layout("Sun", "Noise", "SceneColor", "SceneDepth", "Rays", "Bounce", "Glow0", "Glow1", "Glow2", "Glow3", "Glow4"));

    private static int width;
    private static int height;
    private static Target color;
    private static Target depth;
    private static Target rays;
    private static Target bounce;
    private static Target finished;
    private static final Target[] GLOW_PICTURES = new Target[GLOWS];

    private Post() {
    }

    record Target(GpuTexture texture, GpuTextureView view) {
        static Target create(String name, GpuFormat format, int width, int height) {
            GpuTexture texture = RenderSystem.getDevice().createTexture(name, GpuTexture.USAGE_COPY_DST | GpuTexture.USAGE_RENDER_ATTACHMENT | GpuTexture.USAGE_TEXTURE_BINDING,
                format, Math.max(1, width), Math.max(1, height), 1, 1);
            return new Target(texture, RenderSystem.getDevice().createTextureView(texture));
        }

        void close() {
            view.close();
            texture.close();
        }
    }

    static BindGroupLayout layout(String... names) {
        BindGroupLayout.Builder builder = BindGroupLayout.builder();
        for (String name : names) {
            builder.withUniform(name, name.equals("Sun") ? UniformType.UNIFORM_BUFFER : UniformType.COMBINED_IMAGE_SAMPLER);
        }
        return builder.build();
    }

    /** Paints every pixel of its target once. */
    static RenderPipeline pipeline(String name, String define, BindGroupLayout layout) {
        RenderPipeline.Builder builder = RenderPipeline.builder()
            .withLocation(Shadows.id("pipeline/" + name + (define == null ? "" : "_" + define.toLowerCase(java.util.Locale.ROOT))))
            .withVertexShader(Shadows.id("core/sky"))
            .withFragmentShader(Shadows.id("core/" + name))
            .withBindGroupLayout(layout)
            .withPrimitiveTopology(PrimitiveTopology.TRIANGLES)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .withCull(false);
        if (define != null) {
            builder.withShaderDefine(define);
        }
        return builder.build();
    }

    static boolean isReady(RenderPipeline pipeline, RenderPassLayout layout) {
        return RenderSystem.getCompiledPipelineNullable(pipeline, layout.subpass(0)) != null;
    }

    static void paint(RenderPipeline pipeline, RenderPassLayout layout, GpuTextureView target, Consumer<RenderPass> bind) {
        RenderPassDescriptor.Builder descriptor = RenderPassDescriptor.builder(() -> pipeline.getLocation().toString(), layout);
        descriptor.withAttachmentDontLoad(target);
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(descriptor.build())) {
            pass.setPipeline(RenderSystem.getCompiledPipeline(pipeline, pass.activeSubpass()));
            Lighting.bindSun(pass);
            bind.accept(pass);
            pass.draw(3, 1, 0, 0);
        }
    }

    /** Before anything is drawn, so that all the pictures exist. */
    static void prepare() {
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        if (color != null && width == main.width && height == main.height) {
            return;
        }
        if (color != null) {
            color.close();
            depth.close();
            rays.close();
            bounce.close();
            finished.close();
            for (Target glow : GLOW_PICTURES) {
                glow.close();
            }
        }
        width = main.width;
        height = main.height;
        color = Target.create("Scene color", GpuFormat.RGBA8_UNORM, width, height);
        depth = Target.create("Scene depth", GpuFormat.D32_FLOAT, width, height);
        rays = Target.create("Rays", GpuFormat.RGBA16_FLOAT, width / 2, height / 2);
        bounce = Target.create("Bounced light", GpuFormat.RGBA16_FLOAT, width / 2, height / 2);
        finished = Target.create("Finished picture", GpuFormat.RGBA8_UNORM, width, height);
        for (int i = 0; i < GLOWS; i++) {
            GLOW_PICTURES[i] = Target.create("Glow " + i, GpuFormat.RGBA16_FLOAT, width >> i + 2, height >> i + 2);
        }
        CommandEncoder encoder = RenderSystem.getDevice().createCommandEncoder();
        encoder.clearColorTexture(color.texture, new org.joml.Vector4f());
        encoder.clearDepthTexture(depth.texture, 0);
    }

    /** What is behind the water, for everything that is seen in it and through it. */
    public static void bindScene(RenderPass pass) {
        pass.setUniform("SceneColor", color.view, RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR));
        pass.setUniform("SceneDepth", depth.view, RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
    }

    public static void copyScene() {
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        CommandEncoder encoder = RenderSystem.getDevice().createCommandEncoder();
        encoder.copyTextureToTexture(main.getColorTexture(), color.texture, 0, 0, 0, 0, 0, width, height);
        encoder.copyTextureToTexture(main.getDepthTexture(), depth.texture, 0, 0, 0, 0, 0, width, height);
    }

    public static void finish() {
        if (color == null || !isReady(RAYS, PICTURE) || !isReady(BOUNCE, PICTURE) || !isReady(SMOOTH, RenderPassLayouts.COLOR_ONLY) || !isReady(GLOW_FIRST, PICTURE) || !isReady(GLOW, PICTURE) || !isReady(FINISH, RenderPassLayouts.COLOR_ONLY)) {
            return;
        }
        Timer.mark("rest");
        copyScene();
        var smooth = RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR);
        paint(RAYS, PICTURE, rays.view, pass -> {
            Lighting.bindShadows(pass);
            bindScene(pass);
        });
        Timer.mark("rays");
        paint(BOUNCE, PICTURE, bounce.view, Post::bindScene);
        Timer.mark("bounce");
        for (int i = 0; i < GLOWS; i++) {
            GpuTextureView from = i == 0 ? color.view : GLOW_PICTURES[i - 1].view;
            paint(i == 0 ? GLOW_FIRST : GLOW, PICTURE, GLOW_PICTURES[i].view, pass -> pass.setUniform("Picture", from, smooth));
        }
        Timer.mark("glow");
        paint(FINISH, RenderPassLayouts.COLOR_ONLY, finished.view, pass -> {
            bindScene(pass);
            pass.setUniform("Rays", rays.view, smooth);
            pass.setUniform("Bounce", bounce.view, smooth);
            for (int i = 0; i < GLOWS; i++) {
                pass.setUniform("Glow" + i, GLOW_PICTURES[i].view, smooth);
            }
        });
        Timer.mark("finish");
        paint(SMOOTH, RenderPassLayouts.COLOR_ONLY, Minecraft.getInstance().gameRenderer.mainRenderTarget().getColorTextureView(), pass -> pass.setUniform("Picture", finished.view, smooth));
        Timer.mark("smooth");
    }
}

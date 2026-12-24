package betterminecraft.graphics;

import com.mojang.blaze3d.pipeline.RenderPipeline;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.commands.RenderPassDescriptor;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import java.util.EnumMap;
import java.util.Map;
import java.util.function.BiFunction;
import it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.BindGroupLayouts;
import net.minecraft.client.renderer.RenderPassLayouts;
import net.minecraft.client.renderer.ViewArea;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.ChunkSectionsToRender;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher.RenderSection;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4d;
import org.joml.Matrix4f;
import org.joml.Matrix4fc;
import org.joml.Vector3d;
import org.joml.Vector3f;

/** One picture of the world as the sun sees it. Whatever is not in it, is in shadow. */
public final class Shadows {
    private static final ChunkSectionLayer[] LAYERS = {ChunkSectionLayer.SOLID, ChunkSectionLayer.CUTOUT};
    /** How far above and below the camera things can throw or receive shadows. */
    private static final float DEPTH = 320;
    private static final Map<ChunkSectionLayer, RenderPipeline> PIPELINES = new EnumMap<>(ChunkSectionLayer.class);
    private static final Long2LongOpenHashMap SURFACE = new Long2LongOpenHashMap();
    private static ClientLevel surfaceLevel;
    private static boolean drawing;

    private final String name;
    final int size;
    final float radius;
    /** The picture is painted over this many frames, so that no single frame has to wait for all of it. */
    private final int parts;
    /** One is shown while the other is painted. */
    private final Picture[] pictures = {new Picture(), new Picture()};
    private int shown;
    private int part;
    private final Matrix4f look = new Matrix4f();
    private final ObjectArrayList<RenderSection> sections = new ObjectArrayList<>();
    private final ObjectArrayList<RenderSection> some = new ObjectArrayList<>();

    private static final class Picture {
        GpuTextureView view;
        Vec3 from;
        final Matrix4f matrix = new Matrix4f();

        Matrix4f matrix(Vec3 camera) {
            return new Matrix4f(matrix).translate((float) (camera.x - from.x), (float) (camera.y - from.y), (float) (camera.z - from.z));
        }
    }

    Shadows(String name, int size, float radius, int parts) {
        this.name = name;
        this.size = size;
        this.radius = radius;
        this.parts = parts;
    }

    private static final Map<ChunkSectionLayer, RenderPipeline> DEPTHS = new java.util.EnumMap<>(ChunkSectionLayer.class);
    private static boolean eye;

    /** Only the depth of the blocks as the eye sees them. Then the expensive light is counted once for each pixel and not for what is hidden. */
    public static void drawDepth(RenderPass pass, Runnable blocks) {
        for (ChunkSectionLayer layer : LAYERS) {
            if (RenderSystem.getCompiledPipelineNullable(depth(layer), pass.activeSubpass()) == null) {
                return;
            }
        }
        drawing = true;
        eye = true;
        try {
            blocks.run();
        } finally {
            drawing = false;
            eye = false;
        }
    }

    private static RenderPipeline depth(ChunkSectionLayer layer) {
        return DEPTHS.computeIfAbsent(layer, l -> build(l, true));
    }

    public static boolean isDrawing() {
        return drawing;
    }

    public static RenderPipeline pipeline(ChunkSectionLayer layer) {
        return eye ? depth(layer) : PIPELINES.computeIfAbsent(layer, l -> build(l, false));
    }

    private static RenderPipeline build(ChunkSectionLayer layer, boolean eye) {
        int texel = BindGroupLayouts.TERRAIN_VERTEX_TEXEL_FORMAT.blockSize();
        RenderPipeline.Builder builder = RenderPipeline.builder()
            .withLocation(id("pipeline/" + (eye ? "depth_" : "shadow_") + layer.label()))
            .withVertexShader(id("core/shadow"))
            .withFragmentShader(id("core/shadow"))
            .withBindGroupLayout(BindGroupLayouts.GLOBALS)
            .withBindGroupLayout(BindGroupLayouts.SAMPLER0)
            .withBindGroupLayout(BindGroupLayouts.TERRAIN_INFO)
            .withBindGroupLayout(Post.layout("Sun", "Noise", "Kinds"))
            .withPrimitiveTopology(PrimitiveTopology.QUADS)
            .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, true, eye ? -1 : -1.5f, eye ? -1 : -1.5f))
            .withCull(eye)
            .withVertexBinding(0, DefaultVertexFormat.CHUNK_DATA_INSTANCED)
            .withShaderDefine("MULTIDRAW_TERRAIN")
            .withShaderDefine("PER_FACE_INCREMENT", layer.vertexBufferFaceSize() / texel)
            .withShaderDefine("PER_BAKED_FACE_INCREMENT", layer.vertexBufferBakedFaceSize() / texel)
            .withShaderDefine("PER_BAKED_FACE_VERTEX_INCREMENT", layer.vertexBufferBakedFaceSize() / 4 / texel);
        if (layer != ChunkSectionLayer.SOLID) {
            builder.withShaderDefine("ALPHA_CUTOUT", eye ? 0.85f : 0.5f);
        }
        if (eye) {
            // Nothing of the color changes
            builder.withBindGroupLayout(BindGroupLayouts.PROJECTION).withShaderDefine("EYE")
                .withColorTargetState(new com.mojang.renderpearl.api.pipeline.ColorTargetState(java.util.Optional.empty(), com.mojang.renderpearl.api.pipeline.ColorTargetState.WRITE_NONE));
        }
        return builder.build();
    }

    private static final Map<com.mojang.blaze3d.vertex.VertexFormat, RenderPipeline> THINGS = new java.util.IdentityHashMap<>();

    /** The same thing, but only its shape as the sun sees it. Null if it throws no shadow. */
    public static RenderPipeline ofThing(RenderPipeline pipeline) {
        com.mojang.blaze3d.vertex.VertexFormat format = pipeline.getVertexFormatBinding(0);
        if (pipeline.getPrimitiveTopology() != PrimitiveTopology.QUADS
            || format != DefaultVertexFormat.ENTITY && format != DefaultVertexFormat.ENTITY_GLINT_SPECIAL && format != DefaultVertexFormat.BLOCK
            || pipeline.getLocation().getPath().contains("entity_shadow")) {
            return null;
        }
        return THINGS.computeIfAbsent(format, f -> RenderPipeline.builder()
            .withLocation(id("pipeline/shadow_thing_" + THINGS.size()))
            .withVertexShader(id("core/shadow_thing"))
            .withFragmentShader(id("core/shadow"))
            .withBindGroupLayout(Post.layout("Sun"))
            .withBindGroupLayout(BindGroupLayouts.DYNAMIC_TRANSFORMS)
            .withBindGroupLayout(BindGroupLayouts.SAMPLER0)
            .withPrimitiveTopology(PrimitiveTopology.QUADS)
            .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, true, -1.5f, -1.5f))
            .withCull(false)
            .withVertexBinding(0, f)
            .withShaderDefine("ALPHA_CUTOUT", 0.3f)
            .build());
    }

    public static boolean replacesSpots() {
        return Lighting.isSunny();
    }

    /** Where the picture is this time. Things move, so theirs is painted again in every frame. */
    void aim(Vec3 camera, Vector3f sun) {
        Picture picture = pictures[shown];
        aim(picture, camera, sun);
    }

    void drawThings(net.minecraft.client.renderer.feature.FeatureRenderDispatcher.PreparedFrame things) {
        RenderPassDescriptor.Builder descriptor = RenderPassDescriptor.builder(() -> name, RenderPassLayouts.DEPTH_ONLY);
        descriptor.withAttachment(view(), 0.0f);
        drawing = true;
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(descriptor.build())) {
            RenderSystem.bindDefaultUniforms(pass);
            things.executeSolid(pass);
        } finally {
            drawing = false;
        }
    }

    /** The shaders are missing for a moment while the game loads its resources. */
    static boolean isReady() {
        for (ChunkSectionLayer layer : LAYERS) {
            if (RenderSystem.getCompiledPipelineNullable(pipeline(layer), RenderPassLayouts.DEPTH_ONLY.subpass(0)) == null) {
                return false;
            }
        }
        return true;
    }

    static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath("bmg", path);
    }

    GpuTextureView view() {
        return view(pictures[shown]);
    }

    private GpuTextureView view(Picture picture) {
        if (picture.view == null) {
            GpuTexture texture = RenderSystem.getDevice().createTexture(name, GpuTexture.USAGE_RENDER_ATTACHMENT | GpuTexture.USAGE_TEXTURE_BINDING, GpuFormat.D32_FLOAT, size, size, 1, 1);
            picture.view = RenderSystem.getDevice().createTextureView(texture);
        }
        return picture.view;
    }

    /** From a position relative to the camera to a position in the picture. */
    Matrix4f matrix(Vec3 camera) {
        return pictures[shown].matrix(camera);
    }

    /** Paints the next part. After a jump to another place everything is painted at once. */
    void draw(Vec3 camera, Vector3f sun, ClientLevel level, ViewArea area, BiFunction<Matrix4fc, ObjectArrayList<RenderSection>, ChunkSectionsToRender> prepare) {
        Picture current = pictures[shown];
        boolean jumped = current.from == null || current.from.distanceToSqr(camera) > radius * radius * 0.16;
        if (jumped) {
            part = 0;
        }
        Picture next = pictures[1 - shown];
        do {
            if (part == 0) {
                start(next, camera, sun, level, area);
            }
            paint(next, camera, prepare);
            part++;
        } while (jumped && part < parts);
        if (part == parts) {
            part = 0;
            shown = 1 - shown;
        }
    }

    private void start(Picture picture, Vec3 camera, Vector3f sun, ClientLevel level, ViewArea area) {
        aim(picture, camera, sun);
        collect(camera, level, area);
    }

    private void aim(Picture picture, Vec3 camera, Vector3f sun) {
        picture.from = camera;
        look.setLookAlong(-sun.x, -sun.y, -sun.z, 0, 0, 1);
        // Moving in whole texels keeps the edges of the shadows from crawling
        double texel = 2.0 * radius / size;
        Vector3d center = new Matrix4d(look).transformPosition(new Vector3d(camera.x, camera.y, camera.z));
        picture.matrix.setOrtho(-radius, radius, -radius, radius, DEPTH, -DEPTH, true)
            .translate((float) (center.x - Math.floor(center.x / texel) * texel), (float) (center.y - Math.floor(center.y / texel) * texel), 0)
            .mul(look);
    }

    private void paint(Picture picture, Vec3 camera, BiFunction<Matrix4fc, ObjectArrayList<RenderSection>, ChunkSectionsToRender> prepare) {
        some.clear();
        for (int i = part * sections.size() / parts, end = (part + 1) * sections.size() / parts; i < end; i++) {
            some.add(sections.get(i));
        }
        ChunkSectionsToRender chunks = prepare.apply(picture.matrix(camera), some);
        RenderPassDescriptor.Builder descriptor = RenderPassDescriptor.builder(() -> name, RenderPassLayouts.DEPTH_ONLY);
        if (part == 0) {
            descriptor.withAttachment(view(picture), 0.0f);
        } else {
            descriptor.withAttachment(view(picture));
        }
        Minecraft minecraft = Minecraft.getInstance();
        GpuTextureView atlas = minecraft.getTextureManager().getTexture(TextureAtlas.LOCATION_BLOCKS).textureView();
        drawing = true;
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(descriptor.build())) {
            RenderSystem.bindDefaultUniforms(pass);
            chunks.renderLayers(LAYERS, RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST), pass, atlas, minecraft.gameRenderer.lightmap(), null, false, null, false);
        } finally {
            drawing = false;
        }
    }

    /** Only the parts of the world that can throw a shadow into the covered area. */
    private void collect(Vec3 camera, ClientLevel level, ViewArea area) {
        sections.clear();
        int cx = SectionPos.blockToSectionCoord(camera.x), cz = SectionPos.blockToSectionCoord(camera.z);
        int reach = Math.min(area.getViewDistance(), (int) Math.ceil((radius + 64) / 16));
        Vector3f p = new Vector3f();
        BlockPos.MutableBlockPos block = new BlockPos.MutableBlockPos();
        float limit = radius + 14;
        for (int x = cx - reach; x <= cx + reach; x++) {
            for (int z = cz - reach; z <= cz + reach; z++) {
                int lowest = Integer.MAX_VALUE;
                for (int y = area.maxSectionY(); y >= area.minSectionY(); y--) {
                    look.transformPosition((float) (x * 16 + 8 - camera.x), (float) (y * 16 + 8 - camera.y), (float) (z * 16 + 8 - camera.z), p);
                    if (Math.abs(p.x) < limit && Math.abs(p.y) < limit && Math.abs(p.z) < DEPTH) {
                        if (lowest == Integer.MAX_VALUE) {
                            lowest = lowestSurface(level, x, z);
                        }
                        if (y < lowest) {
                            break;
                        }
                        RenderSection section = area.getRenderSectionAt(block.set(x << 4, y << 4, z << 4));
                        if (section != null && Terrain.mayHaveShape(section)) {
                            sections.add(section);
                        }
                    }
                }
            }
        }
    }

    /** The lowest section the sky can see around here. The sun never reaches caves below it. */
    private static int lowestSurface(ClientLevel level, int x, int z) {
        int lowest = Integer.MAX_VALUE;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                lowest = Math.min(lowest, lowestInChunk(level, x + dx, z + dz));
            }
        }
        return SectionPos.blockToSectionCoord(lowest - 9);
    }

    /** Remembered for a few seconds, a different time for each chunk so they are not all looked up in the same frame. */
    private static int lowestInChunk(ClientLevel level, int x, int z) {
        if (surfaceLevel != level || SURFACE.size() > 20_000) {
            surfaceLevel = level;
            SURFACE.clear();
        }
        long key = ChunkPos.pack(x, z);
        long known = SURFACE.getOrDefault(key, Long.MIN_VALUE);
        long now = level.getGameTime();
        if (known != Long.MIN_VALUE && now >= known >> 16 && now - (known >> 16) < 40 + (x * 31 + z * 17 & 63)) {
            return (short) known;
        }
        int lowest = Short.MAX_VALUE;
        for (int dx = 0; dx < 16; dx += 4) {
            for (int dz = 0; dz < 16; dz += 4) {
                lowest = Math.min(lowest, level.getHeight(Heightmap.Types.MOTION_BLOCKING, (x << 4) + dx + 2, (z << 4) + dz + 2));
            }
        }
        SURFACE.put(key, now << 16 | lowest & 0xFFFF);
        return lowest;
    }
}

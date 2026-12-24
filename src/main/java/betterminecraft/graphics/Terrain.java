package betterminecraft.graphics;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.TlsfAllocator;
import com.mojang.renderpearl.api.buffers.GpuBuffer;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.api.pipeline.IndexType;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.EnumMap;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BindGroupLayouts;
import net.minecraft.client.renderer.MappableRingBuffer;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.ChunkSectionsToRender;
import net.minecraft.client.renderer.chunk.SectionMesh;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher.RenderSection;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.util.Util;
import org.joml.Matrix4fc;

/**
 * Makes the list of everything the graphics card has to draw. The game collects it from about twenty different places in
 * memory for every section and every frame. Here each section keeps all of it together in one small array.
 */
public final class Terrain {
    private static final ChunkSectionLayer[] LAYERS = ChunkSectionLayer.values();
    private static final int COUNT = LAYERS.length;
    private static final int INFO = DefaultVertexFormat.CHUNK_DATA_INSTANCED.getVertexSize() / 4;
    private static final int COMMAND = 5;
    private static final int[] EMPTY = new int[0];
    /** What a section keeps: its position, what is missing, then this many numbers for each layer it has. */
    private static final int HEAD = 4;
    private static final int LAYER = 9;
    /** From here on trees are drawn with fewer pieces. */
    static volatile int detail = 48;
    /** From here on small plants are not drawn. */
    static volatile int plants = 144;
    static volatile int cameraX, cameraY, cameraZ;

    private static SectionRenderDispatcher known;
    private static final List<Storage> STORAGES = new ArrayList<>();

    private static int[] infos = new int[1 << 16];
    private static int infoEnd;
    private static int drawn;
    private static final ObjectArrayList<Group> GROUPS = new ObjectArrayList<>();
    private static int used;
    private static Group[] open = new Group[64];
    private static final ObjectArrayList<RenderSection> TRANSLUCENT = new ObjectArrayList<>();

    private static MappableRingBuffer memory;
    private static final List<MappableRingBuffer> OUTGROWN = new ArrayList<>();
    private static int memoryEnd;

    private Terrain() {
    }

    /** How many faces at the start are only for far away, and how many at the end only for nearby. Implemented by the shape of one layer. */
    public interface Levels {
        int betterMinecraftGraphics$far();

        int betterMinecraftGraphics$near();

        /** Right before those for nearby. */
        int betterMinecraftGraphics$plants();

        void betterMinecraftGraphics$setLevels(int far, int near, int plants);
    }

    public static void camera(net.minecraft.world.phys.Vec3 at) {
        detail = Integer.getInteger("bmg.detail", 48);
        plants = Integer.getInteger("bmg.plants", 144);
        cameraX = (int) Math.floor(at.x);
        cameraY = (int) Math.floor(at.y);
        cameraZ = (int) Math.floor(at.z);
    }

    /** Implemented by the shape of a section. */
    public interface Shape {
        /** Three numbers for each layer: far, near and plants. */
        int[] betterMinecraftGraphics$levels();

        /** What was left out because it was far away, see Detail. */
        int betterMinecraftGraphics$missing();

        Section betterMinecraftGraphics$section();

        void betterMinecraftGraphics$setSection(Section section);
    }

    /** Implemented by a section. */
    public interface Section {
        boolean betterMinecraftGraphics$isChanged();

        void betterMinecraftGraphics$setChanged(boolean changed);

        int[] betterMinecraftGraphics$data();

        void betterMinecraftGraphics$setData(int[] data);

        /** True once, until there is a new shape. */
        boolean betterMinecraftGraphics$ask();
    }

    /** Things that are stored in the same buffers can be drawn with one command. */
    private record Storage(GpuBuffer vertexBuffer, GpuBuffer indexBuffer, IndexType indexType) {
    }

    private static final class Group {
        private int layer;
        private int storage;
        private int[] commands = new int[1 << 12];
        private int end;
    }

    /** The graphics card may still be reading what the last frame wrote. */
    public static void nextFrame() {
        if (memory == null) {
            memory = memory(1 << 22);
        } else {
            memory.rotate();
        }
        memoryEnd = 0;
        for (MappableRingBuffer old : OUTGROWN) {
            old.close();
        }
        OUTGROWN.clear();
    }

    private static MappableRingBuffer memory(int size) {
        return new MappableRingBuffer(() -> "Terrain draws", GpuBuffer.USAGE_VERTEX | GpuBuffer.USAGE_INDIRECT_PARAMETERS | GpuBuffer.USAGE_MAP_WRITE, size);
    }

    private static GpuBufferSlice upload(int[] numbers, int count) {
        int size = count * 4;
        if (memoryEnd + size > memory.size()) {
            OUTGROWN.add(memory);
            memory = memory(Math.max(memory.size(), size) * 2);
            memoryEnd = 0;
        }
        GpuBufferSlice slice = memory.currentBuffer().slice(memoryEnd, size);
        try (GpuBufferSlice.MappedView view = slice.map(false, true)) {
            view.data().asIntBuffer().put(numbers, 0, count);
        }
        memoryEnd += size + 15 & ~15;
        return slice;
    }

    /** False only for sections that have nothing to draw for sure. */
    static boolean mayHaveShape(RenderSection section) {
        Section kept = (Section) section;
        return kept.betterMinecraftGraphics$isChanged() || kept.betterMinecraftGraphics$data().length > 0;
    }

    public static ChunkSectionsToRender prepare(ObjectArrayList<RenderSection> sections, SectionRenderDispatcher dispatcher, Matrix4fc view, boolean sorted, long fadeTime, boolean opaqueOnly) {
        if (known != dispatcher) {
            known = dispatcher;
            STORAGES.clear();
        }
        infoEnd = 0;
        drawn = 0;
        used = 0;
        Arrays.fill(open, null);
        TRANSLUCENT.clear();
        int mostIndices = 0;
        long now = Util.getMillis();
        dispatcher.lock();
        try {
            for (int i = 0, n = sections.size(); i < n; i++) {
                RenderSection section = sections.get(i);
                Section kept = (Section) section;
                int[] data = kept.betterMinecraftGraphics$data();
                if (kept.betterMinecraftGraphics$isChanged()) {
                    data = look(section, kept, dispatcher);
                }
                if (data.length == 0) {
                    continue;
                }
                if (data[3] != 0 && !opaqueOnly && Detail.isNeeded(data) && kept.betterMinecraftGraphics$ask()) {
                    long node = section.getSectionNode();
                    Minecraft.getInstance().levelExtractor.setSectionDirty(SectionPos.x(node), SectionPos.y(node), SectionPos.z(node));
                }
                int visibility = Float.floatToRawIntBits(section.getVisibility(now, fadeTime));
                for (int at = HEAD; at < data.length; at += LAYER) {
                    int layer = data[at] & 0xFF;
                    if (LAYERS[layer].translucent()) {
                        if (opaqueOnly) {
                            continue;
                        }
                        if (sorted) {
                            TRANSLUCENT.add(section);
                            break;
                        }
                    }
                    int storage = data[at] >> 8;
                    int key = storage * COUNT + layer;
                    if (key >= open.length) {
                        open = Arrays.copyOf(open, key * 2);
                    }
                    Group group = open[key];
                    if (group == null) {
                        group = open[key] = open(layer, storage);
                    }
                    draw(group, data, at, visibility);
                    mostIndices = Math.max(mostIndices, data[at + 5]);
                }
            }
            // Glass and water are drawn from far to near, that order has to stay
            Group group = null;
            for (int l = 0; l < COUNT; l++) {
                if (!LAYERS[l].translucent()) {
                    continue;
                }
                for (int i = TRANSLUCENT.size() - 1; i >= 0; i--) {
                    RenderSection section = TRANSLUCENT.get(i);
                    int[] data = ((Section) section).betterMinecraftGraphics$data();
                    for (int at = HEAD; at < data.length; at += LAYER) {
                        if ((data[at] & 0xFF) == l) {
                            int storage = data[at] >> 8;
                            if (group == null || group.layer != l || group.storage != storage) {
                                group = open(l, storage);
                            }
                            draw(group, data, at, Float.floatToRawIntBits(section.getVisibility(now, fadeTime)));
                            mostIndices = Math.max(mostIndices, data[at + 5]);
                        }
                    }
                }
            }
        } finally {
            dispatcher.unlock();
        }
        return finish(view, mostIndices);
    }

    private static void draw(Group group, int[] data, int at, int visibility) {
        int end = infoEnd;
        if (end + INFO > infos.length) {
            infos = Arrays.copyOf(infos, infos.length * 2);
        }
        int[] infos = Terrain.infos;
        infos[end] = data[0];
        infos[end + 1] = data[1];
        infos[end + 2] = data[2];
        infos[end + 3] = visibility;
        infos[end + 4] = data[at + 3];
        infos[end + 5] = data[at + 4];
        infoEnd = end + INFO;
        end = group.end;
        if (end + COMMAND > group.commands.length) {
            group.commands = Arrays.copyOf(group.commands, group.commands.length * 2);
        }
        int[] commands = group.commands;
        int count = data[at + 1], first = data[at + 2];
        if ((data[at + 6] | data[at + 7] | data[at + 8]) != 0) {
            long away = Detail.away(data[0], data[1], data[2]);
            if (away > (long) detail * detail || (data[3] & Detail.NEAR) != 0) {
                count -= data[at + 7] + (away > (long) plants * plants ? data[at + 8] : 0);
            } else {
                count -= data[at + 6];
                first += data[at + 6];
            }
        }
        commands[end] = count;
        commands[end + 1] = 1;
        commands[end + 2] = first;
        commands[end + 3] = 0;
        commands[end + 4] = drawn++;
        group.end = end + COMMAND;
    }

    private static Group open(int layer, int storage) {
        if (used == GROUPS.size()) {
            GROUPS.add(new Group());
        }
        Group group = GROUPS.get(used++);
        group.layer = layer;
        group.storage = storage;
        group.end = 0;
        return group;
    }

    private static ChunkSectionsToRender finish(Matrix4fc view, int mostIndices) {
        EnumMap<ChunkSectionLayer, List<ChunkSectionsToRender.GpuMultiDrawIndexedIndirect>> layers = new EnumMap<>(ChunkSectionLayer.class);
        for (ChunkSectionLayer layer : LAYERS) {
            layers.put(layer, Collections.emptyList());
        }
        GpuBufferSlice info = drawn > 0 ? upload(infos, infoEnd) : null;
        for (int i = 0; i < used; i++) {
            Group group = GROUPS.get(i);
            Storage storage = STORAGES.get(group.storage);
            ChunkSectionLayer layer = LAYERS[group.layer];
            List<ChunkSectionsToRender.GpuMultiDrawIndexedIndirect> list = layers.get(layer);
            if (list.isEmpty()) {
                list = new ArrayList<>();
                layers.put(layer, list);
            }
            list.add(new ChunkSectionsToRender.GpuMultiDrawIndexedIndirect(storage.vertexBuffer.slice(), storage.indexBuffer == null ? null : storage.indexBuffer.slice(),
                storage.indexType, upload(group.commands, group.end), group.end / COMMAND));
        }
        if (mostIndices > 0) {
            RenderSystem.getSequentialBuffer(PrimitiveTopology.QUADS).requestIndexCount(mostIndices);
        }
        GpuTextureView atlas = Minecraft.getInstance().getTextureManager().getTexture(TextureAtlas.LOCATION_BLOCKS).textureView();
        GpuBufferSlice transform = RenderSystem.getDynamicUniforms().writeTerrainTransform(view, atlas.getWidth(0), atlas.getHeight(0));
        return new ChunkSectionsToRender.DrawIndirect(transform, layers, mostIndices, info);
    }

    /** Collects everything about a section. Needed only after it or its place on the graphics card has changed. */
    private static int[] look(RenderSection section, Section kept, SectionRenderDispatcher dispatcher) {
        // First, so that a change that comes in the meantime is not missed
        kept.betterMinecraftGraphics$setChanged(false);
        SectionMesh mesh = section.getSectionMesh();
        int[] data = EMPTY;
        if (mesh instanceof Shape shape) {
            shape.betterMinecraftGraphics$setSection(kept);
            data = new int[HEAD + COUNT * LAYER];
            BlockPos origin = section.getRenderOrigin();
            data[0] = origin.getX();
            data[1] = origin.getY();
            data[2] = origin.getZ();
            data[3] = shape.betterMinecraftGraphics$missing();
            int end = HEAD;
            for (ChunkSectionLayer layer : LAYERS) {
                end = add(data, end, mesh, layer, dispatcher.chunkUberBuffers.get(layer));
            }
            data = end == HEAD && data[3] == 0 ? EMPTY : Arrays.copyOf(data, end);
        }
        kept.betterMinecraftGraphics$setData(data);
        return data;
    }

    private static int add(int[] data, int at, SectionMesh mesh, ChunkSectionLayer layer, SectionRenderDispatcher.SectionUberBuffers buffers) {
        SectionMesh.SectionDraw draw = mesh.getSectionDraw(layer);
        if (draw == null || draw.indexCount() == 0) {
            return at;
        }
        // Not there while it is still on its way to the graphics card
        TlsfAllocator.Allocation vertices = buffers.vertexBuffer().getAllocation(mesh);
        TlsfAllocator.Allocation indices = draw.hasCustomIndexBuffer() ? buffers.indexBuffer().getAllocation(mesh) : null;
        if (vertices == null || draw.hasCustomIndexBuffer() && indices == null) {
            return at;
        }
        Storage storage = new Storage(buffers.vertexBuffer().getGpuBuffer(vertices), indices == null ? null : buffers.indexBuffer().getGpuBuffer(indices), indices == null ? null : draw.indexType());
        int number = 0;
        while (number < STORAGES.size() && !same(STORAGES.get(number), storage)) {
            number++;
        }
        if (number == STORAGES.size()) {
            STORAGES.add(storage);
        }
        int texel = BindGroupLayouts.TERRAIN_VERTEX_TEXEL_FORMAT.blockSize();
        long start = vertices.getOffsetFromHeap();
        data[at] = number << 8 | layer.ordinal();
        data[at + 1] = draw.indexCount();
        data[at + 2] = indices == null ? 0 : (int) (indices.getOffsetFromHeap() / draw.indexType().bytes);
        data[at + 3] = (int) (start / texel);
        data[at + 4] = (int) ((start + (long) (draw.indexCount() / 6) * layer.vertexBufferFaceSize()) / texel);
        data[at + 5] = indices == null ? draw.indexCount() : 0;
        int[] levels = indices == null ? ((Shape) mesh).betterMinecraftGraphics$levels() : null;
        data[at + 6] = levels == null ? 0 : levels[layer.ordinal() * 3] * 6;
        data[at + 7] = levels == null ? 0 : levels[layer.ordinal() * 3 + 1] * 6;
        data[at + 8] = levels == null ? 0 : levels[layer.ordinal() * 3 + 2] * 6;
        return at + LAYER;
    }

    private static boolean same(Storage a, Storage b) {
        return a.vertexBuffer == b.vertexBuffer && a.indexBuffer == b.indexBuffer && a.indexType == b.indexType;
    }
}

package betterminecraft.graphics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mojang.blaze3d.platform.NativeImage;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;
import net.minecraft.SharedConstants;
import net.minecraft.client.model.geom.builders.UVPair;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.metadata.animation.FrameSize;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.client.resources.model.sprite.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.server.packs.resources.MultiPackResourceManager;
import net.minecraft.tags.TagLoader;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.CardinalLighting;
import net.minecraft.world.level.ColorResolver;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.lighting.LevelLightEngine;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * Puts logs next to everything, in all combinations, and looks at them from all sides. Whoever looks from outside must always see the front of
 * a face first. If the back of one comes first, there is a hole: the game does not draw backs, so one could look into the wood or through it.
 */
class JointsTest {
    private static final Map<BlockState, BlockStateModel> MODELS = new ConcurrentHashMap<>();
    private static BakedQuad.MaterialInfo wood;
    private static List<BlockState> all;

    @BeforeAll
    static void start() {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        try (var resources = new MultiPackResourceManager(PackType.SERVER_DATA, List.of(ServerPacksSource.createVanillaPackSource().fullResources()))) {
            TagLoader.loadTagsForExistingRegistries(resources, RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY)).forEach(Registry.PendingTags::apply);
        }
        NativeImage image = new NativeImage(16, 16, false);
        TextureAtlasSprite sprite = new TextureAtlasSprite(Identifier.withDefaultNamespace("blocks"), new SpriteContents(Identifier.withDefaultNamespace("block/wood"), new FrameSize(16, 16), image), 16, 16, 0, 0, 0) {
        };
        wood = new BakedQuad.MaterialInfo(sprite, ChunkSectionLayer.SOLID, null, null, null, -1, null, 0);
        all = new ArrayList<>(List.of(Blocks.AIR.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), Blocks.STONE.defaultBlockState(), Blocks.DIRT.defaultBlockState(), Blocks.GLASS.defaultBlockState(),
            Blocks.OAK_SLAB.defaultBlockState(), Blocks.OAK_SLAB.defaultBlockState().setValue(SlabBlock.TYPE, SlabType.TOP), Blocks.OAK_STAIRS.defaultBlockState(), Blocks.OAK_FENCE.defaultBlockState(),
            Blocks.COBBLESTONE_WALL.defaultBlockState(), Blocks.OAK_LEAVES.defaultBlockState(), Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true), Blocks.WATER.defaultBlockState(),
            Blocks.WALL_TORCH.defaultBlockState(), Blocks.FARMLAND.defaultBlockState()));
        for (Direction.Axis axis : Direction.Axis.values()) {
            all.add(log(Blocks.OAK_LOG, axis));
            all.add(log(Blocks.STRIPPED_OAK_LOG, axis));
            all.add(log(Blocks.SPRUCE_WOOD, axis));
        }
        assertTrue(Trees.isLog(log(Blocks.OAK_LOG, Direction.Axis.X)), "the tags of the game are there");
    }

    private static BlockState log(Block block, Direction.Axis axis) {
        return block.defaultBlockState().setValue(RotatedPillarBlock.AXIS, axis);
    }

    // ---------------------------------------------------------------- a small world

    private static final class World implements BlockAndTintGetter {
        private final Map<BlockPos, BlockState> blocks = new HashMap<>();
        /** Also what goes from one log to another over a corner. */
        private boolean branches;

        World set(int x, int y, int z, BlockState state) {
            blocks.put(new BlockPos(x, y, z), state);
            return this;
        }

        World fill(int x0, int y0, int z0, int x1, int y1, int z1, BlockState state) {
            for (BlockPos pos : BlockPos.betweenClosed(x0, y0, z0, x1, y1, z1)) {
                blocks.put(pos.immutable(), state);
            }
            return this;
        }

        @Override
        public BlockState getBlockState(BlockPos pos) {
            return blocks.getOrDefault(pos, Blocks.AIR.defaultBlockState());
        }

        @Override
        public FluidState getFluidState(BlockPos pos) {
            return getBlockState(pos).getFluidState();
        }

        @Override
        public BlockEntity getBlockEntity(BlockPos pos) {
            return null;
        }

        @Override
        public CardinalLighting cardinalLighting() {
            return CardinalLighting.DEFAULT;
        }

        @Override
        public int getBlockTint(BlockPos pos, ColorResolver color) {
            return -1;
        }

        @Override
        public LevelLightEngine getLightEngine() {
            return LevelLightEngine.EMPTY;
        }

        @Override
        public int getHeight() {
            return 384;
        }

        @Override
        public int getMinY() {
            return -64;
        }

        @Override
        public String toString() {
            Map<String, String> text = new TreeMap<>();
            blocks.forEach((pos, state) -> {
                if (!state.isAir()) {
                    text.put(pos.toShortString(), state.toString().replace("Block{minecraft:", "").replace("}", ""));
                }
            });
            return text.toString();
        }
    }

    private static BlockStateModel model(BlockState state) {
        return MODELS.computeIfAbsent(state, any -> new BlockStateModel() {
            @Override
            public void collectParts(RandomSource random, List<BlockStateModelPart> parts) {
                parts.add(new BlockStateModelPart() {
                    @Override
                    public List<BakedQuad> getQuads(Direction side) {
                        return side == null ? List.of() : List.of(new BakedQuad(new Vector3f(), new Vector3f(), new Vector3f(), new Vector3f(), UVPair.pack(0, 0), UVPair.pack(0, 0), UVPair.pack(0, 0), UVPair.pack(0, 0), side, wood));
                    }

                    @Override
                    public boolean useAmbientOcclusion() {
                        return true;
                    }

                    @Override
                    public Material.Baked particleMaterial() {
                        return null;
                    }

                    @Override
                    public int materialFlags() {
                        return 0;
                    }
                });
            }

            @Override
            public Material.Baked particleMaterial() {
                return null;
            }

            @Override
            public int materialFlags() {
                return 0;
            }
        });
    }

    // ---------------------------------------------------------------- what is drawn

    /** Triangles: nine numbers for each. */
    private static float[] draw(World world) {
        List<float[]> faces = new ArrayList<>();
        world.blocks.forEach((pos, state) -> {
            if (state.isAir() || Trees.isLeaves(state) || state.liquid() || state.is(Blocks.WALL_TORCH)) {
                return;
            }
            if (Trees.isLog(state)) {
                Trees.Shape shape = Trees.trunk(world, pos, state, model(state));
                if (shape != null) {
                    if (world.branches) {
                        for (BakedQuad quad : Trees.branches(world, pos, state, model(state)).quads()) {
                            if (Trees.level(quad) != Trees.FAR) {
                                add(faces, pos, quad.position0(), quad.position1(), quad.position2(), quad.position3());
                            }
                        }
                    }
                    for (int i = 0; i < shape.quads().size(); i++) {
                        if (shape.levels()[i] != Trees.FAR) {
                            BakedQuad quad = shape.quads().get(i);
                            add(faces, pos, quad.position0(), quad.position1(), quad.position2(), quad.position3());
                        }
                    }
                    return;
                }
            }
            for (AABB box : state.getShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).toAabbs()) {
                for (Direction side : Direction.values()) {
                    boolean out = side.getAxisDirection() == Direction.AxisDirection.POSITIVE;
                    double t = out ? box.max(side.getAxis()) : box.min(side.getAxis());
                    if (t == (out ? 1 : 0)) {
                        BlockPos next = pos.relative(side);
                        BlockState there = world.getBlockState(next);
                        if (!Trees.isOpen(world, next, there) && !Block.shouldRenderFace(state, there, side)) {
                            continue;
                        }
                    }
                    Direction.Axis a = side.getAxis() == Direction.Axis.X ? Direction.Axis.Y : side.getAxis() == Direction.Axis.Y ? Direction.Axis.Z : Direction.Axis.X;
                    Direction.Axis b = a == Direction.Axis.X ? Direction.Axis.Y : a == Direction.Axis.Y ? Direction.Axis.Z : Direction.Axis.X;
                    Vector3f[] p = new Vector3f[4];
                    for (int i = 0; i < 4; i++) {
                        int o = out ? i : 3 - i;
                        p[i] = new Vector3f();
                        p[i].setComponent(side.getAxis().ordinal(), (float) t);
                        p[i].setComponent(a.ordinal(), (float) (o == 1 || o == 2 ? box.max(a) : box.min(a)));
                        p[i].setComponent(b.ordinal(), (float) (o >= 2 ? box.max(b) : box.min(b)));
                    }
                    add(faces, pos, p[0], p[1], p[2], p[3]);
                }
            }
        });
        float[] all = new float[faces.size() * 9];
        for (int i = 0; i < faces.size(); i++) {
            System.arraycopy(faces.get(i), 0, all, i * 9, 9);
        }
        return all;
    }

    private static void add(List<float[]> faces, BlockPos at, Vector3fc a, Vector3fc b, Vector3fc c, Vector3fc d) {
        for (Vector3fc[] p : new Vector3fc[][]{{a, b, c}, {c, d, a}}) {
            float[] face = new float[9];
            for (int i = 0; i < 3; i++) {
                face[i * 3] = at.getX() + p[i].x();
                face[i * 3 + 1] = at.getY() + p[i].y();
                face[i * 3 + 2] = at.getZ() + p[i].z();
            }
            faces.add(face);
        }
    }

    // ---------------------------------------------------------------- looking at it

    /** How many of the looks end in a hole. */
    private static int holes(World world, Random random, int looks, String[] first) {
        float[] faces = draw(world);
        if (faces.length == 0) {
            return 0;
        }
        List<BlockPos> places = new ArrayList<>(world.blocks.keySet());
        places.sort(null);
        int holes = 0;
        for (int i = 0; i < looks; i++) {
            // From far away to somewhere in one of the blocks
            BlockPos aim = places.get(random.nextInt(places.size()));
            double tx = aim.getX() + random.nextDouble() * 1.04 - .02, ty = aim.getY() + random.nextDouble() * 1.04 - .02, tz = aim.getZ() + random.nextDouble() * 1.04 - .02;
            double h = random.nextDouble() * 2 - 1, w = random.nextDouble() * Math.PI * 2, r = Math.sqrt(1 - h * h);
            double dx = Math.cos(w) * r, dy = h, dz = Math.sin(w) * r;
            double ox = tx - dx * 40, oy = ty - dy * 40, oz = tz - dz * 40;
            double front = Double.MAX_VALUE, back = Double.MAX_VALUE;
            for (int f = 0; f < faces.length; f += 9) {
                double ax = faces[f], ay = faces[f + 1], az = faces[f + 2];
                double ex = faces[f + 3] - ax, ey = faces[f + 4] - ay, ez = faces[f + 5] - az, gx = faces[f + 6] - ax, gy = faces[f + 7] - ay, gz = faces[f + 8] - az;
                double px = dy * gz - dz * gy, py = dz * gx - dx * gz, pz = dx * gy - dy * gx;
                double det = ex * px + ey * py + ez * pz;
                if (Math.abs(det) < 1e-9) {
                    continue;
                }
                double sx = ox - ax, sy = oy - ay, sz = oz - az;
                double u = (sx * px + sy * py + sz * pz) / det;
                if (u < 0 || u > 1) {
                    continue;
                }
                double qx = sy * ez - sz * ey, qy = sz * ex - sx * ez, qz = sx * ey - sy * ex;
                double v = (dx * qx + dy * qy + dz * qz) / det;
                if (v < 0 || u + v > 1) {
                    continue;
                }
                double t = (gx * qx + gy * qy + gz * qz) / det;
                if (det > 0) {
                    front = Math.min(front, t);
                } else {
                    back = Math.min(back, t);
                }
            }
            if (back < front - 2e-3) {
                if (holes++ == 0 && first != null) {
                    first[0] = String.format("look at %.2f %.2f %.2f along %.2f %.2f %.2f, back %.3f, front %s", ox + dx * back, oy + dy * back, oz + dz * back, dx, dy, dz, back, front == Double.MAX_VALUE ? "none" : String.valueOf(front));
                }
            }
        }
        return holes;
    }

    private interface Maker {
        World world(int number);
    }

    private static void check(String name, int count, int looks, Maker maker) {
        AtomicInteger bad = new AtomicInteger(), seen = new AtomicInteger();
        List<String> examples = java.util.Collections.synchronizedList(new ArrayList<>());
        IntStream.range(0, count).parallel().forEach(i -> {
            World world = maker.world(i);
            String[] first = new String[1];
            int holes = holes(world, new Random(i * 31L + 5), looks, first);
            if (holes > 0) {
                seen.addAndGet(holes);
                if (bad.incrementAndGet() <= 3) {
                    examples.add(world + "\n      " + first[0]);
                }
            }
        });
        System.out.println("JOINTS " + name + ": " + count + " combinations, " + bad + " with a hole, " + seen + " of " + (long) count * looks + " looks ended in one");
        examples.forEach(example -> System.out.println("   " + example));
        assertEquals(0, bad.get(), name + ": combinations with a hole, for example " + examples);
    }

    @Test
    void theCheckItselfIsRight() {
        // Without logs everything is closed. A block without one of its sides is not
        BlockState[] others = all.stream().filter(state -> !Trees.isLog(state)).toArray(BlockState[]::new);
        check("no logs", 3000, 100, i -> random(i, 3, others));
        World world = new World().set(0, 0, 0, Blocks.OAK_PLANKS.defaultBlockState()).set(1, 0, 0, log(Blocks.OAK_LOG, Direction.Axis.Y));
        assertEquals(0, holes(world, new Random(1), 2000, null));
    }

    @Test
    void pairsOfNeighbours() {
        Block[] kinds = {Blocks.OAK_LOG, Blocks.STRIPPED_OAK_LOG, Blocks.SPRUCE_WOOD};
        int n = all.size(), pairs = 15;
        check("two neighbours", 9 * pairs * n * n, 90, i -> {
            BlockState middle = log(kinds[i % 3], Direction.Axis.values()[i / 3 % 3]);
            int rest = i / 9, pair = rest % pairs, a = 0;
            for (int left = pair; left >= 5 - a; a++) {
                left -= 5 - a;
                pair = left;
            }
            Direction one = Direction.values()[a], two = Direction.values()[a + 1 + pair];
            rest /= pairs;
            World world = new World().set(0, 0, 0, middle);
            return world.set(one.getStepX(), one.getStepY(), one.getStepZ(), all.get(rest % n)).set(two.getStepX(), two.getStepY(), two.getStepZ(), all.get(rest / n));
        });
    }

    @Test
    void allSixNeighbours() {
        for (Direction.Axis axis : Direction.Axis.values()) {
            Direction.Axis other = axis == Direction.Axis.Y ? Direction.Axis.X : Direction.Axis.Y;
            BlockState[] some = {Blocks.AIR.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), log(Blocks.OAK_LOG, axis), log(Blocks.OAK_LOG, other), Blocks.OAK_LEAVES.defaultBlockState()};
            check("six neighbours, axis " + axis, 15625, 120, i -> {
                World world = new World().set(0, 0, 0, log(Blocks.OAK_LOG, axis));
                int rest = i;
                for (Direction side : Direction.values()) {
                    world.set(side.getStepX(), side.getStepY(), side.getStepZ(), some[rest % 5]);
                    rest /= 5;
                }
                return world;
            });
        }
    }

    @Test
    void rows() {
        // Five logs in a row, with something beside, on top, below or at the end of each
        check("rows", 60000, 200, i -> {
            Random random = new Random(i);
            Direction.Axis axis = Direction.Axis.values()[i % 3];
            Direction ahead = Direction.fromAxisAndDirection(axis, Direction.AxisDirection.POSITIVE);
            World world = new World();
            Block kind = random.nextBoolean() ? Blocks.OAK_LOG : Blocks.STRIPPED_OAK_LOG;
            for (int n = 0; n < 5; n++) {
                BlockPos at = BlockPos.ZERO.relative(ahead, n);
                world.blocks.put(at, log(random.nextInt(9) == 0 ? Blocks.SPRUCE_WOOD : kind, axis));
                for (Direction side : Direction.values()) {
                    if (side.getAxis() != axis && random.nextInt(4) == 0) {
                        world.blocks.put(at.relative(side), all.get(random.nextInt(all.size())));
                    }
                }
            }
            world.blocks.put(BlockPos.ZERO.relative(ahead, -1), all.get(random.nextInt(all.size())));
            world.blocks.put(BlockPos.ZERO.relative(ahead, 5), all.get(random.nextInt(all.size())));
            return world;
        });
    }

    @Test
    void anything() {
        BlockState[] logs = all.stream().filter(Trees::isLog).toArray(BlockState[]::new);
        BlockState[] both = all.toArray(new BlockState[0]);
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y), air = Blocks.AIR.defaultBlockState(), leaves = Blocks.OAK_LEAVES.defaultBlockState();
        BlockState[] tree = {oak, oak, log(Blocks.OAK_LOG, Direction.Axis.X), log(Blocks.OAK_LOG, Direction.Axis.Z), leaves, leaves, air, air, air, Blocks.DIRT.defaultBlockState()};
        check("full of logs", 1500, 250, i -> random(i, 4, logs));
        check("full of everything", 3000, 250, i -> random(i, 4, both));
        check("trees", 6000, 250, i -> random(i, 4, tree));
    }

    private static World random(int seed, int size, BlockState[] from) {
        Random random = new Random(seed);
        World world = new World();
        for (BlockPos pos : BlockPos.betweenClosed(0, 0, 0, size - 1, size - 1, size - 1)) {
            world.blocks.put(pos.immutable(), from[random.nextInt(from.length)]);
        }
        return world;
    }

    // ---------------------------------------------------------------- one row, one outline

    private static boolean whole(World world, int x, int y, int z) {
        BlockPos pos = new BlockPos(x, y, z);
        BlockState state = world.getBlockState(pos);
        assertTrue(Trees.isLog(state), "a log at " + pos);
        return !Trees.isOpen(world, pos, state);
    }

    @Test
    void oneRowHasOneOutline() {
        BlockState[] built = all.stream().filter(state -> state.getBlock() != Blocks.OAK_LEAVES || state.getValue(LeavesBlock.PERSISTENT)).toArray(BlockState[]::new);
        for (int i = 0; i < 30000; i++) {
            Random random = new Random(i);
            Direction.Axis axis = Direction.Axis.values()[i % 3];
            Direction ahead = Direction.fromAxisAndDirection(axis, Direction.AxisDirection.POSITIVE);
            World world = new World();
            int length = 2 + random.nextInt(11);
            for (int n = 0; n < length; n++) {
                BlockPos at = BlockPos.ZERO.relative(ahead, n);
                world.blocks.put(at, log(Blocks.OAK_LOG, axis));
                for (Direction side : Direction.values()) {
                    if (side.getAxis() != axis && random.nextInt(12) == 0) {
                        world.blocks.put(at.relative(side), built[random.nextInt(built.length)]);
                    }
                }
            }
            boolean first = whole(world, 0, 0, 0);
            for (int n = 0; n < length; n++) {
                BlockPos at = BlockPos.ZERO.relative(ahead, n);
                assertEquals(first, whole(world, at.getX(), at.getY(), at.getZ()), "log " + n + " of the row in " + world);
                for (Direction side : Direction.values()) {
                    BlockState next = world.getBlockState(at.relative(side));
                    if (side.getAxis() != axis && (next.is(Blocks.OAK_PLANKS) || next.is(Blocks.STONE) || next.is(Blocks.GLASS))) {
                        assertTrue(first, "no gap beside " + next + " in " + world);
                    }
                }
            }
        }
    }

    @Test
    void whatGrewStaysRound() {
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y), leaves = Blocks.OAK_LEAVES.defaultBlockState(), dirt = Blocks.DIRT.defaultBlockState(), planks = Blocks.OAK_PLANKS.defaultBlockState();
        // A tree, one at a slope, and one with a few boards on it
        World tree = new World().fill(-2, -1, -2, 2, -1, 2, dirt).fill(-2, 3, -2, 2, 5, 2, leaves).fill(0, 0, 0, 0, 4, 0, oak);
        assertFalse(whole(tree, 0, 0, 0));
        tree.fill(1, 0, -2, 2, 1, 2, dirt);
        assertFalse(whole(tree, 0, 0, 0));
        tree.fill(-1, 2, -1, -1, 2, 1, planks);
        assertFalse(whole(tree, 0, 0, 0));
        assertFalse(whole(tree, 0, 4, 0));
        // A branch that only reaches the leaves over a corner
        BlockState lying = log(Blocks.OAK_LOG, Direction.Axis.X);
        World branch = new World().fill(0, 0, 0, 0, 6, 0, oak).fill(1, 5, 0, 2, 5, 0, lying).set(3, 6, 0, lying).fill(3, 7, -1, 5, 8, 1, leaves);
        assertFalse(whole(branch, 1, 5, 0));
        assertFalse(whole(branch, 3, 6, 0));
        // A fallen tree as the game lays it, with its stump, also one level lower
        for (int gap = 2; gap <= 3; gap++) {
            World fallen = new World().fill(-1, -1, -1, 20, -1, 1, dirt).set(0, 0, 0, oak).fill(gap, 0, 0, gap + 12, 0, 0, lying);
            assertFalse(whole(fallen, gap, 0, 0));
            assertFalse(whole(fallen, gap + 12, 0, 0));
            World lower = new World().set(0, 3, 0, oak).set(0, 2, 0, dirt).fill(gap, 0, 0, gap + 5, 0, 0, lying);
            assertFalse(whole(lower, gap + 5, 0, 0));
        }
    }

    /** Seen in worlds of the game: these were taken for something that somebody built. */
    @Test
    void bigTreesStayRound() {
        BlockState oak = log(Blocks.DARK_OAK_LOG, Direction.Axis.Y), leaves = Blocks.DARK_OAK_LEAVES.defaultBlockState(), dirt = Blocks.DIRT.defaultBlockState();
        // A thick trunk with a short piece beside it, far from the leaves
        World dark = new World().fill(0, 0, 0, 8, 0, 8, dirt).fill(3, 1, 3, 4, 8, 4, oak).fill(5, 1, 3, 5, 3, 3, oak).fill(1, 9, 1, 6, 9, 6, leaves);
        for (int y = 1; y <= 8; y++) {
            assertFalse(whole(dark, 4, y, 3), "trunk at " + y);
            assertFalse(whole(dark, 5, Math.min(y, 3), 3), "piece beside it at " + y);
        }
        // A trunk that is higher than one can see
        World high = new World().fill(3, 1, 3, 4, 28, 4, oak).fill(5, 1, 3, 5, 14, 3, oak).fill(1, 29, 1, 6, 29, 6, leaves);
        for (int y = 1; y <= 28; y++) {
            assertFalse(whole(high, 4, y, 3), "high trunk at " + y);
        }
        // The same without leaves, and low, are posts of somebody
        World posts = new World().fill(3, 1, 3, 4, 8, 4, oak).fill(5, 1, 3, 5, 3, 3, oak);
        assertTrue(whole(posts, 4, 6, 3));
        // A giant mushroom beside a tree
        World mushroom = new World().fill(0, 1, 0, 0, 6, 0, oak).fill(1, 3, 0, 1, 5, 0, Blocks.RED_MUSHROOM_BLOCK.defaultBlockState());
        assertFalse(whole(mushroom, 0, 2, 0));
        // A branch that goes off at an angle
        BlockState x = log(Blocks.OAK_LOG, Direction.Axis.X), z = log(Blocks.OAK_LOG, Direction.Axis.Z), green = Blocks.OAK_LEAVES.defaultBlockState();
        World branch = new World().fill(0, 5, 0, 0, 5, 0, x).fill(0, 5, 1, 0, 5, 1, x).fill(1, 5, 2, 1, 5, 2, z).fill(1, 6, 3, 1, 6, 3, green).fill(1, 5, 3, 1, 5, 3, green);
        assertFalse(whole(branch, 0, 5, 0));
        // A tree beside a rock, and a post beside a wall of the same stone
        World rock = new World().fill(0, 1, 0, 0, 9, 0, oak).fill(1, 1, 0, 2, 2, 1, Blocks.MOSSY_COBBLESTONE.defaultBlockState());
        assertTrue(whole(rock, 0, 5, 0));
        rock.fill(-1, 9, -1, 1, 10, 1, leaves).set(0, 9, 0, oak);
        assertFalse(whole(rock, 0, 1, 0));
        // A fallen tree with a mushroom on it
        World fallen = new World().fill(0, 0, 0, 9, 0, 0, dirt).fill(0, 1, 0, 0, 1, 0, oak).fill(2, 1, 0, 4, 1, 0, x).fill(3, 2, 0, 3, 2, 0, Blocks.RED_MUSHROOM.defaultBlockState());
        assertFalse(whole(fallen, 3, 1, 0));
        // Cherry trees: the trunk only touches its branches, with one or two of them, and with an open end on top
        BlockState up = log(Blocks.CHERRY_LOG, Direction.Axis.Y), side = log(Blocks.CHERRY_LOG, Direction.Axis.X), pink = Blocks.CHERRY_LEAVES.defaultBlockState();
        for (int branches = 1; branches <= 2; branches++) {
            World cherry = new World().fill(-3, -1, -3, 3, -1, 3, dirt).fill(0, 0, 0, 0, 7, 0, up).fill(1, 5, 0, 3, 5, 0, side).fill(4, 5, 0, 4, 8, 0, up).fill(3, 9, -1, 5, 10, 1, pink);
            if (branches == 2) {
                cherry.fill(-3, 4, 0, -1, 4, 0, side).fill(-4, 4, 0, -4, 7, 0, up).fill(-5, 8, -1, -3, 9, 1, pink);
            }
            for (int y = 0; y <= 7; y++) {
                assertFalse(whole(cherry, 0, y, 0), "cherry trunk at " + y);
            }
            assertFalse(whole(cherry, 2, 5, 0), "cherry branch");
        }
    }

    /** Trunks that go on one block beside, in every direction and at every place where they sway differently. */
    @Test
    void bentTrunksAreClosed() {
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y);
        check("bent trunks", 8 * 32, 6000, i -> {
            int d = i % 8 < 4 ? i % 8 : i % 8 + 1, x = i / 8 % 4, y = i / 32;
            World world = new World().fill(x, y, 0, x, y + 1, 0, oak).fill(x + d % 3 - 1, y + 2, d / 3 - 1, x + d % 3 - 1, y + 3, d / 3 - 1, oak);
            world.branches = true;
            return world;
        });
    }

    /** How far a log reaches at one of its ends, in 16 directions. */
    private static float[] reach(World world, int y, int end) {
        BlockPos pos = new BlockPos(0, y, 0);
        BlockState state = world.getBlockState(pos);
        Trees.Shape shape = Trees.trunk(world, pos, state, model(state));
        float[] far = new float[16];
        for (int i = 0; i < shape.quads().size(); i++) {
            if (shape.levels()[i] == Trees.FAR) {
                continue;
            }
            BakedQuad quad = shape.quads().get(i);
            for (Vector3fc p : new Vector3fc[]{quad.position0(), quad.position1(), quad.position2(), quad.position3()}) {
                for (int d = 0; d < 16 && Math.abs(p.y() - end) < .001F; d++) {
                    far[d] = Math.max(far[d], (p.x() - .5F) * (float) Math.cos(d * Math.PI / 8) + (p.z() - .5F) * (float) Math.sin(d * Math.PI / 8));
                }
            }
        }
        return far;
    }

    /** A hole is not the only thing that looks bad: no steps in the middle of a trunk. */
    @Test
    void trunksHaveNoSteps() {
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y), leaves = Blocks.OAK_LEAVES.defaultBlockState(), dirt = Blocks.DIRT.defaultBlockState();
        for (int seed = 0; seed < 4000; seed++) {
            Random random = new Random(seed);
            // Ground on two sides at most
            World slope = new World().fill(-2, -1, -2, 2, -1, 2, dirt).fill(-1, 6, -1, 1, 8, 1, leaves).fill(0, 0, 0, 0, 7, 0, oak);
            Direction one = Direction.from2DDataValue(random.nextInt(4)), two = Direction.from2DDataValue(random.nextInt(4));
            int high = random.nextInt(5), low = random.nextInt(5);
            for (int y = 0; y < 5; y++) {
                if (y < high) {
                    slope.set(one.getStepX(), y, one.getStepZ(), dirt);
                }
                if (y < low) {
                    slope.set(two.getStepX(), y, two.getStepZ(), dirt);
                }
            }
            for (int y = 0; y < 7; y++) {
                float[] below = reach(slope, y, 1), above = reach(slope, y + 1, 0);
                for (int d = 0; d < 16; d++) {
                    assertEquals(below[d], above[d], .002F, "step at " + y + " in " + slope);
                }
            }
            // A second trunk beside a part of it. Looking from the other side there is no step either
            World pair = new World().fill(-2, -1, -2, 2, -1, 2, dirt).fill(-1, 8, -1, 1, 9, 1, leaves).fill(0, 0, 0, 0, 8, 0, oak);
            int from = random.nextInt(6), to = from + random.nextInt(8 - from);
            pair.fill(1, from, 0, 1, to, 0, oak);
            for (int y = 0; y < 8; y++) {
                float[] below = reach(pair, y, 1), above = reach(pair, y + 1, 0);
                for (int d = 4; d <= 12; d++) {
                    assertEquals(below[d], above[d], .002F, "step at " + y + " in " + pair);
                }
            }
        }
    }

    @Test
    void whatSomebodyBuiltIsWhole() {
        // The frame of a house without leaves, and one below a tree with a floor on it
        BlockState up = log(Blocks.CHERRY_LOG, Direction.Axis.Y), side = log(Blocks.CHERRY_LOG, Direction.Axis.X);
        World frame = new World().fill(0, 0, 0, 0, 4, 0, up).fill(1, 4, 0, 4, 4, 0, side).fill(5, 0, 0, 5, 4, 0, up);
        assertTrue(whole(frame, 0, 2, 0));
        assertTrue(whole(frame, 5, 2, 0));
        frame.fill(1, 3, 0, 4, 3, 0, Blocks.CHERRY_PLANKS.defaultBlockState()).fill(2, 5, 0, 4, 5, 0, Blocks.CHERRY_LEAVES.defaultBlockState());
        assertTrue(whole(frame, 0, 2, 0));
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y), lying = log(Blocks.OAK_LOG, Direction.Axis.X), planks = Blocks.OAK_PLANKS.defaultBlockState();
        // A beam on two posts, free all around
        World beam = new World().fill(0, 3, 0, 8, 3, 0, lying).fill(0, 0, 0, 0, 2, 0, oak).fill(8, 0, 0, 8, 2, 0, oak);
        for (int x = 0; x <= 8; x++) {
            assertTrue(whole(beam, x, 3, 0));
        }
        // A post with a wall beside its lower half
        World post = new World().fill(0, 0, 0, 0, 5, 0, oak).fill(1, 0, 0, 4, 2, 0, planks);
        for (int y = 0; y <= 5; y++) {
            assertTrue(whole(post, 0, y, 0));
        }
        // Leaves that somebody placed do not make a tree of a beam
        beam.fill(2, 4, 0, 5, 4, 0, Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true));
        assertTrue(whole(beam, 3, 3, 0));
        // A house below a tree that grew into it
        World wall = new World().fill(0, 0, 0, 6, 3, 0, lying).fill(2, 4, 0, 6, 4, 0, planks).fill(0, 3, 1, 1, 3, 1, Blocks.OAK_LEAVES.defaultBlockState());
        assertTrue(whole(wall, 0, 3, 0));
    }

    @Test
    void aChangeReachesTheWholeRow() {
        BlockState oak = log(Blocks.OAK_LOG, Direction.Axis.Y), planks = Blocks.OAK_PLANKS.defaultBlockState(), air = Blocks.AIR.defaultBlockState();
        World post = new World().fill(4, 10, 4, 4, 21, 4, oak);
        BlockPos beside = new BlockPos(5, 11, 4);
        assertFalse(whole(post, 4, 21, 4));
        post.blocks.put(beside, planks);
        assertTrue(whole(post, 4, 21, 4));
        int[][] again = new int[1][];
        Logs.changed(post, beside, air, planks, (x0, y0, z0, x1, y1, z1) -> again[0] = new int[]{x0, y0, z0, x1, y1, z1});
        assertTrue(again[0] != null && again[0][1] == 0 && again[0][4] == 1, "the section above is prepared again");
    }
}

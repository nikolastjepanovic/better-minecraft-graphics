package betterminecraft.graphics;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.model.geom.builders.UVPair;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Vector3f;

/**
 * Trees that are not made of cubes: round trunks that get wider at the ground, branches into the leaves, and crowns of twigs.
 * The world stays the same, only the shape that is drawn depends on what is next to a block.
 */
public final class Trees {
    private static final Direction[] SIDES = Direction.values();
    private static final int MOST = 1024;
    private static final Map<BlockStateModel, Kind> KINDS = new ConcurrentHashMap<>();
    private static final Shape NOTHING = new Shape(List.of(), new float[0], new float[0], new byte[0]);

    /** Pieces that are only drawn far away (1) or only nearby (2). */
    private static final Map<BakedQuad, Integer> LEVELS = new com.google.common.collect.MapMaker().weakKeys().makeMap();
    /** Small plants (3) are not drawn where they are thinner than a point of the picture. */
    private static final Map<net.minecraft.client.renderer.texture.TextureAtlasSprite, Boolean> SMALL = new com.google.common.collect.MapMaker().weakKeys().makeMap();
    private static final java.util.regex.Pattern PLANTS = java.util.regex.Pattern.compile(".*/((short|tall)_(dry_)?grass.*|fern|large_fern.*|(tall_)?seagrass.*|dandelion|poppy|blue_orchid|allium|azure_bluet|.*_tulip"
        + "|oxeye_daisy|cornflower|lily_of_the_valley|nether_sprouts|(crimson|warped)_roots|dead_bush|pink_petals.*|wildflowers.*|leaf_litter.*|(brown|red)_mushroom)");
    public static final int FAR = 1, NEAR = 2, PLANT = 3;

    public static int level(BakedQuad quad) {
        Integer level = LEVELS.get(quad);
        if (level != null) {
            return level;
        }
        // Water and lava do not say what they are made of
        if (quad.materialInfo() == null || quad.materialInfo().sprite() == null) {
            return 0;
        }
        return SMALL.computeIfAbsent(quad.materialInfo().sprite(), sprite -> PLANTS.matcher(sprite.contents().name().getPath()).matches()) ? PLANT : 0;
    }

    private static final Map<net.minecraft.world.level.block.Block, Boolean> SMALL_BLOCKS = new ConcurrentHashMap<>();

    public static boolean isSmallPlant(BlockState state) {
        return SMALL_BLOCKS.computeIfAbsent(state.getBlock(), block -> PLANTS.matcher("/" + net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block).getPath()).matches());
    }

    /** Shapes that belong together. shade: one number for each corner, ways: the direction each corner looks to. */
    public record Shape(List<BakedQuad> quads, float[] shade, float[] ways, byte[] levels) {
    }

    /** What a block is made of, and all the shapes of it that were needed so far. */
    private record Kind(BakedQuad.MaterialInfo side, BakedQuad.MaterialInfo end, boolean worked, Map<Long, Shape> shapes) {
        Shape shape(long key, java.util.function.LongFunction<Shape> maker) {
            if (shapes.size() > MOST) {
                shapes.clear();
            }
            return shapes.computeIfAbsent(key, maker::apply);
        }
    }

    private Trees() {
    }

    public static void clear() {
        KINDS.clear();
    }

    public static boolean isLog(BlockState state) {
        return Logs.isLog(state);
    }

    /** Does this log leave something of its place open, so that others can be seen behind it? */
    public static boolean isOpen(BlockAndTintGetter level, BlockPos pos, BlockState state) {
        return Logs.isLog(state) && !Logs.isWhole(level, pos, state);
    }

    public static boolean isLeaves(BlockState state) {
        return state.getBlock() instanceof LeavesBlock;
    }

    private static Kind kind(BlockState state, BlockStateModel model) {
        Kind kind = KINDS.get(model);
        if (kind != null) {
            return kind;
        }
        List<BlockStateModelPart> parts = new ArrayList<>();
        model.collectParts(RandomSource.create(42), parts);
        boolean log = isLog(state);
        Direction.Axis axis = log ? state.getValue(RotatedPillarBlock.AXIS) : null;
        BakedQuad.MaterialInfo side = null, end = null;
        String name = "";
        for (BlockStateModelPart part : parts) {
            for (int i = 0; i <= SIDES.length; i++) {
                for (BakedQuad quad : part.getQuads(i < SIDES.length ? SIDES[i] : null)) {
                    BakedQuad.MaterialInfo material = quad.materialInfo();
                    String sprite = material.sprite().contents().name().getPath();
                    if (log && quad.direction().getAxis() == axis) {
                        end = material;
                    } else if (log || side == null || sprite.endsWith("_bush")) {
                        side = material;
                        name = sprite;
                    }
                }
            }
        }
        if (side == null) {
            return null;
        }
        kind = new Kind(side, end == null ? side : end, name.contains("stripped"), new ConcurrentHashMap<>());
        KINDS.put(model, kind);
        return kind;
    }

    // ---------------------------------------------------------------- trunks

    private static final int OPEN = 0, JOINED = 1, SOLID = 2;

    /** Ends of a trunk: closed, goes on the same way, grows out of another log, roots, goes on with another outline, goes on beside itself. */
    private static final int CLOSED = 0, ON = 1, OUT = 2, ROOTS = 3, WIDE = 4, BENT = 5;

    /** The shape of a log that grew. Without one it is a whole block, like the game draws it. */
    public static Shape trunk(BlockAndTintGetter level, BlockPos pos, BlockState state, BlockStateModel model) {
        if (Logs.isWhole(level, pos, state)) {
            return null;
        }
        Kind kind = kind(state, model);
        if (kind == null) {
            return null;
        }
        Direction.Axis axis = state.getValue(RotatedPillarBlock.AXIS);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        long key = outline(level, pos, axis, at), mine = key;
        int ends = 0;
        for (int i = 0; i < 2; i++) {
            Direction way = Direction.fromAxisAndDirection(axis, i == 0 ? Direction.AxisDirection.NEGATIVE : Direction.AxisDirection.POSITIVE);
            BlockPos there = pos.relative(way);
            BlockState next = level.getBlockState(there);
            int what = CLOSED;
            if (isLog(next)) {
                // Behind a whole block nobody sees the end. Behind another outline it would be a hole
                if (Logs.isWhole(level, there, next)) {
                    what = ON;
                } else if (next.getValue(RotatedPillarBlock.AXIS) != axis) {
                    what = OUT;
                } else {
                    long other = outline(level, there, axis, at);
                    if (Logs.isWorked(next) == kind.worked) {
                        what = other == mine ? ON : kind.worked ? CLOSED : WIDE;
                    }
                    if (what == WIDE && i == 0 && axis == Direction.Axis.Y && isAlone(mine) && isInGround(other)) {
                        what = ROOTS; // the log below stands in the ground, the roots begin on top of it
                    }
                }
            } else if (i == 0 && axis == Direction.Axis.Y && !kind.worked && isGround(next)) {
                what = ROOTS;
            } else if (axis == Direction.Axis.Y && !kind.worked && !next.canOcclude() && isBent(level, pos, state, i == 0 ? -1 : 1, at)) {
                what = BENT;
            }
            ends = ends << 3 | what;
        }
        key = key << 6 | ends;
        int column = axis == Direction.Axis.Y && !kind.worked ? (pos.getX() * 7 + pos.getZ() * 13 & 3) << 3 | pos.getY() & 7 : 0;
        key = key << 5 | column;
        return kind.shape(key, k -> makeTrunk(kind, axis, k));
    }

    private static boolean isGround(BlockState state) {
        return state.is(BlockTags.DIRT) || state.is(BlockTags.SUBSTRATE_OVERWORLD) || state.is(BlockTags.SUPPORTS_VEGETATION);
    }

    /** Trunks do not always go straight up. Nobody cut them where they go on one block beside, so there is bark. */
    private static boolean isBent(BlockAndTintGetter level, BlockPos pos, BlockState state, int dy, BlockPos.MutableBlockPos at) {
        for (int i = 0; i < 9; i++) {
            BlockState next = level.getBlockState(at.set(pos.getX() + i % 3 - 1, pos.getY() + dy, pos.getZ() + i / 3 - 1));
            if (i != 4 && next.is(state.getBlock()) && isOpen(level, at.immutable(), next)) {
                return true;
            }
        }
        return false;
    }

    /** Something around a log, open on one side at most, like at a slope. Another trunk beside it is no ground. */
    private static boolean isInGround(long outline) {
        return !isAlone(outline) && !isJoined(outline);
    }

    private static boolean isJoined(long outline) {
        return (outline >> 4 & 0x55) != 0;
    }

    /** Nothing next to it on its four sides. */
    private static boolean isAlone(long outline) {
        return (outline >> 4 & 255) == 0;
    }

    /**
     * What is around a log, and with that its outline: two bits for each side, one for each corner. A trunk that only touches the ground on one
     * or two sides stays round, otherwise it would get wider for one block in the middle.
     */
    private static long outline(BlockAndTintGetter level, BlockPos pos, Direction.Axis axis, BlockPos.MutableBlockPos at) {
        long key = axis.ordinal();
        for (int i = 0; i < 4; i++) {
            BlockState next = level.getBlockState(at.setWithOffset(pos, around(axis, i)));
            boolean log = isLog(next);
            int what = log && next.getValue(RotatedPillarBlock.AXIS) == axis ? JOINED : !log && next.canOcclude() && !isLeaves(next) ? SOLID : OPEN;
            key = key << 2 | what;
        }
        for (int i = 0; i < 4; i++) {
            Direction a = around(axis, i), b = around(axis, i + 1 & 3);
            BlockState next = level.getBlockState(at.set(pos.getX() + a.getStepX() + b.getStepX(), pos.getY() + a.getStepY() + b.getStepY(), pos.getZ() + a.getStepZ() + b.getStepZ()));
            key = key << 1 | (isLog(next) && next.getValue(RotatedPillarBlock.AXIS) == axis ? 1 : 0);
        }
        if (axis == Direction.Axis.Y && !isJoined(key) && !Logs.isWorked(level.getBlockState(pos))) {
            key &= Long.bitCount(key >> 4 & 0xAA) < 3 ? ~0xFFFL : ~0xFL;
        }
        return key;
    }

    /** The branches of a trunk: into the leaves next to it and to logs that only touch its corner. */
    public static Shape branches(BlockAndTintGetter level, BlockPos pos, BlockState state, BlockStateModel model) {
        Kind kind = kind(state, model);
        if (kind == null || kind.worked || state.getValue(RotatedPillarBlock.AXIS) != Direction.Axis.Y) {
            return NOTHING;
        }
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        BlockState up = level.getBlockState(at.setWithOffset(pos, Direction.UP));
        long key = 0;
        int hash = hash(pos.getX(), pos.getY(), pos.getZ());
        for (int i = 0; i < 4; i++) {
            Direction side = around(Direction.Axis.Y, i);
            boolean leaves = (hash >> i & 1) == 0 && isLeaves(level.getBlockState(at.setWithOffset(pos, side)));
            key = key << 1 | (leaves ? 1 : 0);
        }
        key = key << 1 | (isLeaves(up) ? 1 : 0);
        int limbs = 0;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                boolean log = false;
                if ((dx != 0 || dz != 0) && !isLog(up)) {
                    BlockState next = level.getBlockState(at.set(pos.getX() + dx, pos.getY() + 1, pos.getZ() + dz));
                    // Not to one that somebody built with
                    log = next.is(state.getBlock()) && isOpen(level, at.immutable(), next);
                }
                limbs = limbs << 1 | (log ? 1 : 0);
            }
        }
        key = key << 9 | limbs;
        if (key == 0) {
            return NOTHING;
        }
        key = 1L << 40 | key << 2 | hash >> 8 & 3;
        return kind.shape(key, k -> makeBranches(kind, k));
    }

    private static int hash(int x, int y, int z) {
        int h = x * 374761393 + y * 668265263 + z * 1274126177;
        h = (h ^ h >>> 13) * 1103515245;
        return (h ^ h >>> 16) & 0x7FFFFFFF;
    }

    /** The four sides around an axis, one after the other. */
    private static Direction around(Direction.Axis axis, int i) {
        return switch (axis) {
            case Y -> i == 0 ? Direction.EAST : i == 1 ? Direction.SOUTH : i == 2 ? Direction.WEST : Direction.NORTH;
            case X -> i == 0 ? Direction.UP : i == 1 ? Direction.SOUTH : i == 2 ? Direction.DOWN : Direction.NORTH;
            case Z -> i == 0 ? Direction.EAST : i == 1 ? Direction.UP : i == 2 ? Direction.WEST : Direction.DOWN;
        };
    }

    private static Vector3f place(Direction.Axis axis, float a, float b, float t) {
        return switch (axis) {
            case Y -> new Vector3f(a, t, b);
            case X -> new Vector3f(t, a, b);
            case Z -> new Vector3f(a, b, t);
        };
    }

    private static Shape makeTrunk(Kind kind, Direction.Axis axis, long key) {
        int column = (int) (key & 31), high = (int) (key >> 5 & 7), low = (int) (key >> 8 & 7);
        Builder to = new Builder(kind.side);
        int[] next = new int[4];
        boolean[] corner = new boolean[4];
        for (int i = 0; i < 4; i++) {
            corner[i] = (key >> 14 - i & 1) == 1;
            next[i] = (int) (key >> 21 - 2 * i & 3);
        }
        boolean alone = next[0] == OPEN && next[1] == OPEN && next[2] == OPEN && next[3] == OPEN;
        // points of the outline: a, b, looking to a, b, picture, and whether a side starts there
        List<float[]> outline = new ArrayList<>();
        int around = 12;
        if (alone) {
            for (int i = 0; i <= around; i++) {
                double w = i * Math.PI * 2 / around;
                outline.add(new float[]{(float) Math.cos(w), (float) Math.sin(w), (float) Math.cos(w), (float) Math.sin(w), i * .25F, 1});
            }
            float radius = axis == Direction.Axis.Y ? kind.worked ? .46F : .42F : .5F;
            int phase = column >> 3, y = column & 7;
            for (int level = FAR; level <= NEAR; level++) {
            to.level = level;
            int every = level == FAR ? 2 : 1;
            float[] rings = low != ROOTS ? low != WIDE && high != WIDE && low != BENT && high != BENT ? new float[]{0, 1} : level == FAR ? new float[]{0, .5F, 1} : new float[]{0, .25F, .5F, .75F, 1} : level == FAR ? new float[]{-.06F, .3F, 1} : new float[]{-.06F, .12F, .34F, .66F, 1};
            for (int r = 0; r + 1 < rings.length; r++) {
                for (int i = 0; i < around; i += every) {
                    float[] p = outline.get(i), q = outline.get(i + every);
                    Vector3f[] points = new Vector3f[4], ways = new Vector3f[4];
                    float[] shade = new float[4];
                    for (int c = 0; c < 4; c++) {
                        float[] o = c < 2 ? p : q;
                        float t = rings[c == 0 || c == 3 ? r : r + 1];
                        int step = (c < 2 ? i : i + every) % around;
                        float wide = radius;
                        if (low == ROOTS) {
                            float down = 1 - Math.clamp(t, 0, 1);
                            wide += down * down * down * root(step, around, phase);
                        }
                        // Slowly as wide as the log that it meets
                        float meet = Math.max(low == WIDE ? (1 - t) * (1 - t) : 0, high == WIDE && t > 0 ? t * t : 0);
                        wide += Math.max(0, .5F - wide) * meet;
                        wide *= low == BENT ? bent(t) : 1;
                        wide *= high == BENT ? bent(1 - t) : 1;
                        float move = kind.worked || axis != Direction.Axis.Y ? 0 : sway(y + t, phase) * (1 - meet);
                        float turn = kind.worked || axis != Direction.Axis.Y ? 0 : swing(y + t, phase) * (1 - meet);
                        points[c] = place(axis, .5F + o[0] * wide + move, .5F + o[1] * wide + turn, t);
                        ways[c] = place(axis, o[2], o[3], 0);
                        shade[c] = low == ROOTS ? .62F + .38F * Math.clamp(t * 2, 0, 1) : 1;
                    }
                    float u = i % 4 * .25F, wideU = .25F * every, v0 = 1 - Math.clamp(rings[r], 0, 1), v1 = 1 - Math.clamp(rings[r + 1], 0, 1);
                    if (axis == Direction.Axis.Y) {
                        to.add(kind.side, points, ways, shade, u, v0, u, v1, u + wideU, v1, u + wideU, v0);
                    } else {
                        to.add(kind.side, points, ways, shade, u, 1, u, 0, u + wideU, 0, u + wideU, 1);
                    }
                }
            }
            // Roots can hang over an edge, so they are closed below
            if (low == ROOTS) {
                List<float[]> foot = new ArrayList<>(List.of(new float[2]));
                for (int i = 0; i <= around; i += every) {
                    float wide = radius + root(i % around, around, phase);
                    foot.add(new float[]{outline.get(i)[0] * wide, outline.get(i)[1] * wide});
                }
                cap(to, kind.side, axis, 0, foot, 1, .5F + sway(y - .06F, phase), .5F + swing(y - .06F, phase), -.06F);
            }
            }
            to.level = 0;
            for (int e = 0; e < 2; e++) {
                int what = e == 0 ? low : high;
                if (what == ON || what == ROOTS) {
                    continue;
                }
                if (what == WIDE) {
                    cap(to, kind.side, axis, e, outline, .5F, .5F, .5F);
                    continue;
                }
                float move = kind.worked || axis != Direction.Axis.Y ? 0 : sway(y + e, phase);
                float turn = kind.worked || axis != Direction.Axis.Y ? 0 : swing(y + e, phase);
                if (what == OUT) {
                    List<float[]> moved = new ArrayList<>();
                    for (float[] o : outline) {
                        moved.add(new float[]{.5F + move + o[0] * radius, .5F + turn + o[1] * radius, o[2], o[3], o[4], o[5]});
                    }
                    into(to, kind, axis, e, moved);
                } else {
                    cap(to, what == BENT ? kind.side : kind.end, axis, e, outline, what == BENT ? radius * bent(0) : radius, .5F + move, .5F + turn);
                }
            }
            return to.finish();
        }
        for (int i = 0; i < 4; i++) {
            // The corner between side i and the next one
            int j = i + 1 & 3;
            float[] a = way(i), b = way(j);
            float ca = a[0] + b[0], cb = a[1] + b[1];
            if (next[i] == OPEN && next[j] == OPEN) {
                boolean thick = next[i + 2 & 3] == JOINED && next[j + 2 & 3] == JOINED && corner[i + 2 & 3];
                float radius = thick ? 1 : .5F;
                int steps = thick ? 6 : 3;
                for (int s = 0; s <= steps; s++) {
                    double w = s * Math.PI / 2 / steps;
                    float c = (float) Math.cos(w), d = (float) Math.sin(w);
                    float na = a[0] * c + b[0] * d, nb = a[1] * c + b[1] * d;
                    outline.add(new float[]{.5F + ca * (.5F - radius) + na * radius, .5F + cb * (.5F - radius) + nb * radius, na, nb, (thick ? i % 2 * .5F : 0) + s * .25F, s < steps ? 1 : 0});
                }
            } else {
                outline.add(new float[]{.5F + ca * .5F, .5F + cb * .5F, a[0], a[1], 0, 0});
            }
        }
        int size = outline.size();
        for (int i = 0; i < size; i++) {
            float[] p = outline.get(i), q = outline.get((i + 1) % size);
            float da = q[0] - p[0], db = q[1] - p[1], length = (float) Math.sqrt(da * da + db * db);
            if (length < .001F) {
                continue;
            }
            boolean round = p[5] == 1;
            float na = round ? 0 : db / length, nb = round ? 0 : -da / length;
            if (!round) {
                boolean hidden = false;
                for (int s = 0; s < 4; s++) {
                    hidden |= way(s)[0] == Math.round(na) && way(s)[1] == Math.round(nb) && next[s] == JOINED;
                }
                if (hidden) {
                    continue;
                }
            }
            float u0 = round ? p[4] % 1 : Math.abs(da) > .001F ? Math.min(p[0], q[0]) : Math.min(p[1], q[1]), u1 = round ? u0 + .25F : u0 + length;
            Vector3f[] points = {place(axis, p[0], p[1], 0), place(axis, p[0], p[1], 1), place(axis, q[0], q[1], 1), place(axis, q[0], q[1], 0)};
            Vector3f first = round ? place(axis, p[2], p[3], 0) : place(axis, na, nb, 0), last = round ? place(axis, q[2], q[3], 0) : first;
            to.add(kind.side, points, new Vector3f[]{first, first, last, last}, new float[]{1, 1, 1, 1}, u0, 1, u0, 0, u1, 0, u1, 1);
        }
        for (int e = 0; e < 2; e++) {
            int what = e == 0 ? low : high;
            if (what == OUT) {
                into(to, kind, axis, e, outline);
            } else if (what != ON) {
                // Where a trunk goes on, bark and not a cut
                cap(to, what == WIDE || what == BENT ? kind.side : kind.end, axis, e, outline, 1, 0, 0);
            }
        }
        return to.finish();
    }

    /** Goes on into the log that this one grows out of, thinner and thinner, so that it does not come out on its other side. */
    private static void into(Builder to, Kind kind, Direction.Axis axis, int e, List<float[]> outline) {
        float end = e == 0 ? -.5F : 1.5F, thin = .5F;
        int size = outline.size();
        List<float[]> last = new ArrayList<>();
        for (float[] p : outline) {
            last.add(new float[]{.5F + (p[0] - .5F) * thin, .5F + (p[1] - .5F) * thin});
        }
        for (int i = 0; i < size; i++) {
            int j = (i + 1) % size;
            float[] p = outline.get(i), q = outline.get(j);
            float da = q[0] - p[0], db = q[1] - p[1], length = (float) Math.sqrt(da * da + db * db);
            if (length < .001F) {
                continue;
            }
            Vector3f way = place(axis, db / length, -da / length, 0);
            Vector3f[] points = {place(axis, p[0], p[1], e), place(axis, last.get(i)[0], last.get(i)[1], end), place(axis, last.get(j)[0], last.get(j)[1], end), place(axis, q[0], q[1], e)};
            float u0 = p[5] == 1 ? p[4] % 1 : 0, u1 = Math.min(1, u0 + (p[5] == 1 ? .25F : length));
            to.add(kind.side, points, new Vector3f[]{way, way, way, way}, new float[]{1, 1, 1, 1}, u0, 1, u0, .5F, u1, .5F, u1, 1);
        }
        cap(to, kind.end, axis, e, last, 1, 0, 0, end);
    }

    /** How wide a trunk still is near an end that goes on beside itself: round like an elbow. */
    private static float bent(float t) {
        float down = 1 - t;
        return 1 - .45F * down * down * down * down;
    }

    /** A trunk is not quite straight. */
    private static float sway(float y, int phase) {
        return .055F * (float) Math.sin(y * Math.PI / 4 + phase * 1.6);
    }

    private static float swing(float y, int phase) {
        return .055F * (float) Math.sin(y * Math.PI / 2 + phase * 2.3);
    }

    /** How far a root reaches out at the ground. */
    private static float root(int step, int around, int phase) {
        return .10F + .34F * (.55F + .45F * (float) Math.cos(step * Math.PI * 2 / around * (3 + (phase & 1)) + phase * 1.7));
    }

    private static float[] way(int i) {
        return new float[]{i == 0 ? 1 : i == 2 ? -1 : 0, i == 1 ? 1 : i == 3 ? -1 : 0};
    }

    /** Closes the end of a trunk with the picture of its rings. */
    private static void cap(Builder to, BakedQuad.MaterialInfo end, Direction.Axis axis, int e, List<float[]> outline, float size, float moveA, float moveB) {
        cap(to, end, axis, e, outline, size, moveA, moveB, e);
    }

    private static void cap(Builder to, BakedQuad.MaterialInfo end, Direction.Axis axis, int e, List<float[]> outline, float size, float moveA, float moveB, float t) {
        List<float[]> points = new ArrayList<>();
        for (float[] p : outline) {
            float a = moveA + p[0] * size, b = moveB + p[1] * size;
            if (points.isEmpty() || Math.abs(points.getLast()[0] - a) + Math.abs(points.getLast()[1] - b) > .001F) {
                points.add(new float[]{a, b});
            }
        }
        int n = points.size();
        Vector3f way = place(axis, 0, 0, e == 0 ? -1 : 1);
        for (int i = 1; i + 1 < n; i += 2) {
            float[][] four = {points.get(0), points.get(i), points.get(i + 1), points.get(Math.min(i + 2, n - 1))};
            Vector3f[] places = new Vector3f[4];
            float[] uv = new float[8];
            for (int c = 0; c < 4; c++) {
                places[c] = place(axis, four[c][0], four[c][1], t);
                uv[c * 2] = Math.clamp(.5F + (four[c][0] - .5F) * .98F, 0, 1);
                uv[c * 2 + 1] = Math.clamp(.5F + (four[c][1] - .5F) * .98F, 0, 1);
            }
            to.add(end, places, new Vector3f[]{way, way, way, way}, new float[]{1, 1, 1, 1}, uv);
        }
    }

    private static Shape makeBranches(Kind kind, long key) {
        int variant = (int) (key & 3), limbs = (int) (key >> 2 & 511);
        boolean up = (key >> 11 & 1) == 1;
        Builder to = new Builder(kind.side);
        java.util.Random random = new java.util.Random(key * 31 + 7);
        for (int i = 0; i < 9; i++) {
            if ((limbs >> 8 - i & 1) == 1) {
                int dx = i / 3 - 1, dz = i % 3 - 1;
                to.level = NEAR;
                limb(to, new Vector3f(.5F, .45F, .5F), new Vector3f(.5F + dx, 1.35F, .5F + dz), .38F, .30F, 8);
                to.level = FAR;
                limb(to, new Vector3f(.5F, .45F, .5F), new Vector3f(.5F + dx, 1.35F, .5F + dz), .38F, .30F, 4);
            }
        }
        to.level = NEAR;
        for (int i = 0; i < 4; i++) {
            if ((key >> 15 - i & 1) == 1) {
                float[] w = way(i);
                float side = (random.nextFloat() - .5F) * .9F, from = .15F + .4F * random.nextFloat(), rise = .35F + .5F * random.nextFloat(), far = 1.15F + .4F * random.nextFloat();
                Vector3f a = new Vector3f(.5F + w[0] * .25F, from, .5F + w[1] * .25F);
                Vector3f b = new Vector3f(.5F + w[0] * far * .62F - w[1] * side * .4F, from + rise * .45F, .5F + w[1] * far * .62F + w[0] * side * .4F);
                Vector3f c = new Vector3f(.5F + w[0] * (far + .35F) - w[1] * side, from + rise * 1.25F, .5F + w[1] * (far + .35F) + w[0] * side);
                limb(to, a, b, .15F, .095F, 6);
                limb(to, b, c, .095F, .035F, 5);
            }
        }
        if (up && limbs == 0) {
            float side = (variant - 1.5F) * .16F;
            Vector3f top = new Vector3f(.5F + side, 1.45F, .5F - side * .6F);
            limb(to, new Vector3f(.5F, .8F, .5F), top, .34F, .13F, 8);
            limb(to, top, new Vector3f(.5F + side * 2.4F, 1.9F, .5F + side), .13F, .03F, 5);
        }
        return to.finish();
    }

    private static void limb(Builder to, Vector3f from, Vector3f end, float thick, float thin, int around) {
        Vector3f along = new Vector3f(end).sub(from);
        float length = along.length();
        along.div(length);
        Vector3f p = new Vector3f(Math.abs(along.y) > .9F ? 1 : 0, Math.abs(along.y) > .9F ? 0 : 1, 0).cross(along).normalize(), q = new Vector3f(along).cross(p);
        float v = Math.min(1, length);
        for (int i = 0; i < around; i++) {
            Vector3f[] points = new Vector3f[4], ways = new Vector3f[4];
            for (int c = 0; c < 4; c++) {
                double w = (c < 2 ? i : i + 1) * Math.PI * 2 / around;
                Vector3f way = new Vector3f(p).mul((float) Math.cos(w)).add(new Vector3f(q).mul((float) Math.sin(w)));
                boolean first = c == 0 || c == 3;
                ways[c] = way;
                points[c] = new Vector3f(way).mul(first ? thick : thin).add(first ? from : end);
            }
            float wide = Math.min(.25F, thick * 6.28F / around), u = i % 4 * .25F;
            to.add(to.side, points, ways, new float[]{.9F, .9F, .9F, .9F}, u, v, u, 0, u + wide, 0, u + wide, v);
        }
        // The ends of thick ones can look out of the trunk that they belong to
        for (int e = 0; e < 2 && thick > .36F; e++) {
            Vector3f way = new Vector3f(along).mul(e * 2 - 1);
            for (int i = 0; i + 2 < around; i += 2) {
                Vector3f[] points = new Vector3f[4];
                float[] uv = new float[8];
                for (int c = 0; c < 4; c++) {
                    double w = (c == 0 ? 0 : i + c) * Math.PI * 2 / around;
                    float a = (float) Math.cos(w), b = (float) Math.sin(w);
                    points[c] = new Vector3f(p).mul(a).add(new Vector3f(q).mul(b)).mul(e == 0 ? thick : thin).add(e == 0 ? from : end);
                    uv[c * 2] = .5F + a * .4F;
                    uv[c * 2 + 1] = .5F + b * .4F;
                }
                to.add(to.side, points, new Vector3f[]{way, way, way, way}, new float[]{.9F, .9F, .9F, .9F}, uv);
            }
        }
    }

    // ---------------------------------------------------------------- crowns

    public static Shape crown(BlockAndTintGetter level, BlockPos pos, BlockState state, BlockStateModel model) {
        Kind kind = kind(state, model);
        if (kind == null) {
            return null;
        }
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        int open = 0;
        for (Direction side : SIDES) {
            BlockState next = level.getBlockState(at.setWithOffset(pos, side));
            if (!isLeaves(next) && !next.canOcclude()) {
                open |= 1 << side.ordinal();
            }
        }
        int hash = hash(pos.getX(), pos.getY(), pos.getZ());
        if (open == 0) {
            // Behind the outermost leaves there are a few dark ones, further inside nobody can look
            boolean near = false;
            for (int i = 0; i < 12 && !near; i++) {
                int a = (i & 1) * 2 - 1, b = (i & 2) - 1, plane = i >> 2;
                BlockState next = level.getBlockState(at.set(pos.getX() + (plane == 0 ? 0 : a), pos.getY() + (plane == 1 ? 0 : plane == 0 ? a : b), pos.getZ() + (plane == 2 ? 0 : b)));
                near = !isLeaves(next) && !next.canOcclude();
            }
            if (!near) {
                return NOTHING;
            }
        }
        long key = 1L << 50 | open << 3 | hash & 7;
        return kind.shape(key, k -> makeCrown(kind, k));
    }

    private static Shape makeCrown(Kind kind, long key) {
        int variant = (int) (key & 7), open = (int) (key >> 3 & 63);
        Builder to = new Builder(kind.side);
        java.util.Random random = new java.util.Random(key * 7919 + 13);
        Vector3f out = new Vector3f();
        for (Direction side : SIDES) {
            if ((open >> side.ordinal() & 1) == 1) {
                out.add(side.getStepX(), side.getStepY(), side.getStepZ());
            }
        }
        int count = Integer.bitCount(open);
        boolean sky = (open >> Direction.UP.ordinal() & 1) == 1, ground = (open >> Direction.DOWN.ordinal() & 1) == 1;
        float light = count == 0 ? .50F : sky ? 1 : ground ? .70F : .84F;
        double spin = random.nextDouble() * 6.28;
        for (int level = NEAR; level >= FAR; level--) {
        // Far away fewer and larger twigs do, and nobody sees them from behind
        int cards = level == FAR ? count == 0 ? 1 : count < 3 ? 2 : 3 : count == 0 ? 2 : count < 3 ? 4 : 5;
        boolean oneSide = level == FAR && out.lengthSquared() > .5F;
        to.level = level;
        for (int i = 0; i < cards; i++) {
            // The pictures look into directions that are spread evenly, none of them flat along the blocks
            double h = 1 - 2 * (i + .5) / cards * .82 - .09, w = spin + i * 2.39996 + variant;
            float r = (float) Math.sqrt(1 - h * h);
            Vector3f way = new Vector3f((float) Math.cos(w) * r, (float) h, (float) Math.sin(w) * r);
            Vector3f right = new Vector3f(0, 1, .13F).cross(way).normalize();
            Vector3f top = new Vector3f(way).cross(right);
            float roll = (random.nextFloat() - .5F) * 1.3F, c = (float) Math.cos(roll), s = (float) Math.sin(roll);
            Vector3f a = new Vector3f(right).mul(c).add(new Vector3f(top).mul(s)), b = new Vector3f(top).mul(c).sub(new Vector3f(right).mul(s));
            float half = (count == 0 ? .80F : .84F) + .14F * random.nextFloat() + (level == FAR ? .10F : 0);
            // Corners of the crown move inwards, that makes it round
            float pull = count >= 3 ? -.15F : count == 2 ? -.05F : .06F;
            Vector3f middle = new Vector3f(.5F, .5F, .5F).add(new Vector3f(out).mul(pull))
                .add((random.nextFloat() - .5F) * .42F, (random.nextFloat() - .5F) * .42F, (random.nextFloat() - .5F) * .42F);
            Vector3f[] points = new Vector3f[4];
            float[] shade = new float[4];
            for (int k = 0; k < 4; k++) {
                float x = k == 0 || k == 1 ? -half : half, y = k == 0 || k == 3 ? -half : half;
                points[k] = new Vector3f(a).mul(x).add(new Vector3f(b).mul(y)).add(middle);
                shade[k] = light * Math.clamp(.80F + .22F * (points[k].y - .1F), .62F, 1);
            }
            Vector3f back = new Vector3f(way).negate();
            boolean mirror = random.nextBoolean();
            float u0 = mirror ? 1 : 0, u1 = 1 - u0;
            float[] uv = {u0, 1, u0, 0, u1, 0, u1, 1};
            if (!oneSide || way.dot(out) >= 0) {
                to.add(kind.side, points, new Vector3f[]{way, way, way, way}, shade, uv);
            }
            if (!oneSide || way.dot(out) < 0) {
                to.add(kind.side, points, new Vector3f[]{back, back, back, back}, shade, uv);
            }
        }
        }
        return to.finish();
    }

    // ---------------------------------------------------------------- pieces

    private static final class Builder {
        private final BakedQuad.MaterialInfo side;
        private final List<BakedQuad> quads = new ArrayList<>();
        /** For the pieces that are added next. */
        private int level;
        private final List<float[]> shades = new ArrayList<>(), ways = new ArrayList<>();

        private Builder(BakedQuad.MaterialInfo side) {
            this.side = side;
        }

        /** Adds one piece. It is turned over when it would look inwards. */
        void add(BakedQuad.MaterialInfo material, Vector3f[] p, Vector3f[] way, float[] shade, float... uv) {
            Vector3f normal = new Vector3f(p[2]).sub(p[0]).cross(new Vector3f(p[3]).sub(p[1]));
            Vector3f middle = new Vector3f(way[0]).add(way[2]);
            int[] order = normal.dot(middle) < 0 ? new int[]{0, 3, 2, 1} : new int[]{0, 1, 2, 3};
            long[] pictures = new long[4];
            float[] shades = new float[4], ways = new float[12];
            for (int i = 0; i < 4; i++) {
                int o = order[i];
                pictures[i] = UVPair.pack(material.sprite().getU(uv[o * 2]), material.sprite().getV(uv[o * 2 + 1]));
                shades[i] = shade[o];
                Vector3f w = way[o];
                ways[i * 3] = w.x;
                ways[i * 3 + 1] = w.y;
                ways[i * 3 + 2] = w.z;
            }
            BakedQuad quad = new BakedQuad(p[order[0]], p[order[1]], p[order[2]], p[order[3]], pictures[0], pictures[1], pictures[2], pictures[3],
                Direction.getApproximateNearest(middle.x, middle.y, middle.z), material);
            quads.add(quad);
            if (level != 0) {
                LEVELS.put(quad, level);
            }
            this.shades.add(shades);
            this.ways.add(ways);
        }

        Shape finish() {
            float[] s = new float[quads.size() * 4], w = new float[quads.size() * 12];
            for (int i = 0; i < quads.size(); i++) {
                System.arraycopy(shades.get(i), 0, s, i * 4, 4);
                System.arraycopy(ways.get(i), 0, w, i * 12, 12);
            }
            byte[] levels = new byte[quads.size()];
            for (int i = 0; i < levels.length; i++) {
                levels[i] = LEVELS.getOrDefault(quads.get(i), 0).byteValue();
            }
            return new Shape(List.copyOf(quads), s, w, levels);
        }
    }
}

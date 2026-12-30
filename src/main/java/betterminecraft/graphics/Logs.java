package betterminecraft.graphics;

import it.unimi.dsi.fastutil.longs.Long2ByteOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongArrayFIFOQueue;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.MultifaceBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Tells logs that grew from logs that somebody built with. A log that somebody built with is a whole block, like the game draws it,
 * and one row of logs is always decided as one, so that a beam or a post has the same outline from one end to the other.
 */
public final class Logs {
    /** A section only knows the blocks up to 16 blocks around itself, so nothing here looks further. */
    private static final int POST = 12, LYING = 13, BRANCH = 8, NEAR = 6, ABOVE = 3, MOST = 80;
    private static final Direction[] SIDES = Direction.values();
    private static final int NOTHING = 0, GROUND = 1, BUILT = 2;

    /** For every side of a block, whether it touches what is there. Two bits for each side. */
    private static final Map<BlockState, Integer> TOUCHES = new ConcurrentHashMap<>();
    private static final Map<Block, Boolean> WORKED = new ConcurrentHashMap<>();
    /** What is known already about the section that is being prepared. */
    private static final ThreadLocal<Known> KNOWN = ThreadLocal.withInitial(Known::new);

    private static final class Known {
        private boolean on;
        private final Long2ByteOpenHashMap whole = new Long2ByteOpenHashMap();
    }

    private Logs() {
    }

    public static void start() {
        Known known = KNOWN.get();
        known.whole.clear();
        known.on = true;
    }

    public static void finish() {
        KNOWN.get().on = false;
    }

    public static boolean isLog(BlockState state) {
        return state.getBlock() instanceof RotatedPillarBlock && state.is(BlockTags.LOGS);
    }

    /** Somebody took the bark off, so it does not grow. */
    public static boolean isWorked(BlockState state) {
        return WORKED.computeIfAbsent(state.getBlock(), block -> BuiltInRegistries.BLOCK.getKey(block).getPath().contains("stripped"));
    }

    /** Leaves that grew, not ones that somebody placed. */
    private static boolean isGrown(BlockState state) {
        return state.getBlock() instanceof LeavesBlock && !state.getValue(LeavesBlock.PERSISTENT);
    }

    /** Is this log drawn as a whole block? If not, it is round, at least where nothing is next to it. */
    public static boolean isWhole(BlockGetter level, BlockPos pos, BlockState state) {
        Known known = KNOWN.get();
        long key = pos.asLong();
        if (known.on) {
            byte before = known.whole.getOrDefault(key, (byte) -1);
            if (before != -1) {
                return before == 1;
            }
        }
        boolean whole = state.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y ? isPost(level, pos, state) : !isGrownLying(level, pos, state);
        if (known.on) {
            known.whole.put(key, (byte) (whole ? 1 : 0));
        }
        return whole;
    }

    // ---------------------------------------------------------------- upright

    private static boolean isPost(BlockGetter level, BlockPos pos, BlockState state) {
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        int low = reach(level, pos, Direction.DOWN, POST, at), high = reach(level, pos, Direction.UP, POST, at);
        boolean worked = isWorked(state), mixed = false, uneven = false;
        int leaves = 0, built = 0, branches = 0, beside = -1;
        for (int y = -low; y <= high; y++) {
            mixed |= isWorked(level.getBlockState(at.set(pos.getX(), pos.getY() + y, pos.getZ()))) != worked;
            int logs = 0;
            for (int i = 0; i < 4; i++) {
                Direction side = Direction.from2DDataValue(i);
                BlockState next = level.getBlockState(at.set(pos.getX() + side.getStepX(), pos.getY() + y, pos.getZ() + side.getStepZ()));
                if (isLog(next)) {
                    if (next.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y) {
                        logs |= 1 << i;
                    } else if (isWorked(next) || isLong(level, new BlockPos(pos.getX() + side.getStepX(), pos.getY() + y, pos.getZ() + side.getStepZ()), next)) {
                        built++;
                    } else {
                        branches++;
                    }
                } else if (isGrown(next)) {
                    leaves++;
                } else {
                    // Wood without bark does not grow out of the ground
                    int touch = touches(next, side.getOpposite());
                    if (touch == BUILT && !worked && isRock(next)) {
                        uneven = true;
                    } else {
                        built += touch == BUILT || worked && touch == GROUND ? 1 : 0;
                    }
                }
            }
            // A row of posts that are not equally high
            if (beside == -1) {
                beside = logs;
            } else if (beside != logs) {
                uneven = true;
            }
        }
        if (isGrown(level.getBlockState(at.set(pos.getX(), pos.getY() + high + 1, pos.getZ())))) {
            leaves++;
        }
        // A tree stays a tree, also with a few boards on it
        if (leaves > 0 && leaves >= built + branches) {
            return false;
        }
        // The branches of cherry trees lie at the trunk and carry the leaves, which the trunk itself never touches
        if (branches > 0 && built == 0 && !mixed && leadsToLeaves(level, pos, Direction.UP, low, high)) {
            return false;
        }
        // The trunks of big trees are not equally high everywhere, and some are too high to see their leaves from here
        return built + branches > 0 || mixed || uneven && low + high < POST && !leadsToLeaves(level, pos, Direction.UP, low, high);
    }

    /** Longer than a branch. */
    private static boolean isLong(BlockGetter level, BlockPos pos, BlockState state) {
        Direction ahead = Direction.fromAxisAndDirection(state.getValue(RotatedPillarBlock.AXIS), Direction.AxisDirection.POSITIVE);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        return reach(level, pos, ahead.getOpposite(), BRANCH, at) + reach(level, pos, ahead, BRANCH, at) + 1 > BRANCH;
    }

    /** How many logs of the same direction follow on this side. */
    private static int reach(BlockGetter level, BlockPos pos, Direction way, int most, BlockPos.MutableBlockPos at) {
        int count = 0;
        while (count < most) {
            BlockState next = level.getBlockState(at.set(pos.getX() + way.getStepX() * (count + 1), pos.getY() + way.getStepY() * (count + 1), pos.getZ() + way.getStepZ() * (count + 1)));
            if (!isLog(next) || next.getValue(RotatedPillarBlock.AXIS) != way.getAxis()) {
                break;
            }
            count++;
        }
        return count;
    }

    // ---------------------------------------------------------------- lying

    /** Branches and fallen trees. */
    private static boolean isGrownLying(BlockGetter level, BlockPos pos, BlockState state) {
        Direction.Axis axis = state.getValue(RotatedPillarBlock.AXIS);
        Direction ahead = Direction.fromAxisAndDirection(axis, Direction.AxisDirection.POSITIVE), back = ahead.getOpposite();
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        int before = reach(level, pos, back, LYING, at), after = reach(level, pos, ahead, LYING, at), length = before + after + 1;
        if (length > LYING) {
            return false;
        }
        boolean leaves = false, together = false;
        for (int i = -before; i <= after; i++) {
            int x = pos.getX() + ahead.getStepX() * i, y = pos.getY(), z = pos.getZ() + ahead.getStepZ() * i;
            if (isWorked(level.getBlockState(at.set(x, y, z)))) {
                return false;
            }
            for (Direction side : SIDES) {
                if (side.getAxis() == axis && !(side == back && i == -before) && !(side == ahead && i == after)) {
                    continue;
                }
                BlockState next = level.getBlockState(at.set(x + side.getStepX(), y + side.getStepY(), z + side.getStepZ()));
                if (isLog(next)) {
                    together |= next.getValue(RotatedPillarBlock.AXIS) == axis;
                    if (isWorked(next)) {
                        return false;
                    }
                } else if (isGrown(next)) {
                    leaves = true;
                } else if (touches(next, side.getOpposite()) == BUILT) {
                    return false;
                }
            }
        }
        if (leaves && length <= BRANCH) {
            return true;
        }
        // Logs on top of each other are a wall
        if (!together && (isFallen(level, pos, back, before, at) || isFallen(level, pos, ahead, after, at))) {
            return true;
        }
        // Branches that go off at an angle are single logs next to each other
        return (together ? length <= 2 : length <= BRANCH) && leadsToLeaves(level, pos, ahead, before, after);
    }

    /** The game puts the stump of a fallen tree two or three blocks from its end, on the ground next to it. */
    private static boolean isFallen(BlockGetter level, BlockPos pos, Direction way, int end, BlockPos.MutableBlockPos at) {
        for (int gap = 2; gap <= 3; gap++) {
            int x = pos.getX() + way.getStepX() * (end + gap), z = pos.getZ() + way.getStepZ() * (end + gap);
            for (int y = pos.getY() - 1; y <= pos.getY() + 5; y++) {
                BlockState stump = level.getBlockState(at.set(x, y, z));
                if (isLog(stump) && stump.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y && !isWorked(stump)
                    && !isLog(level.getBlockState(at.set(x, y + 1, z))) && !isLog(level.getBlockState(at.set(x, y - 1, z)))) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Follows the logs that touch this row, also over corners, until there are leaves. */
    private static boolean leadsToLeaves(BlockGetter level, BlockPos pos, Direction ahead, int before, int after) {
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        LongOpenHashSet seen = new LongOpenHashSet();
        LongArrayFIFOQueue next = new LongArrayFIFOQueue();
        for (int i = -before; i <= after; i++) {
            long one = BlockPos.asLong(pos.getX() + ahead.getStepX() * i, pos.getY() + ahead.getStepY() * i, pos.getZ() + ahead.getStepZ() * i);
            seen.add(one);
            next.enqueue(one);
        }
        int x0 = pos.getX() - ahead.getStepX() * before - NEAR, x1 = pos.getX() + ahead.getStepX() * after + NEAR;
        int z0 = pos.getZ() - ahead.getStepZ() * before - NEAR, z1 = pos.getZ() + ahead.getStepZ() * after + NEAR;
        boolean up = ahead.getAxis() == Direction.Axis.Y;
        int y0 = pos.getY() - (up ? before + ABOVE : NEAR), y1 = pos.getY() + (up ? after + ABOVE : NEAR);
        while (!next.isEmpty()) {
            long one = next.dequeueLong();
            int x = BlockPos.getX(one), y = BlockPos.getY(one), z = BlockPos.getZ(one);
            for (int dx = -1; dx <= 1; dx++) {
                for (int dy = -1; dy <= 1; dy++) {
                    for (int dz = -1; dz <= 1; dz++) {
                        BlockState state = level.getBlockState(at.set(x + dx, y + dy, z + dz));
                        if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) == 1 && isGrown(state)) {
                            return true;
                        }
                        if (x + dx < x0 || x + dx > x1 || z + dz < z0 || z + dz > z1 || y + dy < y0 || y + dy > y1 || !isLog(state) || isWorked(state)) {
                            continue;
                        }
                        if (seen.size() < MOST && seen.add(at.asLong())) {
                            next.enqueue(at.asLong());
                        }
                    }
                }
            }
        }
        return false;
    }

    // ---------------------------------------------------------------- what is next to a log

    /** Does this block reach the given side of itself, and is it something that somebody built? */
    private static int touches(BlockState state, Direction side) {
        return TOUCHES.computeIfAbsent(state, Logs::allTouches) >> side.ordinal() * 2 & 3;
    }

    private static int allTouches(BlockState state) {
        if (state.isAir() || state.liquid() || state.canBeReplaced() || state.getBlock() instanceof LeavesBlock || state.getBlock() instanceof MultifaceBlock || state.getBlock() instanceof VegetationBlock || state.getBlock() instanceof SnowLayerBlock) {
            return NOTHING;
        }
        int what = isNatural(state) ? GROUND : BUILT;
        VoxelShape shape = state.getShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
        if (shape.isEmpty()) {
            return NOTHING;
        }
        AABB box = shape.bounds();
        // Carpets and plates only lie on the floor
        if (box.maxY < .2) {
            return NOTHING;
        }
        int all = 0;
        for (Direction side : SIDES) {
            boolean there = side.getAxisDirection() == Direction.AxisDirection.POSITIVE ? box.max(side.getAxis()) > .999 : box.min(side.getAxis()) < .001;
            if (there) {
                all |= what << side.ordinal() * 2;
            }
        }
        return all;
    }

    /** Trees grow beside it, and people build with it. */
    private static boolean isRock(BlockState state) {
        return state.is(BlockTags.BASE_STONE_OVERWORLD) || state.is(Blocks.MOSSY_COBBLESTONE);
    }

    /** Ground, and what grows on trees. */
    private static boolean isNatural(BlockState state) {
        return state.is(BlockTags.SUPPORTS_VEGETATION) || state.is(BlockTags.SAND) || state.is(BlockTags.SNOW) || state.is(BlockTags.NYLIUM) || state.is(BlockTags.WART_BLOCKS)
            || state.is(Blocks.BEE_NEST) || state.is(Blocks.SHROOMLIGHT) || state.is(Blocks.GRAVEL) || state.is(Blocks.DIRT_PATH) || state.is(Blocks.COCOA) || state.is(Blocks.CREAKING_HEART)
            || state.is(Blocks.MANGROVE_ROOTS) || state.is(Blocks.MUDDY_MANGROVE_ROOTS) || state.is(Blocks.CLAY) || state.is(Blocks.PODZOL) || state.is(Blocks.MYCELIUM)
            || state.is(Blocks.RED_MUSHROOM_BLOCK) || state.is(Blocks.BROWN_MUSHROOM_BLOCK) || state.is(Blocks.MUSHROOM_STEM)
            || state.is(Blocks.BAMBOO) || state.is(Blocks.MELON) || state.is(Blocks.PUMPKIN);
    }

    // ---------------------------------------------------------------- changes

    /** The sections that a log belongs to, prepared again when something far along its row changes. */
    public interface Again {
        void sections(int x0, int y0, int z0, int x1, int y1, int z1);
    }

    /** Something changed here: a whole row of logs may look different now, not only the ones next to it. */
    public static void changed(BlockGetter level, BlockPos pos, BlockState before, BlockState now, Again again) {
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos(), other = new BlockPos.MutableBlockPos();
        int[] box = {pos.getX(), pos.getY(), pos.getZ(), pos.getX(), pos.getY(), pos.getZ()};
        boolean logs = isLog(before) || isLog(now), near = logs || isGrown(before) || isGrown(now);
        if (isLog(before)) {
            along(level, pos, before.getValue(RotatedPillarBlock.AXIS), box, other);
        }
        for (int i = -1; i < SIDES.length; i++) {
            BlockState next = level.getBlockState(i < 0 ? at.set(pos) : at.setWithOffset(pos, SIDES[i]));
            if (isLog(next)) {
                along(level, at, next.getValue(RotatedPillarBlock.AXIS), box, other);
                logs = true;
            }
        }
        // Branches and trunks look for leaves over a few corners
        if (near && logs) {
            include(box, pos.getX() - NEAR - 1, pos.getY() - NEAR - 1, pos.getZ() - NEAR - 1);
            include(box, pos.getX() + NEAR + 1, pos.getY() + NEAR + 1, pos.getZ() + NEAR + 1);
        }
        int[] sections = new int[6];
        for (int i = 0; i < 6; i++) {
            sections[i] = SectionPos.blockToSectionCoord(box[i] + (i < 3 ? -1 : 1));
        }
        int x = SectionPos.blockToSectionCoord(pos.getX()), y = SectionPos.blockToSectionCoord(pos.getY()), z = SectionPos.blockToSectionCoord(pos.getZ());
        if (sections[0] != x || sections[1] != y || sections[2] != z || sections[3] != x || sections[4] != y || sections[5] != z) {
            again.sections(sections[0], sections[1], sections[2], sections[3], sections[4], sections[5]);
        }
    }

    private static void along(BlockGetter level, BlockPos pos, Direction.Axis axis, int[] box, BlockPos.MutableBlockPos at) {
        for (Direction way : SIDES) {
            if (way.getAxis() == axis) {
                int far = reach(level, pos, way, LYING, at);
                include(box, pos.getX() + way.getStepX() * far, pos.getY() + way.getStepY() * far, pos.getZ() + way.getStepZ() * far);
            }
        }
    }

    private static void include(int[] box, int x, int y, int z) {
        box[0] = Math.min(box[0], x);
        box[1] = Math.min(box[1], y);
        box[2] = Math.min(box[2], z);
        box[3] = Math.max(box[3], x);
        box[4] = Math.max(box[4], y);
        box[5] = Math.max(box[5], z);
    }
}

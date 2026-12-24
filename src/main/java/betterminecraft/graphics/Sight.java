package betterminecraft.graphics;

import java.util.Arrays;
import java.util.BitSet;
import java.util.EnumSet;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.chunk.SectionMesh;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher.RenderSection;
import net.minecraft.client.renderer.chunk.VisibilitySet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Decides which caves have to be prepared at all. The game only asks whether there is some way through the air to a section.
 * Here a straight look from the camera has to fit through all the openings on that way. Glass, water and holes count as open,
 * so everything that can be seen is still there, and what is hidden is prepared when the camera comes closer or somebody digs.
 */
public final class Sight {
    private static final Direction[] SIDES = Direction.values();
    /** x, y or z, for each side. */
    private static final int[] AXIS = {1, 1, 2, 2, 0, 0};
    /** The two directions along a side, for each axis. */
    private static final int[] FIRST = {1, 0, 0}, SECOND = {2, 2, 1};
    private static final int WHOLE = 16 << 16 | 16 << 24;
    /** For each connected space in a section: a bit for each side it touches, then where it touches each side. */
    private static final int SPACE = 7;
    public static final int[] OPEN = {63, WHOLE, WHOLE, WHOLE, WHOLE, WHOLE, WHOLE};
    public static final int[] CLOSED = {};
    /** The camera may be this much further than when it was last looked at. */
    private static final double MARGIN = 8;
    /** So many sections in every direction are always prepared like the game does it. */
    private static final int CLOSE = 2;
    /** Hills that cannot be seen from a cave still throw shadows on what can be seen near them. */
    private static final int SHADOWS = 6;

    private static volatile boolean deep;
    private static volatile ClientLevel surfaceLevel;
    private static final ConcurrentHashMap<Long, Long> SURFACE = new ConcurrentHashMap<>();



    private Sight() {
    }

    /** Implemented by what the game knows about the openings of a section, and by its shape. */
    public interface Openings {
        int[] betterMinecraftGraphics$openings();

        void betterMinecraftGraphics$setOpenings(int[] openings);
    }

    /** Implemented by a step of the search. */
    public interface Step {
        Seen betterMinecraftGraphics$seen();
    }

    /** What can be seen through each side of a section. */
    public static final class Seen {
        private boolean all;
        private int sides;
        private final float[] windows = new float[24];
        private int hidden;
        public boolean done;

        public boolean isNeeded() {
            return all || sides != 0 || hidden <= SHADOWS;
        }

        /** From here everything can be seen. */
        public void start() {
            all = true;
            hidden = 0;
        }

        /** True when more can be seen than before. */
        private boolean add(Pass pass) {
            if (pass.all) {
                boolean more = !all;
                all = true;
                hidden = 0;
                return more;
            }
            if (pass.empty) {
                hidden = sides == 0 && !all ? hidden == 0 ? pass.hidden : Math.min(hidden, pass.hidden) : 0;
                return false;
            }
            hidden = 0;
            int at = pass.side * 4;
            if ((sides & 1 << pass.side) == 0) {
                sides |= 1 << pass.side;
                System.arraycopy(pass.window, 0, windows, at, 4);
                return true;
            }
            boolean more = false;
            for (int i = 0; i < 4; i++) {
                float old = windows[at + i], now = i < 2 ? Math.min(old, pass.window[i]) : Math.max(old, pass.window[i]);
                more |= Math.abs(now - old) > .05F;
                windows[at + i] = now;
            }
            return more;
        }
    }

    /** One search: where the camera is, and what has just been found out about the next section. */
    public static final class Pass {
        private final double[] low = new double[3], high = new double[3];
        private final int x, y, z;
        private boolean all, empty;
        private int side, hidden;
        private final float[] window = new float[4], entry = new float[4], out = new float[4];

        public Pass(Vec3 camera) {
            // The game searches again whenever the camera gets into another cube of 8 blocks
            double[] at = {camera.x, camera.y, camera.z};
            for (int i = 0; i < 3; i++) {
                low[i] = Math.floor(at[i] / 8) * 8 - MARGIN;
                high[i] = low[i] + 8 + 2 * MARGIN;
            }
            x = SectionPos.blockToSectionCoord(camera.x);
            y = SectionPos.blockToSectionCoord(camera.y);
            z = SectionPos.blockToSectionCoord(camera.z);
        }

        /** Looks from one section into the next one. */
        public void look(Seen seen, RenderSection from, RenderSection to, Direction direction) {
            long node = to.getSectionNode();
            int tx = SectionPos.x(node), ty = SectionPos.y(node), tz = SectionPos.z(node);
            all = true;
            empty = false;
            hidden = 0;
            side = direction.ordinal() ^ 1;
            if (Math.abs(tx - x) <= CLOSE && Math.abs(ty - y) <= CLOSE && Math.abs(tz - z) <= CLOSE) {
                return;
            }
            boolean under = isUnder(tx, ty, tz);
            if (!under && !deep) {
                return;
            }
            all = false;
            if (window(seen, from, direction.ordinal())) {
                return;
            }
            empty = true;
            hidden = seen.hidden + 1;
            if (under) {
                hidden = SHADOWS + 1;
            }
        }

        public boolean arrive(Seen seen) {
            return seen.add(this);
        }

        private boolean window(Seen seen, RenderSection from, int exit) {
            int[] openings = openings(from.getSectionMesh());
            long node = from.getSectionNode();
            double[] origin = {SectionPos.x(node) << 4, SectionPos.y(node) << 4, SectionPos.z(node) << 4};
            boolean inside = seen.all;
            for (int i = 0; i < 3 && inside; i++) {
                inside = low[i] < origin[i] + 16 && high[i] > origin[i];
            }
            window[0] = window[1] = 99;
            window[2] = window[3] = -99;
            for (int space = 0; space < openings.length; space += SPACE) {
                int sides = openings[space];
                if ((sides & 1 << exit) == 0) {
                    continue;
                }
                int door = openings[space + 1 + exit];
                if (inside) {
                    widen(0, 0, 16, 16, door);
                    continue;
                }
                for (int s = 0; s < 6; s++) {
                    if (s == exit || (sides & 1 << s) == 0) {
                        continue;
                    }
                    int a = AXIS[s];
                    if ((s & 1) == 0 ? low[a] >= origin[a] : high[a] <= origin[a] + 16) {
                        continue; // the camera is on the other side
                    }
                    int hole = openings[space + 1 + s];
                    entry[0] = hole & 0xFF;
                    entry[1] = hole >> 8 & 0xFF;
                    entry[2] = hole >> 16 & 0xFF;
                    entry[3] = hole >>> 24;
                    if (!seen.all) {
                        if ((seen.sides & 1 << s) == 0) {
                            continue;
                        }
                        entry[0] = Math.max(entry[0], seen.windows[s * 4]);
                        entry[1] = Math.max(entry[1], seen.windows[s * 4 + 1]);
                        entry[2] = Math.min(entry[2], seen.windows[s * 4 + 2]);
                        entry[3] = Math.min(entry[3], seen.windows[s * 4 + 3]);
                        if (entry[0] >= entry[2] || entry[1] >= entry[3]) {
                            continue;
                        }
                    }
                    if (through(s, exit, origin)) {
                        widen(out[0], out[1], out[2], out[3], door);
                    }
                }
            }
            return window[0] < window[2] && window[1] < window[3];
        }

        private void widen(float u0, float v0, float u1, float v1, int door) {
            u0 = Math.max(u0 - .1F, door & 0xFF);
            v0 = Math.max(v0 - .1F, door >> 8 & 0xFF);
            u1 = Math.min(u1 + .1F, door >> 16 & 0xFF);
            v1 = Math.min(v1 + .1F, door >>> 24);
            if (u0 < u1 && v0 < v1) {
                window[0] = Math.min(window[0], u0);
                window[1] = Math.min(window[1], v0);
                window[2] = Math.max(window[2], u1);
                window[3] = Math.max(window[3], v1);
            }
        }

        /** Where looks through the entry can leave through another side. All numbers are too generous rather than too strict. */
        private boolean through(int s, int exit, double[] origin) {
            int a = AXIS[s], b = AXIS[exit];
            double plane = origin[a] + ((s & 1) == 0 ? 0 : 16);
            double near = (s & 1) == 0 ? plane - high[a] : low[a] - plane, far = (s & 1) == 0 ? plane - low[a] : high[a] - plane;
            if (near < 1) {
                out[0] = out[1] = 0;
                out[2] = out[3] = 16;
                return true;
            }
            if (a == b) {
                for (int i = 0; i < 2; i++) {
                    int t = i == 0 ? FIRST[a] : SECOND[a];
                    out[i] = (float) lowest(entry[i], origin[t], t, 16, near, far);
                    out[i + 2] = (float) highest(entry[i + 2], origin[t], t, 16, near, far);
                }
                return true;
            }
            // Around a corner: how far it has to go before it reaches the side
            int ub = FIRST[a] == b ? 0 : 1;
            double start;
            if ((exit & 1) == 1) {
                double rise = origin[b] + entry[ub + 2] - low[b];
                start = entry[ub + 2] >= 16 ? 0 : rise <= 0 ? 99 : (16 - entry[ub + 2]) * near / rise;
            } else {
                double fall = high[b] - origin[b] - entry[ub];
                start = entry[ub] <= 0 ? 0 : fall <= 0 ? 99 : entry[ub] * near / fall;
            }
            if (start >= 16) {
                return false;
            }
            int t = 3 - a - b, ut = 1 - ub;
            double least = Math.min(entry[ut], lowest(entry[ut], origin[t], t, 16, near, far));
            double most = Math.max(entry[ut + 2], highest(entry[ut + 2], origin[t], t, 16, near, far));
            double from = (s & 1) == 0 ? start : 0, to = (s & 1) == 0 ? 16 : 16 - start;
            int k = FIRST[b] == a ? 0 : 1;
            out[k] = (float) from;
            out[k + 2] = (float) to;
            out[1 - k] = (float) least;
            out[3 - k] = (float) most;
            return true;
        }

        private double highest(double edge, double origin, int axis, double way, double near, double far) {
            double rise = origin + edge - low[axis];
            return edge + rise * way / (rise > 0 ? near : far);
        }

        private double lowest(double edge, double origin, int axis, double way, double near, double far) {
            double rise = origin + edge - high[axis];
            return edge + rise * way / (rise < 0 ? near : far);
        }
    }

    private static int[] openings(SectionMesh mesh) {
        int[] openings = mesh instanceof Openings known ? known.betterMinecraftGraphics$openings() : null;
        return openings == null ? OPEN : openings;
    }

    /** Once per frame. True when the camera went into the dark or came out of it. */
    public static boolean camera(Vec3 at) {
        ClientLevel level = Minecraft.getInstance().level;
        boolean now = level != null && level.dimensionType().hasSkyLight() && level.getBrightness(LightLayer.SKY, BlockPos.containing(at)) == 0
            && isUnder(SectionPos.blockToSectionCoord(at.x), SectionPos.blockToSectionCoord(at.y), SectionPos.blockToSectionCoord(at.z));
        boolean changed = now != deep;
        deep = now;
        return changed;
    }

    /** Is the whole section lower than the ground everywhere around it? Remembered for a few seconds. */
    private static boolean isUnder(int x, int y, int z) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null) {
            return false;
        }
        if (surfaceLevel != level || SURFACE.size() > 20_000) {
            SURFACE.clear();
            surfaceLevel = level;
        }
        long key = ChunkPos.pack(x, z), now = level.getGameTime();
        Long known = SURFACE.get(key);
        if (known == null || now < known >> 16 || now - (known >> 16) > 60 + (x * 31 + z * 17 & 63)) {
            LevelChunk chunk = level.getChunkSource().getChunk(x, z, ChunkStatus.FULL, false);
            if (chunk == null) {
                return false;
            }
            int lowest = Short.MAX_VALUE;
            for (int i = 0; i < 64; i++) {
                lowest = Math.min(lowest, chunk.getHeight(Heightmap.Types.MOTION_BLOCKING, (i & 7) * 2 + 1, (i >> 3) * 2 + 1));
            }
            SURFACE.put(key, known = now << 16 | lowest & 0xFFFF);
        }
        return (y << 4) + 16 <= (short) (long) known;
    }

    /** Finds the connected spaces of a section, and tells the game about them as well. */
    public static VisibilitySet spaces(BitSet opaque, int empty) {
        VisibilitySet all = new VisibilitySet();
        int[] found;
        if (4096 - empty < 256) {
            all.setAll(true);
            found = OPEN;
        } else if (empty == 0) {
            all.setAll(false);
            found = CLOSED;
        } else {
            found = CLOSED;
            int[] stack = new int[4096];
            for (int start = 0; start < 4096; start++) {
                int sx = start & 15, sz = start >> 4 & 15, sy = start >> 8;
                if (sx != 0 && sx != 15 && sy != 0 && sy != 15 && sz != 0 && sz != 15 || opaque.get(start)) {
                    continue;
                }
                int[] space = {0, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF};
                int end = 0;
                stack[end++] = start;
                opaque.set(start);
                while (end > 0) {
                    int i = stack[--end], x = i & 15, z = i >> 4 & 15, y = i >> 8;
                    if (y == 0) touch(space, 0, x, z); else end = go(opaque, stack, end, i - 256);
                    if (y == 15) touch(space, 1, x, z); else end = go(opaque, stack, end, i + 256);
                    if (z == 0) touch(space, 2, x, y); else end = go(opaque, stack, end, i - 16);
                    if (z == 15) touch(space, 3, x, y); else end = go(opaque, stack, end, i + 16);
                    if (x == 0) touch(space, 4, y, z); else end = go(opaque, stack, end, i - 1);
                    if (x == 15) touch(space, 5, y, z); else end = go(opaque, stack, end, i + 1);
                }
                EnumSet<Direction> sides = EnumSet.noneOf(Direction.class);
                for (Direction side : SIDES) {
                    if ((space[0] & 1 << side.ordinal()) != 0) {
                        sides.add(side);
                    }
                }
                all.add(sides);
                if (sides.size() > 1) {
                    found = Arrays.copyOf(found, found.length + SPACE);
                    System.arraycopy(space, 0, found, found.length - SPACE, SPACE);
                }
            }
        }
        ((Openings) all).betterMinecraftGraphics$setOpenings(found);
        return all;
    }

    private static int go(BitSet opaque, int[] stack, int end, int next) {
        if (!opaque.get(next)) {
            opaque.set(next);
            stack[end++] = next;
        }
        return end;
    }

    private static void touch(int[] space, int side, int u, int v) {
        space[0] |= 1 << side;
        int old = space[side + 1];
        space[side + 1] = Math.min(old & 0xFF, u) | Math.min(old >> 8 & 0xFF, v) << 8 | Math.max(old >> 16 & 0xFF, u + 1) << 16 | Math.max(old >>> 24, v + 1) << 24;
    }
}

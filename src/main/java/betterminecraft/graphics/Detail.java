package betterminecraft.graphics;

import net.minecraft.core.SectionPos;

/** What is far away is only prepared the way it looks from there. The rest follows when the camera comes closer. */
public final class Detail {
    /** Twigs and round trunks that are only drawn nearby, and plants that are too small to see from far away. */
    public static final int NEAR = 1, PLANTS = 2;
    /** It is ready this many blocks before it is needed. */
    private static final int EARLY = 32;
    /** So that it is not prepared twice when the camera moves back and forth. */
    private static final int SPARE = 16;
    /** What to leave out of the section that is being prepared, and what really was left out. */
    private static final ThreadLocal<int[]> NOW = ThreadLocal.withInitial(() -> new int[2]);

    private Detail() {
    }

    /** Implemented by a section that has just been prepared. */
    public interface Result {
        int betterMinecraftGraphics$missing();

        void betterMinecraftGraphics$setMissing(int missing);
    }

    public static void start(SectionPos section) {
        long away = away(section.minBlockX(), section.minBlockY(), section.minBlockZ());
        int[] now = NOW.get();
        now[0] = (isFurther(away, Terrain.detail + EARLY + SPARE) ? NEAR : 0) | (isFurther(away, Terrain.plants + EARLY + SPARE) ? PLANTS : 0);
        now[1] = 0;
    }

    public static int finish() {
        int[] now = NOW.get();
        now[0] = 0;
        return now[1];
    }

    public static boolean withoutNear() {
        return (NOW.get()[0] & NEAR) != 0;
    }

    public static boolean withoutPlants() {
        return (NOW.get()[0] & PLANTS) != 0;
    }

    public static void leftOut(int what) {
        NOW.get()[1] |= what;
    }

    /** Is the camera so close that something missing will be needed soon? */
    static boolean isNeeded(int[] data) {
        long away = away(data[0], data[1], data[2]);
        return (data[3] & NEAR) != 0 && !isFurther(away, Terrain.detail + EARLY) || (data[3] & PLANTS) != 0 && !isFurther(away, Terrain.plants + EARLY);
    }

    static long away(int x, int y, int z) {
        long dx = x + 8 - Terrain.cameraX, dy = y + 8 - Terrain.cameraY, dz = z + 8 - Terrain.cameraZ;
        return dx * dx + dy * dy + dz * dz;
    }

    private static boolean isFurther(long away, long distance) {
        return away > distance * distance;
    }
}

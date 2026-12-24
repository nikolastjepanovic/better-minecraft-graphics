package betterminecraft.graphics;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.commands.GpuQueryPool;
import com.mojang.renderpearl.api.commands.RenderPass;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.OptionalLong;

/** How long the graphics card needs for each step. Only for development: does nothing without -Dbmg.timer=true. */
public final class Timer {
    private static final int MARKS = 48;
    private static final int FRAMES = 6;
    private static GpuQueryPool pool;
    private static final List<List<String>> NAMES = new ArrayList<>();
    private static final Map<String, List<Double>> TIMES = new LinkedHashMap<>();
    private static int frame;
    private static boolean on;

    private Timer() {
    }

    public static synchronized void nextFrame() {
        boolean wanted = Boolean.getBoolean("bmg.timer");
        if (!wanted) {
            on = false;
            return;
        }
        if (pool == null) {
            pool = RenderSystem.getDevice().createTimestampQueryPool(MARKS * FRAMES);
            for (int i = 0; i < FRAMES; i++) {
                NAMES.add(new ArrayList<>());
            }
        }
        if (!on) {
            TIMES.clear();
            NAMES.forEach(List::clear);
            on = true;
        }
        frame = (frame + 1) % FRAMES;
        List<String> names = NAMES.get(frame);
        if (names.size() > 1) {
            OptionalLong[] values = pool.getValues(frame * MARKS, names.size());
            if (Arrays.stream(values).allMatch(OptionalLong::isPresent)) {
                double unit = RenderSystem.getDevice().getDeviceInfo().timestampPeriod() / 1e6;
                for (int i = 1; i < names.size(); i++) {
                    TIMES.computeIfAbsent(names.get(i), n -> new ArrayList<>()).add((values[i].getAsLong() - values[i - 1].getAsLong()) * unit);
                }
                TIMES.computeIfAbsent("all", n -> new ArrayList<>()).add((values[names.size() - 1].getAsLong() - values[0].getAsLong()) * unit);
            }
        }
        names.clear();
        mark("start");
    }

    /** Everything since the mark before belongs to this name. */
    public static void mark(String name) {
        if (on && NAMES.get(frame).size() < MARKS) {
            RenderSystem.getDevice().createCommandEncoder().writeTimestamp(pool, frame * MARKS + NAMES.get(frame).size());
            NAMES.get(frame).add(name);
        }
    }

    public static void mark(String name, RenderPass pass) {
        if (on && NAMES.get(frame).size() < MARKS) {
            pass.writeTimestamp(pool, frame * MARKS + NAMES.get(frame).size());
            NAMES.get(frame).add(name);
        }
    }

    /** The fastest frames were not disturbed by other programs, so their times are the real ones. */
    public static synchronized String report() {
        StringBuilder text = new StringBuilder();
        TIMES.forEach((name, list) -> {
            double[] sorted = list.stream().mapToDouble(d -> d).sorted().toArray();
            text.append(String.format(java.util.Locale.ROOT, "%s %.2f/%.2f  ", name, sorted[sorted.length / 30], sorted[sorted.length / 2]));
        });
        TIMES.clear();
        return text.toString();
    }
}

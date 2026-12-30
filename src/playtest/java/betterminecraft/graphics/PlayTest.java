package betterminecraft.graphics;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.TimeUnit;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.player.ChatVisiblity;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

/** Builds joints of blocks in the real game and takes pictures of them. Run it with "gradlew playTest". */
public class PlayTest implements ClientModInitializer {
    private static final int GROUND = 200;
    private Minecraft client;

    /** A small building, and from where to look at it. */
    private record Scene(String name, List<String> blocks, double[][] eyes) {
    }

    @Override
    public void onInitializeClient() {
        Thread thread = new Thread(() -> {
            try {
                client = Minecraft.getInstance();
                pause(1000);
                waitFor("the game to load", 240, () -> onClient(() -> client.gui.screen() != null && client.gui.overlay() == null));
                boolean trees = "trees".equals(System.getenv("PLAYTEST_PART"));
                onClient(() -> {
                    client.createWorldOpenFlows().createFreshLevel("joints", new LevelSettings("joints", GameType.CREATIVE,
                            new LevelSettings.DifficultySettings(Difficulty.PEACEFUL, false, false), true, WorldDataConfiguration.DEFAULT),
                        new WorldOptions(42, trees, false),
                        all -> trees ? WorldPresets.createNormalWorldDimensions(all) : all.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                        client.gui.screen());
                    return null;
                });
                waitFor("the world", 120, () -> client.player != null && client.getSingleplayerServer() != null);
                pause(4000);
                onClient(() -> {
                    client.options.chatVisibility().set(ChatVisiblity.HIDDEN);
                    return null;
                });
                run("gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "gamerule random_tick_speed 0", "weather clear 100000", "time set 3500");
                if (trees) {
                    trees();
                } else {
                    joints();
                }
                finish("OK");
            } catch (Throwable e) {
                e.printStackTrace();
                finish(String.valueOf(e));
            }
        }, "play test");
        thread.setDaemon(true);
        thread.start();
    }

    private void joints() throws Exception {
        String only = System.getenv("PLAYTEST_ONLY");
        look(8, GROUND + 3, 8, 0, 20);
        pause(3000);
        for (Scene scene : scenes()) {
            if (only != null && !scene.name.matches(only)) {
                continue;
            }
            run("fill -6 " + (GROUND - 1) + " -6 22 " + (GROUND - 1) + " 22 minecraft:smooth_stone", "fill -6 " + GROUND + " -6 22 " + (GROUND + 12) + " 22 minecraft:air");
            run(scene.blocks.toArray(new String[0]));
            for (int i = 0; i < scene.eyes.length; i++) {
                double[] eye = scene.eyes[i];
                hud(eye.length > 5);
                look(eye[0], GROUND + eye[1] - 1.62, eye[2], (float) eye[3], (float) eye[4]);
                pause(i == 0 ? 2200 : 900);
                shot(scene.name + "-" + i);
                if (scene.name.equals("flat")) {
                    speed(scene.name + "-" + i);
                }
            }
        }
        run("item replace entity @p weapon.mainhand with minecraft:air");
    }

    /** fill: x y z x y z block, set: x y z block. y is counted from the ground. */
    private static List<String> build(String... parts) {
        List<String> all = new ArrayList<>();
        for (String part : parts) {
            if (part.startsWith("/")) {
                all.add(part.substring(1));
                continue;
            }
            String[] words = part.split(" ");
            if (words.length == 4) {
                all.add("setblock " + words[0] + " " + (GROUND + Integer.parseInt(words[1])) + " " + words[2] + " minecraft:" + words[3]);
            } else {
                all.add("fill " + words[0] + " " + (GROUND + Integer.parseInt(words[1])) + " " + words[2] + " " + words[3] + " " + (GROUND + Integer.parseInt(words[4])) + " " + words[5] + " minecraft:" + words[6] + (words.length > 7 ? " " + words[7] : ""));
            }
        }
        return all;
    }

    private static Scene hand(String thing) {
        return new Scene("hand-" + thing.replaceAll("\\W+", "_"), build("6 0 8 10 3 8 oak_planks", "/item replace entity @p weapon.mainhand with minecraft:" + thing),
            new double[][]{{8.4, 2, 3, 0, 5, 1}});
    }

    private static List<Scene> scenes() {
        return List.of(
            // A beam that is free, then beside planks, then free again
            new Scene("beam", build("2 2 5 12 2 5 oak_log[axis=x]", "5 2 6 8 2 6 oak_planks", "6 1 5 7 1 5 oak_planks", "2 0 5 2 1 5 oak_log", "12 0 5 12 1 5 oak_log", "9 3 5 10 3 5 oak_planks"),
                new double[][]{{4, 3.6, 2.4, -10, 25}, {9.6, 3.4, 8, 160, 15}, {4.2, 1.2, 7.4, -145, -20}, {9.6, 1, 3, 40, -15}}),
            new Scene("spruce", build("2 2 5 12 2 5 spruce_log[axis=x]", "5 2 6 8 2 6 spruce_planks", "6 1 5 7 1 5 spruce_planks", "2 0 5 2 1 5 spruce_log", "12 0 5 12 1 5 spruce_log", "9 3 5 10 3 5 spruce_planks"),
                new double[][]{{4, 3.6, 2.4, -10, 25}, {9.6, 3.4, 8, 160, 15}}),
            // Upright posts beside a wall that ends
            new Scene("posts", build("3 0 5 3 5 5 oak_log", "4 0 5 7 2 5 oak_planks", "8 0 5 8 5 5 oak_log", "9 0 5 9 2 5 cobblestone", "10 0 5 10 4 5 stripped_oak_log", "11 1 5 12 1 5 oak_fence", "13 0 5 13 4 5 oak_log", "13 2 6 13 2 6 glass_pane"),
                new double[][]{{5.5, 3.5, 1, 0, 10}, {9, 5.6, 2, 0, 38}, {11.5, 2, 2.6, -15, 5}}),
            // The frame of a house: posts, beams that cross, planks and a roof of slabs and stairs
            new Scene("frame", build("3 0 4 9 3 9 oak_planks hollow", "3 0 4 3 3 4 oak_log", "9 0 4 9 3 4 oak_log", "3 0 9 3 3 9 oak_log", "9 0 9 9 3 9 oak_log", "3 4 4 9 4 4 oak_log[axis=x]", "3 4 9 9 4 9 oak_log[axis=x]",
                    "3 4 5 3 4 8 oak_log[axis=z]", "9 4 5 9 4 8 oak_log[axis=z]", "4 3 5 8 3 8 air", "6 4 5 6 4 8 stripped_oak_log[axis=z]", "5 1 4 5 2 4 glass", "7 0 4 7 1 4 air", "4 5 4 8 5 4 oak_slab", "4 5 9 8 5 9 oak_stairs[facing=north]"),
                new double[][]{{5, 2.4, 0.4, -5, 0}, {11.5, 6.4, 1.6, 45, 28}, {6.5, 2.2, 7.5, 170, -25}, {1, 5, 2, -45, 10}}),
            // Logs of all three directions meet: T, L and crosses
            new Scene("cross", build("2 2 5 8 2 5 oak_log[axis=x]", "5 2 2 5 2 4 oak_log[axis=z]", "5 2 6 5 2 8 oak_log[axis=z]", "5 0 5 5 1 5 oak_log", "5 3 5 5 4 5 oak_log", "11 1 3 11 1 6 oak_log[axis=z]", "11 1 7 14 1 7 oak_log[axis=x]", "14 0 3 14 3 3 oak_log", "11 1 2 13 1 2 stripped_oak_log[axis=x]"),
                new double[][]{{2.4, 5, 2, -40, 30}, {7.8, 3.4, 7.8, 135, 10}, {9, 3.6, 4.6, -90, 30}, {13, 3.4, 9.6, 170, 25}}),
            // Walls of lying and of standing logs
            new Scene("walls", build("2 0 5 8 3 5 oak_log[axis=x]", "4 1 5 5 2 5 air", "8 0 6 8 3 9 oak_log[axis=z]", "10 0 5 14 2 5 spruce_log", "11 3 5 12 3 5 spruce_log", "14 3 5 14 4 5 spruce_log", "10 0 6 10 1 8 birch_log", "2 4 5 5 4 5 stripped_oak_log[axis=x]"),
                new double[][]{{5, 2.6, 1, 0, 5}, {10.4, 4.6, 1.6, 15, 25}, {13, 3.4, 1.6, 0, 5}, {12, 3, 10, 170, 10}}),
            // Ends: other woods, bark on all sides, stripped, half blocks, leaves, water
            new Scene("ends", build("2 1 3 4 1 3 oak_log[axis=x]", "5 1 3 7 1 3 stripped_oak_log[axis=x]", "8 1 3 10 1 3 oak_wood[axis=x]", "11 1 3 13 1 3 birch_log[axis=x]", "2 0 6 2 1 6 oak_log", "2 2 6 2 3 6 stripped_oak_log", "2 4 6 2 5 6 birch_log",
                    "5 0 6 5 3 6 oak_log", "5 4 6 5 4 6 oak_slab", "6 1 6 6 1 6 oak_leaves[persistent=true]", "8 0 6 8 2 6 oak_log", "8 3 6 8 3 6 oak_fence", "9 1 6 9 1 6 ladder[facing=east]", "8 1 5 8 1 5 wall_torch[facing=north]", "11 0 6 11 3 6 oak_log", "12 2 6 12 2 6 oak_trapdoor[facing=east,open=true]"),
                new double[][]{{5, 2.8, 0.4, 0, 20}, {11, 2.8, 0.8, 0, 15}, {3, 3.6, 3.8, 20, 10}, {8, 2.6, 3.8, 0, 15}, {10.6, 2.6, 4.2, -30, 10}}),
            new Scene("water", build("2 -1 3 10 -1 9 water", "4 -1 5 4 2 5 oak_log", "7 -1 6 9 -1 6 oak_log[axis=x]", "6 -1 4 6 0 4 stripped_oak_log"),
                new double[][]{{5, 2.6, 2, 10, 45}, {8.4, 1.8, 3.6, 0, 40}}),
            // On a floor and under a ceiling, in the ground, with blocks around the foot
            new Scene("floor", build("2 -1 2 12 -1 10 oak_planks", "2 3 2 12 3 10 oak_planks", "4 0 4 4 2 4 oak_log", "7 0 4 7 2 4 stripped_oak_log", "10 -1 4 10 3 4 oak_log", "4 -1 8 4 3 8 stripped_oak_log", "7 0 8 7 2 8 oak_log", "8 0 8 8 0 8 oak_slab", "10 0 8 10 2 8 oak_log", "11 0 8 11 0 8 oak_stairs"),
                new double[][]{{5.5, 1.8, 2, 5, 30}, {8.6, 1.4, 6, 0, 30}, {4.8, 1.4, 6, 15, -30}}),
            new Scene("dirt", build("2 0 5 12 0 9 grass_block", "4 0 5 4 4 5 oak_log", "6 0 5 9 0 5 oak_log[axis=x]", "11 0 5 11 4 5 stripped_oak_log", "8 1 6 8 4 6 oak_log", "8 5 6 8 5 6 oak_leaves[persistent=true]"),
                new double[][]{{4, 2.6, 2.4, 10, 25}, {8.5, 2.6, 2.4, -5, 25}, {12, 3, 3, 20, 25}}),
            // The torch in the hand and on blocks
            new Scene("torch", build("6 0 5 6 0 5 oak_planks", "6 1 5 6 1 5 torch", "8 0 5 8 1 5 oak_planks", "8 1 4 8 1 4 wall_torch[facing=north]", "10 0 5 10 1 5 oak_log", "10 1 4 10 1 4 wall_torch[facing=north]", "/item replace entity @p weapon.mainhand with minecraft:torch"),
                new double[][]{{7.4, 2.2, 2.4, 0, 10, 1}, {8.4, 1.8, 3, 0, 5, 1}, {10.8, 1.9, 3.2, 10, 10, 1}}),
            // Things in the hand: thick, with clean edges, and enchanted ones keep their colors
            hand("diamond_axe[enchantments={efficiency:5}]"), hand("diamond_axe"), hand("iron_pickaxe[enchantments={efficiency:5}]"), hand("netherite_sword"), hand("bow"), hand("glass_bottle"), hand("lantern"), hand("wheat"),
            // A trunk on a lower one: roots only grow in the ground
            new Scene("roots", build("2 -1 3 14 -1 9 grass_block", "4 0 5 4 1 5 oak_log", "5 0 5 5 5 5 oak_log", "6 0 5 6 0 5 oak_log", "8 0 5 8 4 5 oak_log", "10 -1 5 10 4 5 oak_log", "12 -1 5 12 0 5 stone", "12 1 5 12 4 5 oak_log"),
                new double[][]{{3, 3.4, 2.6, -25, 25}, {7, 2.6, 2.4, 0, 20}, {11, 2.6, 2.4, 0, 20}}),
            // Bark at a flat angle
            new Scene("flat", build("0 1 5 16 1 5 oak_log[axis=x]", "0 1 8 16 1 8 spruce_log[axis=x]", "0 0 5 16 0 5 oak_planks", "0 0 8 16 0 8 oak_planks"),
                new double[][]{{0, 2.4, 6, -85, 8}, {16, 2.35, 7, 95, 6}, {0.5, 3, 5.2, -88, 14}}));
    }

    /** Real trees of a real world must stay as they are. */
    private void trees() throws Exception {
        String[] biomes = {"forest", "birch_forest", "jungle", "old_growth_spruce_taiga", "dark_forest", "swamp", "cherry_grove", "savanna"};
        String only = System.getenv("PLAYTEST_ONLY");
        for (String biome : biomes) {
            if (only != null && !biome.matches(only)) {
                continue;
            }
            onServer(() -> {
                var level = client.getSingleplayerServer().overworld();
                var at = level.findClosestBiome3d(holder -> holder.is(net.minecraft.resources.Identifier.withDefaultNamespace(biome)), new net.minecraft.core.BlockPos(0, 80, 0), 6400, 32, 64);
                if (at == null) {
                    return null;
                }
                int x = at.getFirst().getX(), z = at.getFirst().getZ();
                level.getChunk(x >> 4, z >> 4);
                int y = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                move(x + .5, y + 2, z + .5, 30, 0);
                return null;
            });
            hud(false);
            pause(16000);
            shot("tree-" + biome + "-0");
            onServer(() -> {
                ServerPlayer player = player();
                move(player.getX(), player.getY(), player.getZ(), 150, -12);
                return null;
            });
            pause(1500);
            shot("tree-" + biome + "-1");
            onServer(() -> {
                ServerPlayer player = player();
                move(player.getX(), player.getY() + 22, player.getZ(), 270, 45);
                return null;
            });
            pause(3000);
            shot("tree-" + biome + "-2");
            count(biome);
            List<double[]> eyes = feet();
            for (int i = 0; i < eyes.size(); i++) {
                double[] eye = eyes.get(i);
                look(eye[0], eye[1] - 1.62, eye[2], (float) eye[3], 12);
                pause(2500);
                shot("foot-" + biome + "-" + i);
            }
        }
    }

    /** Places to see the lower end of trunks from close by, half of them trunks with another one beside them. */
    private List<double[]> feet() throws Exception {
        return onClient(() -> {
            var level = client.level;
            var middle = client.player.blockPosition();
            List<double[]> beside = new ArrayList<>(), alone = new ArrayList<>();
            for (int x = middle.getX() - 60; x <= middle.getX() + 60; x++) {
                for (int z = middle.getZ() - 60; z <= middle.getZ() + 60; z++) {
                    int top = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
                    for (int y = top; y > top - 30; y--) {
                        var at = new net.minecraft.core.BlockPos(x, y, z);
                        if (!Logs.isLog(level.getBlockState(at)) || Logs.isLog(level.getBlockState(at.below())) || !Logs.isLog(level.getBlockState(at.above(2)))) {
                            continue;
                        }
                        boolean two = false;
                        for (var side : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                            two |= Logs.isLog(level.getBlockState(at.relative(side)));
                        }
                        for (var side : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                            boolean free = true;
                            for (int i = 1; i <= 5; i++) {
                                free &= level.getBlockState(at.relative(side, i).above()).isAir() && level.getBlockState(at.relative(side, i).above(2)).isAir();
                            }
                            if (free) {
                                var eye = at.relative(side, 4);
                                (two ? beside : alone).add(new double[]{eye.getX() + .5, y + 2.4, eye.getZ() + .5, side.getOpposite().toYRot()});
                                break;
                            }
                        }
                        break;
                    }
                }
            }
            var random = new java.util.Random(5);
            java.util.Collections.shuffle(beside, random);
            java.util.Collections.shuffle(alone, random);
            List<double[]> all = new ArrayList<>(beside.subList(0, Math.min(3, beside.size())));
            all.addAll(alone.subList(0, Math.min(5 - all.size(), alone.size())));
            return all;
        });
    }

    /** Logs of real trees stay round. What is whole here belongs to a house, or it is a mistake. */
    private void count(String biome) throws Exception {
        System.out.println("PLAYTEST logs " + biome + ": " + onClient(() -> {
            var level = client.level;
            var middle = client.player.blockPosition();
            var at = new net.minecraft.core.BlockPos.MutableBlockPos();
            int[] standing = new int[2], lying = new int[2];
            java.util.Map<String, Integer> reasons = new java.util.TreeMap<>();
            for (int x = middle.getX() - 80; x <= middle.getX() + 80; x++) {
                for (int z = middle.getZ() - 80; z <= middle.getZ() + 80; z++) {
                    int top = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
                    for (int y = top; y > top - 45 && y > 50; y--) {
                        var state = level.getBlockState(at.set(x, y, z));
                        if (Logs.isLog(state)) {
                            boolean whole = Logs.isWhole(level, at, state);
                            boolean stands = state.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS) == net.minecraft.core.Direction.Axis.Y;
                            (stands ? standing : lying)[whole ? 1 : 0]++;
                            if (whole) {
                                reasons.merge(around(level, at, state), 1, Integer::sum);
                            }
                        }
                    }
                }
            }
            return standing[0] + " standing and " + lying[0] + " lying round, " + standing[1] + " standing and " + lying[1] + " lying whole " + reasons;
        }));
    }

    /** What stands beside the row of a log. */
    private static String around(net.minecraft.world.level.BlockGetter level, net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        var axis = state.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS);
        var names = new java.util.TreeSet<String>();
        for (var way : net.minecraft.core.Direction.values()) {
            if (way.getAxis() != axis) {
                continue;
            }
            for (int i = 0; i < 13; i++) {
                var at = pos.relative(way, i);
                var log = level.getBlockState(at);
                if (!Logs.isLog(log) || log.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS) != axis) {
                    names.add((way.getAxisDirection().getStep() > 0 ? "end " : "start ") + name(log));
                    break;
                }
                for (var side : net.minecraft.core.Direction.values()) {
                    var next = level.getBlockState(at.relative(side));
                    if (side.getAxis() != axis && !next.isAir()) {
                        names.add(name(next) + (Logs.isLog(next) ? " " + next.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS) : ""));
                    }
                }
            }
        }
        return name(state) + " " + axis + names;
    }

    private static String name(net.minecraft.world.level.block.state.BlockState state) {
        return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
    }

    private ServerPlayer player() {
        return client.getSingleplayerServer().getPlayerList().getPlayers().getFirst();
    }

    private void move(double x, double y, double z, float turn, float down) {
        player().teleportTo(client.getSingleplayerServer().overworld(), x, y, z, java.util.Collections.emptySet(), turn, down, true);
    }

    private void look(double x, double y, double z, float turn, float down) throws Exception {
        onServer(() -> {
            move(x, y, z, turn, down);
            return null;
        });
    }

    /** With the hand, or as nothing but an eye. */
    private void hud(boolean hand) throws Exception {
        onServer(() -> {
            player().setGameMode(hand ? GameType.CREATIVE : GameType.SPECTATOR);
            if (hand) {
                player().getAbilities().flying = true;
                player().onUpdateAbilities();
            }
            return null;
        });
    }

    /** How many pictures a second there are here, without a limit. */
    private void speed(String name) throws Exception {
        onClient(() -> {
            client.options.enableVsync().set(false);
            client.options.framerateLimit().set(260);
            client.getFramerateLimitTracker().onInputReceived();
            return null;
        });
        pause(2500);
        StringBuilder all = new StringBuilder();
        for (int i = 0; i < 5; i++) {
            pause(1000);
            all.append(' ').append(onClient(() -> client.getFps()));
        }
        onClient(() -> {
            client.options.framerateLimit().set(120);
            return null;
        });
        System.out.println("PLAYTEST speed " + name + ":" + all);
    }

    private void shot(String name) throws Exception {
        List<Path> before = pictures();
        onClient(() -> {
            client.gui.hud.getChat().clearMessages(false);
            return null;
        });
        pause(150);
        onClient(() -> {
            Screenshot.grab(client, false);
            return null;
        });
        waitFor("the picture", 20, () -> pictures().size() > before.size());
        pause(250);
        List<Path> now = pictures();
        now.removeAll(before);
        // Not before all of it is written
        for (long size = -1; size != Files.size(now.getFirst()); pause(150)) {
            size = Files.size(now.getFirst());
        }
        Files.move(now.getFirst(), Path.of("screenshots", name + ".png"));
        System.out.println("PLAYTEST picture " + name);
    }

    private static List<Path> pictures() throws IOException {
        if (!Files.exists(Path.of("screenshots"))) {
            return new ArrayList<>();
        }
        try (var all = Files.list(Path.of("screenshots"))) {
            return new ArrayList<>(all.filter(path -> path.toString().endsWith(".png")).toList());
        }
    }

    private void run(String... commands) throws Exception {
        onServer(() -> {
            var server = client.getSingleplayerServer();
            for (String command : commands) {
                server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), command);
            }
            return null;
        });
    }

    private <T> T onClient(Callable<T> action) throws Exception {
        return on(client, action);
    }

    private <T> T onServer(Callable<T> action) throws Exception {
        return on(client.getSingleplayerServer(), action);
    }

    private static <T> T on(Executor side, Callable<T> action) throws Exception {
        CompletableFuture<T> result = new CompletableFuture<>();
        side.execute(() -> {
            try {
                result.complete(action.call());
            } catch (Throwable e) {
                result.completeExceptionally(e);
            }
        });
        return result.get(150, TimeUnit.SECONDS);
    }

    private interface Condition {
        boolean met() throws Exception;
    }

    private static void waitFor(String what, int seconds, Condition condition) throws Exception {
        long end = System.nanoTime() + seconds * 1_000_000_000L;
        while (!condition.met()) {
            if (System.nanoTime() > end) {
                throw new AssertionError("timed out waiting for " + what);
            }
            pause(50);
        }
    }

    private static void finish(String result) {
        try {
            Files.writeString(Path.of("result.txt"), result);
        } catch (IOException e) {
            e.printStackTrace();
        }
        System.out.println("PLAYTEST " + (result.equals("OK") ? "OK" : "FAILED: " + result));
        Runtime.getRuntime().halt(0);
    }

    private static void pause(long millis) throws InterruptedException {
        Thread.sleep(millis);
    }
}

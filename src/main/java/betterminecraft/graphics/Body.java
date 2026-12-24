package betterminecraft.graphics;

import net.minecraft.client.model.geom.ModelPart;

/**
 * Creatures are not made of boxes: every box of a living thing becomes a round body.
 * The corners of its sides move towards an egg of the same size, long thin parts get the shape of limbs.
 */
public final class Body {
    /** A box that knows how round it is. */
    public interface Shaped {
        void betterMinecraftGraphics$round(float amount);
    }

    /** Things that people build stay straight. */
    private static final java.util.regex.Pattern BUILT = java.util.regex.Pattern.compile(
            ".*(boat|raft|chest(?!plate)|minecart|banner|shulker|book|shield|trident|armor_stand(_small)?#main|decorated_pot|conduit|sign|bed|cushion|end_crystal|elytra|cape|arrow|leash|copper_golem|harness|ropes|wind|spin|tendrils).*");

    public static float roundness(String layer) {
        layer = layer.substring(layer.indexOf(':') + 1); // "minecraft" itself contains "raft"
        return BUILT.matcher(layer).matches() ? 0 : layer.contains("iron_golem") || layer.contains("creaking") ? .45F : .66F;
    }

    /** One side of a box as a fine net: place, direction and picture position of each point. */
    public record Net(float[] points, float[] pictures, int perSide, int sides) {
    }

    /** The lid of a chest is a vault. Marked by a roundness below zero. */
    public static final float VAULT = -1;

    public static Net net(ModelPart.Polygon[] polygons, int n, float round, float width, float height, float depth) {
        float[] lo = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE}, hi = {-Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};
        for (ModelPart.Polygon polygon : polygons) {
            for (ModelPart.Vertex v : polygon.vertices()) {
                float[] p = {v.worldX(), v.worldY(), v.worldZ()};
                for (int i = 0; i < 3; i++) {
                    lo[i] = Math.min(lo[i], p[i]);
                    hi[i] = Math.max(hi[i], p[i]);
                }
            }
        }
        float thick = Math.max(width, depth);
        boolean limb = height > thick * 1.9F && thick <= 5.01F;
        int perSide = (n + 1) * (n + 1);
        float[] points = new float[polygons.length * perSide * 6], pictures = new float[polygons.length * perSide * 2];
        int at = 0, picture = 0;
        for (ModelPart.Polygon polygon : polygons) {
            ModelPart.Vertex[] v = polygon.vertices();
            for (int a = 0; a <= n; a++) {
                for (int b = 0; b <= n; b++) {
                    float s = a / (float) n, t = b / (float) n;
                    float w0 = (1 - s) * (1 - t), w1 = s * (1 - t), w2 = s * t, w3 = (1 - s) * t;
                    float[] p = {
                            w0 * v[0].worldX() + w1 * v[1].worldX() + w2 * v[2].worldX() + w3 * v[3].worldX(),
                            w0 * v[0].worldY() + w1 * v[1].worldY() + w2 * v[2].worldY() + w3 * v[3].worldY(),
                            w0 * v[0].worldZ() + w1 * v[1].worldZ() + w2 * v[2].worldZ() + w3 * v[3].worldZ()};
                    float[] u = new float[3], half = new float[3], ball = new float[3];
                    for (int i = 0; i < 3; i++) {
                        half[i] = (hi[i] - lo[i]) / 2;
                        u[i] = (p[i] - lo[i]) / half[i] - 1;
                    }
                    float length = 0;
                    float[] normal = new float[3];
                    for (int i = 0; i < 3; i++) {
                        float j = u[(i + 1) % 3] * u[(i + 1) % 3], k = u[(i + 2) % 3] * u[(i + 2) % 3];
                        ball[i] = u[i] * (float) Math.sqrt(1 - j / 2 - k / 2 + j * k / 3);
                        // between the direction of a flat side and the one of an egg
                        normal[i] = Math.signum(ball[i]) * (float) Math.pow(Math.abs(ball[i]), 1.5) / half[i];
                        length += normal[i] * normal[i];
                    }
                    length = (float) Math.sqrt(length);
                    if (round < 0) {
                        float arch = (float) Math.sqrt(1 - .84F * u[2] * u[2]);
                        points[at] = p[0];
                        points[at + 1] = lo[1] + (p[1] - lo[1]) * (.10F + 1.06F * arch);
                        points[at + 2] = p[2];
                        boolean top = polygon.normal().y() > .5F;
                        float slope = .84F * u[2] / arch * (hi[1] - lo[1]) / half[2], size = (float) Math.sqrt(1 + slope * slope);
                        points[at + 3] = polygon.normal().x();
                        points[at + 4] = top ? 1 / size : polygon.normal().y();
                        points[at + 5] = top ? slope / size : polygon.normal().z();
                        at += 6;
                        pictures[picture++] = w0 * v[0].u() + w1 * v[1].u() + w2 * v[2].u() + w3 * v[3].u();
                        pictures[picture++] = w0 * v[0].v() + w1 * v[1].v() + w2 * v[2].v() + w3 * v[3].v();
                        continue;
                    }
                    float along = (u[1] + 1) / 2; // 0 at the shoulder, 1 at the foot
                    float slim = limb ? 1.16F - .32F * smooth(.10F, .60F, along) + .12F * smooth(.78F, .95F, along) : 1.08F;
                    for (int i = 0; i < 3; i++) {
                        // the ends of limbs stay flatter, so that they still meet the body and the ground
                        float r = limb && i == 1 ? round * .25F : round;
                        float q = (u[i] * (1 - r) + ball[i] * r) * (i == 1 && limb ? 1 : slim);
                        points[at + i] = (lo[i] + hi[i]) / 2 + q * half[i];
                        points[at + 3 + i] = normal[i] / length;
                    }
                    at += 6;
                    pictures[picture++] = w0 * v[0].u() + w1 * v[1].u() + w2 * v[2].u() + w3 * v[3].u();
                    pictures[picture++] = w0 * v[0].v() + w1 * v[1].v() + w2 * v[2].v() + w3 * v[3].v();
                }
            }
        }
        return new Net(points, pictures, perSide, polygons.length);
    }

    private static float smooth(float from, float to, float x) {
        float t = Math.clamp((x - from) / (to - from), 0, 1);
        return t * t * (3 - 2 * t);
    }

    private Body() {
    }
}

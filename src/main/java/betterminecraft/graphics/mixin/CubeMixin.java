package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Body;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.geom.ModelPart;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A box has 8 corners, but the game moves all 24 corners of its 6 sides one by one. */
@Mixin(ModelPart.Cube.class)
abstract class CubeMixin implements Body.Shaped {
    @Shadow
    @Final
    public ModelPart.Polygon[] polygons;
    @Shadow
    @Final
    public float minX, minY, minZ, maxX, maxY, maxZ;

    /** 0 for boxes that stay boxes. */
    @Unique
    private float betterMinecraftGraphics$round;
    /** The round shape, fine for near creatures and simple for those further away. */
    @Unique
    private Body.Net betterMinecraftGraphics$near, betterMinecraftGraphics$far;

    /** Position of each different corner, and which of them each side uses. */
    @Unique
    private float[] betterMinecraftGraphics$corners;
    @Unique
    private int[] betterMinecraftGraphics$used;
    @Unique
    private static final Vector3f betterMinecraftGraphics$NORMAL = new Vector3f();
    @Unique
    private static float[] betterMinecraftGraphics$moved = new float[24];

    @Override
    public void betterMinecraftGraphics$round(float amount) {
        float thin = Math.min(maxX - minX, Math.min(maxY - minY, maxZ - minZ));
        betterMinecraftGraphics$round = amount < 0 ? amount : thin < .9F ? 0 : thin < 1.5F ? amount * .7F : amount; // wings and hair are flat
    }

    @Inject(method = "compile", at = @At("HEAD"), cancellable = true)
    private void compileFaster(PoseStack.Pose pose, VertexConsumer output, int light, int overlay, int color, CallbackInfo ci) {
        if (!com.mojang.blaze3d.systems.RenderSystem.isOnRenderThread()) {
            return;
        }
        ci.cancel();
        if (betterMinecraftGraphics$round != 0) {
            Matrix4f m = pose.pose();
            float away = m.m30() * m.m30() + m.m31() * m.m31() + m.m32() * m.m32();
            // what is large, like a ghast, stays round for longer
            float size = Math.max(maxX - minX, Math.max(maxY - minY, maxZ - minZ)) * .1F;
            size = Math.max(1, size * size * (m.m00() * m.m00() + m.m01() * m.m01() + m.m02() * m.m02()));
            if (away < 40 * 40 * size) {
                betterMinecraftGraphics$drawRound(pose, output, light, overlay, color, away < 12 * 12 * size);
                return;
            }
        }
        if (betterMinecraftGraphics$used == null) {
            betterMinecraftGraphics$findCorners();
        }
        float[] corners = betterMinecraftGraphics$corners;
        if (betterMinecraftGraphics$moved.length < corners.length) {
            betterMinecraftGraphics$moved = new float[corners.length];
        }
        float[] moved = betterMinecraftGraphics$moved;
        Matrix4f m = pose.pose();
        float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
        float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        for (int i = 0; i < corners.length; i += 3) {
            float x = corners[i], y = corners[i + 1], z = corners[i + 2];
            moved[i] = m00 * x + m10 * y + m20 * z + m30;
            moved[i + 1] = m01 * x + m11 * y + m21 * z + m31;
            moved[i + 2] = m02 * x + m12 * y + m22 * z + m32;
        }
        int[] used = betterMinecraftGraphics$used;
        int next = 0;
        for (ModelPart.Polygon polygon : polygons) {
            Vector3f normal = pose.transformNormal(polygon.normal(), betterMinecraftGraphics$NORMAL);
            float nx = normal.x, ny = normal.y, nz = normal.z;
            for (ModelPart.Vertex vertex : polygon.vertices()) {
                int corner = used[next++];
                output.addVertex(moved[corner], moved[corner + 1], moved[corner + 2], color, vertex.u(), vertex.v(), overlay, light, nx, ny, nz);
            }
        }
    }

    @Unique
    private void betterMinecraftGraphics$drawRound(PoseStack.Pose pose, VertexConsumer output, int light, int overlay, int color, boolean near) {
        Body.Net net = near ? betterMinecraftGraphics$near : betterMinecraftGraphics$far;
        int n = near ? betterMinecraftGraphics$round < 0 ? 8 : 5 : betterMinecraftGraphics$round < 0 ? 4 : 2;
        if (net == null) {
            net = Body.net(polygons, n, betterMinecraftGraphics$round, maxX - minX, maxY - minY, maxZ - minZ);
            if (near) {
                betterMinecraftGraphics$near = net;
            } else {
                betterMinecraftGraphics$far = net;
            }
        }
        float[] from = net.points(), uv = net.pictures();
        if (betterMinecraftGraphics$moved.length < from.length) {
            betterMinecraftGraphics$moved = new float[from.length];
        }
        float[] moved = betterMinecraftGraphics$moved;
        Matrix4f m = pose.pose();
        float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
        float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        org.joml.Matrix3f r = pose.normal();
        float r00 = r.m00(), r01 = r.m01(), r02 = r.m02(), r10 = r.m10(), r11 = r.m11(), r12 = r.m12(), r20 = r.m20(), r21 = r.m21(), r22 = r.m22();
        // the length of a turned direction is the same everywhere, unless a model is stretched
        float scale = 1 / (float) Math.sqrt(r00 * r00 + r01 * r01 + r02 * r02);
        for (int i = 0; i < from.length; i += 6) {
            float x = from[i], y = from[i + 1], z = from[i + 2], a = from[i + 3], b = from[i + 4], c = from[i + 5];
            moved[i] = m00 * x + m10 * y + m20 * z + m30;
            moved[i + 1] = m01 * x + m11 * y + m21 * z + m31;
            moved[i + 2] = m02 * x + m12 * y + m22 * z + m32;
            moved[i + 3] = (r00 * a + r10 * b + r20 * c) * scale;
            moved[i + 4] = (r01 * a + r11 * b + r21 * c) * scale;
            moved[i + 5] = (r02 * a + r12 * b + r22 * c) * scale;
        }
        for (int side = 0; side < net.sides(); side++) {
            int start = side * net.perSide();
            for (int a = 0; a < n; a++) {
                for (int b = 0; b < n; b++) {
                    int p = start + a * (n + 1) + b;
                    betterMinecraftGraphics$point(output, moved, uv, p, light, overlay, color);
                    betterMinecraftGraphics$point(output, moved, uv, p + n + 1, light, overlay, color);
                    betterMinecraftGraphics$point(output, moved, uv, p + n + 2, light, overlay, color);
                    betterMinecraftGraphics$point(output, moved, uv, p + 1, light, overlay, color);
                }
            }
        }
    }

    @Unique
    private static void betterMinecraftGraphics$point(VertexConsumer output, float[] moved, float[] uv, int p, int light, int overlay, int color) {
        int i = p * 6;
        output.addVertex(moved[i], moved[i + 1], moved[i + 2], color, uv[p * 2], uv[p * 2 + 1], overlay, light, moved[i + 3], moved[i + 4], moved[i + 5]);
    }

    @Unique
    private void betterMinecraftGraphics$findCorners() {
        int count = 0;
        for (ModelPart.Polygon polygon : polygons) {
            count += polygon.vertices().length;
        }
        float[] corners = new float[count * 3];
        int[] used = new int[count];
        int end = 0, next = 0;
        for (ModelPart.Polygon polygon : polygons) {
            for (ModelPart.Vertex vertex : polygon.vertices()) {
                float x = vertex.worldX(), y = vertex.worldY(), z = vertex.worldZ();
                int corner = 0;
                while (corner < end && (corners[corner] != x || corners[corner + 1] != y || corners[corner + 2] != z)) {
                    corner += 3;
                }
                if (corner == end) {
                    corners[end++] = x;
                    corners[end++] = y;
                    corners[end++] = z;
                }
                used[next++] = corner;
            }
        }
        betterMinecraftGraphics$corners = java.util.Arrays.copyOf(corners, end);
        betterMinecraftGraphics$used = used;
    }
}

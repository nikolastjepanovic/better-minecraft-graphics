package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Detail;
import betterminecraft.graphics.Trees;
import com.mojang.blaze3d.vertex.QuadInstance;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.BlockModelLighter;
import net.minecraft.client.renderer.block.BlockQuadOutput;
import net.minecraft.client.renderer.block.ModelBlockRenderer;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Trunks and leaves get the shapes of real trees. */
@Mixin(ModelBlockRenderer.class)
abstract class ModelBlockRendererMixin {
    @Shadow
    @Final
    private BlockModelLighter lighter;
    @Shadow
    @Final
    private QuadInstance quadInstance;
    @Shadow
    @Final
    private BlockPos.MutableBlockPos scratchPos;
    @Unique
    private int[] betterMinecraftGraphics$lights;
    @Unique
    private static final Direction[] betterMinecraftGraphics$SIDES = Direction.values();

    @Shadow
    private void putQuadWithTint(BlockQuadOutput output, float x, float y, float z, BlockAndTintGetter level, BlockState state, BlockPos pos, BakedQuad quad) {
    }

    @Shadow
    private void resetTintCache() {
    }

    @Inject(method = "tesselateBlock", at = @At("HEAD"), cancellable = true)
    private void growTrees(BlockQuadOutput output, float x, float y, float z, BlockAndTintGetter level, BlockPos pos, BlockState state, BlockStateModel model, long seed, CallbackInfo ci) {
        if (Detail.withoutPlants() && Trees.isSmallPlant(state)) {
            Detail.leftOut(Detail.PLANTS);
            ci.cancel();
        } else if (Trees.isLeaves(state)) {
            Trees.Shape crown = Trees.crown(level, pos, state, model);
            if (crown != null) {
                betterMinecraftGraphics$draw(crown, output, x, y, z, level, state, pos, lighter.getLightCoords(state, level, pos), false);
                resetTintCache();
                ci.cancel();
            }
        } else if (Trees.isLog(state)) {
            Trees.Shape trunk = Trees.trunk(level, pos, state, model);
            if (trunk != null) {
                int brightest = 0;
                if (betterMinecraftGraphics$lights == null) {
                    betterMinecraftGraphics$lights = new int[6];
                }
                for (int i = 0; i < 6; i++) {
                    BlockPos.MutableBlockPos next = scratchPos.setWithOffset(pos, betterMinecraftGraphics$SIDES[i]);
                    BlockState there = level.getBlockState(next);
                    int light = there.canOcclude() && !Trees.isLeaves(there) ? -1 : lighter.getLightCoords(there, level, next);
                    betterMinecraftGraphics$lights[i] = light;
                    if (light != -1) {
                        brightest = Math.max(brightest & 0xFFFF, light & 0xFFFF) | Math.max(brightest >>> 16, light >>> 16) << 16;
                    }
                }
                betterMinecraftGraphics$draw(trunk, output, x, y, z, level, state, pos, brightest, true);
                betterMinecraftGraphics$draw(Trees.branches(level, pos, state, model), output, x, y, z, level, state, pos, brightest, false);
                resetTintCache();
                ci.cancel();
            }
        }
    }

    /** A round trunk does not hide what is next to it. */
    @Inject(method = "shouldRenderFace", at = @At("HEAD"), cancellable = true)
    private void seeBehindTrunks(BlockAndTintGetter level, BlockState state, Direction side, BlockPos next, CallbackInfoReturnable<Boolean> ci) {
        if (Trees.isOpen(level, next, level.getBlockState(next))) {
            ci.setReturnValue(true);
        }
    }

    @Unique
    private void betterMinecraftGraphics$draw(Trees.Shape shape, BlockQuadOutput output, float x, float y, float z, BlockAndTintGetter level, BlockState state, BlockPos pos, int light, boolean sides) {
        float[] shade = shape.shade(), ways = shape.ways();
        boolean leaves = Trees.isLeaves(state), farAway = Detail.withoutNear();
        for (int i = 0; i < shape.quads().size(); i++) {
            if (farAway && shape.levels()[i] == Trees.NEAR) {
                Detail.leftOut(Detail.NEAR);
                continue;
            }
            for (int c = 0; c < 4; c++) {
                int at = (i * 4 + c) * 3;
                float a = ways[at] * ways[at], b = ways[at + 1] * ways[at + 1], d = ways[at + 2] * ways[at + 2];
                // The game darkens every side by a fixed amount, and the shaders expect that
                float side = leaves ? 1 : a * .6F + d * .8F + (ways[at + 1] > 0 ? b : b * .5F);
                quadInstance.setBrightness(c, (short) Math.clamp((int) (shade[i * 4 + c] * side * 255), 0, 255));
                quadInstance.setLightCoords(c, sides ? betterMinecraftGraphics$light(ways[at], ways[at + 1], ways[at + 2], a, b, d, light) : light);
            }
            putQuadWithTint(output, x, y, z, level, state, pos, shape.quads().get(i));
        }
    }

    /** Between the light of the places the corner looks to. */
    @Unique
    private int betterMinecraftGraphics$light(float x, float y, float z, float a, float b, float d, int brightest) {
        int[] all = betterMinecraftGraphics$lights;
        int p = all[(x > 0 ? Direction.EAST : Direction.WEST).ordinal()], q = all[(y > 0 ? Direction.UP : Direction.DOWN).ordinal()], r = all[(z > 0 ? Direction.SOUTH : Direction.NORTH).ordinal()];
        float block = 0, sky = 0, sum = 0;
        if (p != -1) {
            block += a * (p & 0xFFFF);
            sky += a * (p >>> 16);
            sum += a;
        }
        if (q != -1) {
            block += b * (q & 0xFFFF);
            sky += b * (q >>> 16);
            sum += b;
        }
        if (r != -1) {
            block += d * (r & 0xFFFF);
            sky += d * (r >>> 16);
            sum += d;
        }
        return sum < .01F ? brightest : Math.round(block / sum) | Math.round(sky / sum) << 16;
    }
}

package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Trees;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.FluidRenderer;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Water goes on up to a round trunk. Without this there is a square hole in it around the trunk. */
@Mixin(FluidRenderer.class)
abstract class FluidRendererMixin {
    /** The world and the place of the water that is being drawn. */
    @Unique
    private static final ThreadLocal<Object[]> betterMinecraftGraphics$PLACE = ThreadLocal.withInitial(() -> new Object[2]);

    @Shadow
    private void addFace(ChunkSectionLayer layer, FluidRenderer.Output output, float x, float y, float z, Vector3fc a, float ua, float va, Vector3fc b, float ub, float vb, Vector3fc c, float uc, float vc,
            Vector3fc d, float ud, float vd, int color, int light, int more, Direction side, boolean both) {
    }

    @Inject(method = "tesselate", at = @At("HEAD"))
    private void remember(BlockAndTintGetter level, BlockPos pos, FluidRenderer.Output output, BlockState state, FluidState fluid, CallbackInfo ci) {
        Object[] place = betterMinecraftGraphics$PLACE.get();
        place[0] = level;
        place[1] = pos;
    }

    @Inject(method = "tesselate", at = @At("RETURN"))
    private void forget(BlockAndTintGetter level, BlockPos pos, FluidRenderer.Output output, BlockState state, FluidState fluid, CallbackInfo ci) {
        betterMinecraftGraphics$PLACE.get()[0] = null;
    }

    @Inject(method = "addFace", at = @At("RETURN"))
    private void reachTrunks(ChunkSectionLayer layer, FluidRenderer.Output output, float x, float y, float z, Vector3fc a, float ua, float va, Vector3fc b, float ub, float vb, Vector3fc c, float uc, float vc,
            Vector3fc d, float ud, float vd, int color, int light, int more, Direction side, boolean both, CallbackInfo ci) {
        Object[] place = betterMinecraftGraphics$PLACE.get();
        if (side != Direction.UP || !(place[0] instanceof BlockAndTintGetter level)) {
            return;
        }
        place[0] = null; // for the faces that are added here
        Vector3fc[] corners = {a, b, c, d};
        float[] us = {ua, ub, uc, ud}, vs = {va, vb, vc, vd};
        for (int i = 0; i < 4; i++) {
            int j = i + 1 & 3;
            Vector3fc p = corners[i], q = corners[j];
            float mx = (p.x() + q.x()) / 2 - .5F, mz = (p.z() + q.z()) / 2 - .5F;
            Direction way = Math.abs(mx) > Math.abs(mz) ? mx > 0 ? Direction.EAST : Direction.WEST : mz > 0 ? Direction.SOUTH : Direction.NORTH;
            BlockPos next = ((BlockPos) place[1]).relative(way);
            if (Trees.isOpen(level, next, level.getBlockState(next))) {
                // A quarter of the place of the trunk, up to its middle. The other quarters come from the other sides
                Vector3f middle = new Vector3f(.5F + way.getStepX(), (p.y() + q.y()) / 2, .5F + way.getStepZ());
                float u = (ua + ub + uc + ud) / 4, v = (va + vb + vc + vd) / 4;
                addFace(layer, output, x, y, z, q, us[j], vs[j], p, us[i], vs[i], middle, u, v, middle, u, v, color, light, more, side, both);
            }
        }
        place[0] = level;
    }
}

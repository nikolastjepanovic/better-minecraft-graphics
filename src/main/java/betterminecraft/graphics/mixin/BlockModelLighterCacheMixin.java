package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Trees;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The game says that it is dark inside a log. What can be seen beside a round trunk has the light from around it. */
@Mixin(targets = "net.minecraft.client.renderer.block.BlockModelLighter$Cache")
abstract class BlockModelLighterCacheMixin {
    @Unique
    private static final Direction[] betterMinecraftGraphics$SIDES = Direction.values();

    @Shadow
    public abstract int getLightCoords(BlockState state, BlockAndTintGetter level, BlockPos pos);

    @Inject(method = "getLightCoords", at = @At("RETURN"), cancellable = true)
    private void lightAroundTrunks(BlockState state, BlockAndTintGetter level, BlockPos pos, CallbackInfoReturnable<Integer> ci) {
        if (!Trees.isOpen(level, pos, state)) {
            return;
        }
        int light = ci.getReturnValue(), block = light & 0xFFFF, sky = light >>> 16;
        for (Direction side : betterMinecraftGraphics$SIDES) {
            BlockPos next = pos.relative(side);
            BlockState there = level.getBlockState(next);
            if (!there.canOcclude()) {
                int around = getLightCoords(there, level, next);
                block = Math.max(block, around & 0xFFFF);
                sky = Math.max(sky, around >>> 16);
            }
        }
        ci.setReturnValue(sky << 16 | block);
    }
}

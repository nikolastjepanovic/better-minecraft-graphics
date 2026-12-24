package betterminecraft.graphics.mixin;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Nobody sees the inside of a tree, and it is most of what a forest would have to draw. */
@Mixin(LeavesBlock.class)
abstract class LeavesBlockMixin {
    @Inject(method = "skipRendering", at = @At("HEAD"), cancellable = true)
    private void hideInside(BlockState state, BlockState neighbor, Direction side, CallbackInfoReturnable<Boolean> ci) {
        if (neighbor.getBlock() instanceof LeavesBlock) {
            ci.setReturnValue(true);
        }
    }
}

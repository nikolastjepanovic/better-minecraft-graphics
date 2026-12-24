package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Trees;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A round trunk does not hide what is next to it. */
@Mixin(Block.class)
abstract class BlockMixin {
    @Inject(method = "shouldRenderFace(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/core/Direction;)Z", at = @At("HEAD"), cancellable = true)
    private static void seeBehindTrunks(BlockState state, BlockState neighbor, Direction side, CallbackInfoReturnable<Boolean> ci) {
        if (Trees.isLog(neighbor)) {
            ci.setReturnValue(true);
        }
    }
}

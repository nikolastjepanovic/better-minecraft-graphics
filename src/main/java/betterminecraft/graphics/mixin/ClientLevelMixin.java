package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Logs;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The outline of a log depends on the whole row, and that can reach into the next section. */
@Mixin(ClientLevel.class)
abstract class ClientLevelMixin {
    @Shadow
    public abstract void setSectionRangeDirty(int x0, int y0, int z0, int x1, int y1, int z1);

    @Inject(method = "sendBlockUpdated", at = @At("RETURN"))
    private void prepareRow(BlockPos pos, BlockState before, BlockState now, int flags, CallbackInfo ci) {
        Logs.changed((ClientLevel) (Object) this, pos, before, now, this::setSectionRangeDirty);
    }
}

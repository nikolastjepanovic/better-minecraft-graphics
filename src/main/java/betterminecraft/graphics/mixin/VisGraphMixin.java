package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sight;
import java.util.BitSet;
import net.minecraft.client.renderer.chunk.VisGraph;
import net.minecraft.client.renderer.chunk.VisibilitySet;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(VisGraph.class)
abstract class VisGraphMixin {
    @Shadow
    @Final
    private BitSet bitSet;
    @Shadow
    private int empty;

    @Inject(method = "resolve", at = @At("HEAD"), cancellable = true)
    private void findSpaces(CallbackInfoReturnable<VisibilitySet> ci) {
        ci.setReturnValue(Sight.spaces(bitSet, empty));
    }
}

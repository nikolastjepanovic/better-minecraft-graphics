package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sky;
import net.minecraft.client.gui.components.BossHealthOverlay;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The dragon would hide the sky of the End behind a wall of fog. */
@Mixin(BossHealthOverlay.class)
abstract class BossHealthOverlayMixin {
    @Inject(method = {"shouldCreateWorldFog", "shouldDarkenScreen"}, at = @At("HEAD"), cancellable = true)
    private void seeTheSky(CallbackInfoReturnable<Boolean> cir) {
        if (Sky.isEnd()) {
            cir.setReturnValue(false);
        }
    }
}

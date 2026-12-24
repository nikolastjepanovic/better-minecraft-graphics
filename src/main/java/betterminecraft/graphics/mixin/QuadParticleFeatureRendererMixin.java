package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Shadows;
import net.minecraft.client.renderer.feature.QuadParticleFeatureRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Particles are too small for a shadow. */
@Mixin(QuadParticleFeatureRenderer.class)
abstract class QuadParticleFeatureRendererMixin {
    @Inject(method = "executeGroup", at = @At("HEAD"), cancellable = true)
    private void noShadow(CallbackInfo ci) {
        if (Shadows.isDrawing()) {
            ci.cancel();
        }
    }
}

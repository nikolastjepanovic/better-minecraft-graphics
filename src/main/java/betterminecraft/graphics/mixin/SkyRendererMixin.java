package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sky;
import com.mojang.renderpearl.api.commands.RenderPass;
import net.minecraft.client.renderer.SkyRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import com.llamalad7.mixinextras.sugar.Local;

@Mixin(SkyRenderer.class)
abstract class SkyRendererMixin {
    @Inject(method = "renderSkyDisc", at = @At("HEAD"), cancellable = true)
    private void drawSky(CallbackInfo ci, @Local(argsOnly = true) RenderPass pass) {
        if (Sky.isActive()) {
            Sky.draw(pass);
            ci.cancel();
        }
    }

    @Inject(method = "renderEndSky", at = @At("HEAD"), cancellable = true)
    private void drawEnd(CallbackInfo ci, @Local(argsOnly = true) RenderPass pass) {
        if (Sky.drawEnd(pass)) {
            ci.cancel();
        }
    }

    @Inject(method = {"renderSunriseAndSunset", "renderSunMoonAndStars"}, at = @At("HEAD"), cancellable = true)
    private void alreadyInOurSky(CallbackInfo ci) {
        if (Sky.isActive()) {
            ci.cancel();
        }
    }
}

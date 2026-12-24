package betterminecraft.graphics.mixin;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.BaseAshSmokeParticle;
import net.minecraft.client.particle.LargeSmokeParticle;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SmokeParticle;
import net.minecraft.client.particle.WhiteSmokeParticle;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Smoke is soft, spreads while it rises and fades away. In the game it is made of hard black flakes. */
@Mixin(BaseAshSmokeParticle.class)
abstract class BaseAshSmokeParticleMixin extends SingleQuadParticle {
    private BaseAshSmokeParticleMixin(ClientLevel level, double x, double y, double z, TextureAtlasSprite sprite) {
        super(level, x, y, z, sprite);
    }

    @Unique
    private boolean smoke() {
        Object me = this;
        return me instanceof SmokeParticle || me instanceof LargeSmokeParticle || me instanceof WhiteSmokeParticle;
    }

    @Unique
    private void thin() {
        float t = Math.min(1, age / (float) Math.max(1, lifetime));
        setAlpha(0.34f * Math.min(1, t * 6 + 0.25f) * (1 - t));
    }

    @Inject(method = "<init>", at = @At("TAIL"))
    private void soft(CallbackInfo info) {
        if (smoke()) {
            float grey = 0.22f + 0.6f * rCol;
            setColor(grey, grey * 0.98f, grey * 0.95f);
            thin();
        }
    }

    @Inject(method = "tick", at = @At("TAIL"))
    private void fade(CallbackInfo info) {
        if (smoke()) {
            thin();
        }
    }

    @Inject(method = "getQuadSize", at = @At("HEAD"), cancellable = true)
    private void spread(float part, CallbackInfoReturnable<Float> info) {
        if (smoke()) {
            info.setReturnValue(quadSize * (0.9f + 1.9f * Math.min(1, (age + part) / Math.max(1, lifetime))));
        }
    }

    @Inject(method = "getLayer", at = @At("HEAD"), cancellable = true)
    private void seeThrough(CallbackInfoReturnable<Layer> info) {
        if (smoke()) {
            info.setReturnValue(Layer.TRANSLUCENT);
        }
    }
}

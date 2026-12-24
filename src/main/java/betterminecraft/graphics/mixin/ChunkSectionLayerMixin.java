package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Shadows;
import com.mojang.blaze3d.pipeline.RenderPipeline;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.oit.OitStage;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Blocks seen from the sun only need their depth. */
@Mixin(ChunkSectionLayer.class)
abstract class ChunkSectionLayerMixin {
    @Inject(method = "pipeline", at = @At("HEAD"), cancellable = true)
    private void shadowPipeline(boolean multiDraw, boolean improvedFog, boolean cloudsInFog, boolean wireframe, OitStage stage, boolean waterMask, CallbackInfoReturnable<RenderPipeline> ci) {
        if (Shadows.isDrawing()) {
            ci.setReturnValue(Shadows.pipeline((ChunkSectionLayer) (Object) this));
        }
    }
}

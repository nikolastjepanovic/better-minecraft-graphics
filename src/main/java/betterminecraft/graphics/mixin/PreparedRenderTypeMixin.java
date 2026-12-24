package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Shadows;
import com.mojang.blaze3d.pipeline.RenderPipeline;
import com.mojang.renderpearl.api.commands.RenderPass;
import net.minecraft.client.renderer.StagedVertexBuffer;
import net.minecraft.client.renderer.rendertype.PreparedRenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Creatures throw real shadows, so the round spot under them is not needed. */
@Mixin(PreparedRenderType.class)
abstract class PreparedRenderTypeMixin {
    @Inject(method = "draw", at = @At("HEAD"), cancellable = true)
    private void skip(StagedVertexBuffer.ExecuteInfo info, RenderPass pass, RenderPipeline pipeline, CallbackInfo ci) {
        if (Shadows.isDrawing() ? Shadows.ofThing(pipeline) == null : Shadows.replacesSpots() && pipeline.getLocation().getPath().contains("entity_shadow")) {
            ci.cancel();
        }
    }

    @ModifyVariable(method = "draw", at = @At("HEAD"), argsOnly = true)
    private RenderPipeline onlyShape(RenderPipeline pipeline) {
        RenderPipeline shape = Shadows.isDrawing() ? Shadows.ofThing(pipeline) : null;
        return shape == null ? pipeline : shape;
    }
}

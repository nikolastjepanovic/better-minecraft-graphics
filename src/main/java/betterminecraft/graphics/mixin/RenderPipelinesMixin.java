package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Lighting;
import com.mojang.blaze3d.pipeline.RenderPipeline;
import net.minecraft.client.renderer.pipeline.RenderPipelines;
import net.minecraft.client.renderer.pipeline.variant.ParticleRenderPipelineVariant;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Lets the shader of the blocks read the sun and its shadows. */
@Mixin(RenderPipelines.class)
abstract class RenderPipelinesMixin {
    @Redirect(method = "lambda$terrain$0", at = @At(value = "INVOKE",
        target = "Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;withVertexShader(Ljava/lang/String;)Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;"))
    private static RenderPipeline.Builder addLighting(RenderPipeline.Builder builder, String shader) {
        return builder.withVertexShader(shader).withBindGroupLayout(Lighting.LAYOUT);
    }

    /** Creatures, items and particles. */
    @Redirect(method = {"lambda$entity$0", "lambda$item$0", "lambda$block$0"}, at = @At(value = "INVOKE",
        target = "Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;withVertexShader(Ljava/lang/String;)Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;"))
    private static RenderPipeline.Builder addLightingToThings(RenderPipeline.Builder builder, String shader) {
        return builder.withVertexShader(shader).withBindGroupLayout(Lighting.THINGS);
    }

    /** Rain is like glass, so it needs the picture behind it. */
    @Redirect(method = "lambda$particle$0", at = @At(value = "INVOKE",
        target = "Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;withVertexShader(Ljava/lang/String;)Lcom/mojang/blaze3d/pipeline/RenderPipeline$Builder;"))
    private static RenderPipeline.Builder addLightingToParticles(RenderPipeline.Builder builder, String shader, RenderPipelines.ParticleParameters parameters) {
        builder.withVertexShader(shader).withBindGroupLayout(Lighting.THINGS);
        return parameters.variant() == ParticleRenderPipelineVariant.WEATHER ? builder.withBindGroupLayout(Lighting.RAIN).withShaderDefine("WEATHER") : builder;
    }
}

package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Detail;
import betterminecraft.graphics.Logs;
import betterminecraft.graphics.Trees;
import com.mojang.blaze3d.vertex.VertexSorting;
import net.minecraft.client.renderer.SectionBufferBuilderPack;
import net.minecraft.client.renderer.chunk.RenderSectionRegion;
import net.minecraft.core.SectionPos;
import net.minecraft.client.renderer.chunk.SectionCompiler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** New pictures need new shapes. */
@Mixin(SectionCompiler.class)
abstract class SectionCompilerMixin {
    @Inject(method = "<init>", at = @At("RETURN"))
    private void forgetTrees(CallbackInfo ci) {
        Trees.clear();
    }

    @Inject(method = "compile", at = @At("HEAD"))
    private void choose(SectionPos section, RenderSectionRegion region, VertexSorting sorting, SectionBufferBuilderPack buffers, CallbackInfoReturnable<SectionCompiler.Results> ci) {
        Detail.start(section);
        Logs.start();
    }

    @Inject(method = "compile", at = @At("RETURN"))
    private void remember(SectionPos section, RenderSectionRegion region, VertexSorting sorting, SectionBufferBuilderPack buffers, CallbackInfoReturnable<SectionCompiler.Results> ci) {
        Logs.finish();
        ((Detail.Result) (Object) ci.getReturnValue()).betterMinecraftGraphics$setMissing(Detail.finish());
    }
}

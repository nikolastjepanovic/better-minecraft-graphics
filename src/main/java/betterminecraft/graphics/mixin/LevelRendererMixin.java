package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Lighting;
import betterminecraft.graphics.Post;
import betterminecraft.graphics.Sight;
import betterminecraft.graphics.Sky;
import betterminecraft.graphics.Terrain;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.textures.FilterMode;
import java.util.Optional;
import java.util.OptionalDouble;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderPassLayouts;
import net.minecraft.client.renderer.feature.FeatureRenderDispatcher;
import org.spongepowered.asm.mixin.Unique;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LevelTargetBundle;
import net.minecraft.client.renderer.SectionOcclusionGraph;
import net.minecraft.client.renderer.ViewArea;
import net.minecraft.client.renderer.chunk.ChunkSectionsToRender;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import net.minecraft.client.renderer.state.OptionsRenderState;
import net.minecraft.client.renderer.state.level.LevelRenderState;
import net.minecraft.util.Util;
import org.joml.Matrix4fc;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(LevelRenderer.class)
abstract class LevelRendererMixin {
    @Shadow
    @Final
    private ObjectArrayList<SectionRenderDispatcher.RenderSection> visibleSections;
    @Shadow
    @Final
    private LevelRenderState levelRenderState;
    @Shadow
    private ViewArea viewArea;
    @Shadow
    private boolean usingMultiDrawIndirectForTerrain;

    @Shadow
    private SectionRenderDispatcher sectionRenderDispatcher;
    @Shadow
    @Final
    private OptionsRenderState optionsRenderState;

    @Shadow
    @Final
    private LevelTargetBundle targets;

    @Shadow
    @Final
    private SectionOcclusionGraph sectionOcclusionGraph;

    @Inject(method = "render", at = @At("HEAD"))
    private void startFrame(CallbackInfo ci) {
        Terrain.nextFrame();
        if (levelRenderState.cameraRenderState.pos != null) {
            Terrain.camera(levelRenderState.cameraRenderState.pos);
            if (Sight.camera(levelRenderState.cameraRenderState.pos)) {
                sectionOcclusionGraph.invalidate();
            }
        }
        betterminecraft.graphics.Timer.nextFrame();
    }

    @Inject(method = "render", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/LevelRenderer;addMainPass("
        + "Lcom/mojang/blaze3d/framegraph/FrameGraphBuilder;Lnet/minecraft/client/renderer/feature/FeatureRenderDispatcher$PreparedFrame;"
        + "Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;Lnet/minecraft/client/renderer/chunk/ChunkSectionsToRender;Z)V"))
    private void drawShadows(CallbackInfo ci, @Local FeatureRenderDispatcher.PreparedFrame things) {
        Lighting.prepare(levelRenderState, viewArea, usingMultiDrawIndirectForTerrain && sectionRenderDispatcher != null,
            (view, sections) -> Terrain.prepare(sections, sectionRenderDispatcher, view, false, 0, true), things);
    }

    /** Decided once for each frame, so that the game never draws clouds that it did not prepare. */
    @Unique
    private boolean betterMinecraftGraphics$ownClouds;

    @Inject(method = "prepareTranslucents", at = @At("HEAD"))
    private void chooseClouds(CallbackInfo ci) {
        betterMinecraftGraphics$ownClouds = Sky.isActive();
    }

    /** The flat clouds of the game would be in front of ours. */
    @Inject(method = "shouldRenderClouds", at = @At("HEAD"), cancellable = true)
    private void hideFlatClouds(CallbackInfoReturnable<Boolean> cir) {
        if (betterMinecraftGraphics$ownClouds) {
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "prepareChunkRendersIndirect", at = @At("HEAD"), cancellable = true)
    private void prepareFaster(Matrix4fc view, boolean sorted, CallbackInfoReturnable<ChunkSectionsToRender> ci) {
        if (sectionRenderDispatcher != null) {
            ci.setReturnValue(Terrain.prepare(visibleSections, sectionRenderDispatcher, view, sorted, Util.toMillis(optionsRenderState.chunkSectionFadeInTime), false));
        }
    }

    /** While something is drawn, nothing can be read. So the drawing stops for a moment before the water. */
    @WrapOperation(method = "lambda$addMainPass$0", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/LevelRenderer;executeClassicTransparency("
        + "Lnet/minecraft/client/renderer/chunk/ChunkSectionsToRender;Lnet/minecraft/client/renderer/chunk/ChunkSectionsToRender$ImprovedFogTextures;"
        + "Lnet/minecraft/client/renderer/feature/FeatureRenderDispatcher$PreparedFrame;Lcom/mojang/renderpearl/api/commands/RenderPass;Z)V"))
    private void copyBeforeWater(LevelRenderer self, ChunkSectionsToRender chunks, ChunkSectionsToRender.ImprovedFogTextures fog, FeatureRenderDispatcher.PreparedFrame frame,
        RenderPass pass, boolean flag, Operation<Void> original) {
        betterminecraft.graphics.Timer.mark("things", pass);
        pass.close();
        Post.copyScene();
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        betterMinecraftGraphics$second = RenderSystem.getDevice().createCommandEncoder().createRenderPass(() -> "Water", RenderPassLayouts.COLOR_DEPTH,
            main.getColorTextureView(), Optional.empty(), main.getDepthTextureView(), OptionalDouble.empty());
        RenderSystem.bindDefaultUniforms(betterMinecraftGraphics$second);
        // the inside of a boat stays dry: with a boat in sight the water asks for this picture
        betterMinecraftGraphics$second.setUniform("WaterMaskSampler", targets.waterMask.get().getColorTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
        Post.bindScene(betterMinecraftGraphics$second);
        original.call(self, chunks, fog, frame, betterMinecraftGraphics$second, flag);
    }

    @WrapOperation(method = "lambda$addMainPass$0", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;close()V"))
    private void closeLast(RenderPass pass, Operation<Void> original) {
        RenderPass second = betterMinecraftGraphics$second;
        betterMinecraftGraphics$second = null;
        original.call(second == null ? pass : second);
    }

    @Unique
    private RenderPass betterMinecraftGraphics$second;

    @Inject(method = "render", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/framegraph/FrameGraphBuilder;execute("
        + "Lcom/mojang/blaze3d/resource/GraphicsResourceAllocator;Lcom/mojang/blaze3d/framegraph/FrameGraphBuilder$Inspector;)V", shift = At.Shift.AFTER))
    private void finishPicture(CallbackInfo ci) {
        Post.finish();
    }
}

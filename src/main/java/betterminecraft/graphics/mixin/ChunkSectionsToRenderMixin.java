package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Lighting;
import betterminecraft.graphics.Shadows;
import betterminecraft.graphics.Timer;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.textures.GpuSampler;
import com.mojang.renderpearl.api.textures.GpuTextureView;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.ChunkSectionsToRender;
import net.minecraft.client.renderer.oit.OitStage;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ChunkSectionsToRender.class)
abstract class ChunkSectionsToRenderMixin {
    @Inject(method = "renderLayers", at = @At("HEAD"))
    private void bindLighting(ChunkSectionLayer[] layers, GpuSampler sampler, RenderPass pass, GpuTextureView atlas, GpuTextureView light, ChunkSectionsToRender.ImprovedFogTextures fog,
        boolean wireframe, OitStage stage, boolean waterMask, CallbackInfo ci) {
        if (Shadows.isDrawing()) {
            return;
        }
        if (stage == null && !wireframe && !layers[0].translucent() && (Object) this instanceof ChunkSectionsToRender.DrawIndirect && !Boolean.getBoolean("bmg.nodepth")) {
            Timer.mark("sky", pass);
            Shadows.drawDepth(pass, () -> ((ChunkSectionsToRender) (Object) this).renderLayers(layers, sampler, pass, atlas, light, fog, false, null, false));
            Timer.mark("depth", pass);
        }
        Lighting.bind(pass);
    }

    @Inject(method = "renderLayers", at = @At("TAIL"))
    private void measure(ChunkSectionLayer[] layers, GpuSampler sampler, RenderPass pass, GpuTextureView atlas, GpuTextureView light, ChunkSectionsToRender.ImprovedFogTextures fog,
        boolean wireframe, OitStage stage, boolean waterMask, CallbackInfo ci) {
        if (!Shadows.isDrawing()) {
            Timer.mark(layers[0].translucent() ? "water" : "blocks", pass);
        }
    }
}

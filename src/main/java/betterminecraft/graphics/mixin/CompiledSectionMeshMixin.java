package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Detail;
import betterminecraft.graphics.Sight;
import betterminecraft.graphics.Terrain;
import net.minecraft.client.renderer.chunk.CompiledSectionMesh;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.SectionCompiler;
import net.minecraft.client.renderer.chunk.TranslucencyPointOfView;
import net.minecraft.client.renderer.chunk.VisibilitySet;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.Unique;

@Mixin(CompiledSectionMesh.class)
abstract class CompiledSectionMeshMixin implements Terrain.Shape, Sight.Openings {
    @Shadow
    @Final
    private VisibilitySet visibilitySet;
    @Unique
    private int betterMinecraftGraphics$missing;
    @Unique
    private Terrain.Section betterMinecraftGraphics$section;
    @Unique
    private int[] betterMinecraftGraphics$levels;

    @Inject(method = "<init>", at = @At("RETURN"))
    private void rememberLevels(TranslucencyPointOfView view, SectionCompiler.Results results, long time, CallbackInfo ci) {
        int[] levels = new int[ChunkSectionLayer.values().length * 3];
        results.renderedLayers.forEach((layer, mesh) -> {
            levels[layer.ordinal() * 3] = ((Terrain.Levels) mesh).betterMinecraftGraphics$far();
            levels[layer.ordinal() * 3 + 1] = ((Terrain.Levels) mesh).betterMinecraftGraphics$near();
            levels[layer.ordinal() * 3 + 2] = ((Terrain.Levels) mesh).betterMinecraftGraphics$plants();
        });
        betterMinecraftGraphics$levels = levels;
        betterMinecraftGraphics$missing = ((Detail.Result) (Object) results).betterMinecraftGraphics$missing();
    }

    @Override
    public int betterMinecraftGraphics$missing() {
        return betterMinecraftGraphics$missing;
    }

    @Override
    public int[] betterMinecraftGraphics$openings() {
        return ((Sight.Openings) visibilitySet).betterMinecraftGraphics$openings();
    }

    @Override
    public void betterMinecraftGraphics$setOpenings(int[] openings) {
        ((Sight.Openings) visibilitySet).betterMinecraftGraphics$setOpenings(openings);
    }

    @Override
    public int[] betterMinecraftGraphics$levels() {
        return betterMinecraftGraphics$levels;
    }

    @Override
    public Terrain.Section betterMinecraftGraphics$section() {
        return betterMinecraftGraphics$section;
    }

    @Override
    public void betterMinecraftGraphics$setSection(Terrain.Section section) {
        betterMinecraftGraphics$section = section;
    }
}

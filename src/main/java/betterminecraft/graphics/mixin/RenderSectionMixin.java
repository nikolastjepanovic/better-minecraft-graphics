package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Terrain;
import net.minecraft.client.renderer.chunk.SectionMesh;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(SectionRenderDispatcher.RenderSection.class)
abstract class RenderSectionMixin implements Terrain.Section {
    @Unique
    private volatile boolean betterMinecraftGraphics$changed = true;
    @Unique
    private int[] betterMinecraftGraphics$data;
    @Unique
    private volatile boolean betterMinecraftGraphics$asked;

    @Override
    public boolean betterMinecraftGraphics$ask() {
        boolean first = !betterMinecraftGraphics$asked;
        betterMinecraftGraphics$asked = true;
        return first;
    }

    @Inject(method = "setSectionMesh", at = @At("RETURN"))
    private void newShape(SectionMesh mesh, CallbackInfoReturnable<SectionMesh> ci) {
        betterMinecraftGraphics$asked = false;
        betterMinecraftGraphics$changed = true;
    }

    @Inject(method = {"reset", "setSectionNode"}, at = @At("RETURN"))
    private void newPlace(CallbackInfo ci) {
        betterMinecraftGraphics$asked = false;
        betterMinecraftGraphics$changed = true;
    }

    @Override
    public boolean betterMinecraftGraphics$isChanged() {
        return betterMinecraftGraphics$changed;
    }

    @Override
    public void betterMinecraftGraphics$setChanged(boolean changed) {
        betterMinecraftGraphics$changed = changed;
    }

    @Override
    public int[] betterMinecraftGraphics$data() {
        return betterMinecraftGraphics$data;
    }

    @Override
    public void betterMinecraftGraphics$setData(int[] data) {
        betterMinecraftGraphics$data = data;
    }
}

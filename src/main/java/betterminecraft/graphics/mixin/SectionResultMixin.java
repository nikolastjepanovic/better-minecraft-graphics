package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Detail;
import net.minecraft.client.renderer.chunk.SectionCompiler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(SectionCompiler.Results.class)
abstract class SectionResultMixin implements Detail.Result {
    @Unique
    private int betterMinecraftGraphics$missing;

    @Override
    public int betterMinecraftGraphics$missing() {
        return betterMinecraftGraphics$missing;
    }

    @Override
    public void betterMinecraftGraphics$setMissing(int missing) {
        betterMinecraftGraphics$missing = missing;
    }
}

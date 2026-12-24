package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sight;
import net.minecraft.client.renderer.chunk.VisibilitySet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(VisibilitySet.class)
abstract class VisibilitySetMixin implements Sight.Openings {
    @Unique
    private int[] betterMinecraftGraphics$openings;

    @Override
    public int[] betterMinecraftGraphics$openings() {
        return betterMinecraftGraphics$openings;
    }

    @Override
    public void betterMinecraftGraphics$setOpenings(int[] openings) {
        betterMinecraftGraphics$openings = openings;
    }
}

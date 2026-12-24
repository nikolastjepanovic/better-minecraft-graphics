package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sight;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(targets = "net.minecraft.client.renderer.SectionOcclusionGraph$Node")
abstract class SearchStepMixin implements Sight.Step {
    @Unique
    private final Sight.Seen betterMinecraftGraphics$seen = new Sight.Seen();

    @Override
    public Sight.Seen betterMinecraftGraphics$seen() {
        return betterMinecraftGraphics$seen;
    }
}

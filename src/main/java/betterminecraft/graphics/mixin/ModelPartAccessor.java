package betterminecraft.graphics.mixin;

import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(ModelPart.class)
interface ModelPartAccessor {
    @Accessor("cubes")
    java.util.List<ModelPart.Cube> betterMinecraftGraphics$cubes();
}

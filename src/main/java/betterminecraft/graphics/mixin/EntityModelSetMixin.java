package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Body;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Tells the boxes of living things that they are round. */
@Mixin(EntityModelSet.class)
abstract class EntityModelSetMixin {
    @Inject(method = "bakeLayer", at = @At("RETURN"))
    private void roundBodies(ModelLayerLocation layer, CallbackInfoReturnable<ModelPart> cir) {
        float round = Body.roundness(layer.toString());
        String name = layer.toString();
        if (name.contains("chest#") || name.contains("double_chest")) {
            ModelPart chest = cir.getReturnValue();
            if (chest.hasChild("lid")) {
                for (ModelPart.Cube cube : ((ModelPartAccessor) (Object) chest.getChild("lid")).betterMinecraftGraphics$cubes()) {
                    ((Body.Shaped) (Object) cube).betterMinecraftGraphics$round(Body.VAULT);
                }
            }
        }
        if (round > 0) {
            for (ModelPart part : cir.getReturnValue().getAllParts()) {
                for (ModelPart.Cube cube : ((ModelPartAccessor) (Object) part).betterMinecraftGraphics$cubes()) {
                    ((Body.Shaped) (Object) cube).betterMinecraftGraphics$round(round);
                }
            }
        }
    }
}

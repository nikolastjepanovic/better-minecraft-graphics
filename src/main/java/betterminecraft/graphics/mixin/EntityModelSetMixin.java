package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Body;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Tells the boxes of living things that they are round, and keeps lids apart from what they close. */
@Mixin(EntityModelSet.class)
abstract class EntityModelSetMixin {
    /** So much larger than the box under it, about a hundredth of a pixel to each side. */
    @Unique
    private static final float betterMinecraftGraphics$LID = 1.002F;

    /**
     * The sides of a lid lie in the same place as the sides of the box, and they overlap. The graphics card then takes one or the other
     * for each point, which draws flickering lines while the lid moves. A lid that is a hair larger is always in front.
     */
    @Unique
    private static void betterMinecraftGraphics$separateLid(String name, ModelPart model) {
        if (!name.contains("chest") && !name.contains("shulker") || !model.hasChild("lid")) {
            return;
        }
        ModelPart lid = model.getChild("lid");
        float left = 16, right = -16, back = 16, front = -16;
        for (ModelPart.Cube cube : ((ModelPartAccessor) (Object) lid).betterMinecraftGraphics$cubes()) {
            left = Math.min(left, cube.minX);
            right = Math.max(right, cube.maxX);
            back = Math.min(back, cube.minZ);
            front = Math.max(front, cube.maxZ);
        }
        // Half of a double chest does not grow over the other half
        float middle = left == 0 ? 0 : right == 16 ? 16 : (left + right) / 2, more = betterMinecraftGraphics$LID - 1;
        lid.x -= middle * more;
        lid.z -= (back + front) / 2 * more;
        lid.xScale *= betterMinecraftGraphics$LID;
        lid.zScale *= betterMinecraftGraphics$LID;
        lid.setInitialPose(lid.storePose());
    }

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
        betterMinecraftGraphics$separateLid(name, cir.getReturnValue());
        if (round > 0) {
            for (ModelPart part : cir.getReturnValue().getAllParts()) {
                for (ModelPart.Cube cube : ((ModelPartAccessor) (Object) part).betterMinecraftGraphics$cubes()) {
                    ((Body.Shaped) (Object) cube).betterMinecraftGraphics$round(round);
                }
            }
        }
    }
}

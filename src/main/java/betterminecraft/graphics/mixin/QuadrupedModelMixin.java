package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Walk;
import net.minecraft.client.model.QuadrupedModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Sheep, pigs, cows and other animals with four legs move like real ones. */
@Mixin(QuadrupedModel.class)
abstract class QuadrupedModelMixin {
    @Shadow
    @Final
    protected ModelPart head;
    @Shadow
    @Final
    protected ModelPart body;
    @Shadow
    @Final
    protected ModelPart rightHindLeg;
    @Shadow
    @Final
    protected ModelPart leftHindLeg;
    @Shadow
    @Final
    protected ModelPart rightFrontLeg;
    @Shadow
    @Final
    protected ModelPart leftFrontLeg;

    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;)V", at = @At("TAIL"))
    private void walkLikeAnAnimal(LivingEntityRenderState state, CallbackInfo ci) {
        Walk.pose(state, head, body, leftHindLeg, leftFrontLeg, rightHindLeg, rightFrontLeg);
    }
}

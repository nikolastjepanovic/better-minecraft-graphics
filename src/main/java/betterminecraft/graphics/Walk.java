package betterminecraft.graphics;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.util.Mth;

/**
 * How animals with four legs move. Walking, they set down one foot after the other: left hind, left front, right hind, right front.
 * When they hurry they trot, and the feet across from each other move together.
 */
public final class Walk {
    private static final float STEP = 0.6662f / Mth.TWO_PI;
    /** Part of a step in which the foot stands on the ground. */
    private static final float STANDING = 0.64f;

    private Walk() {
    }

    public static void pose(LivingEntityRenderState state, ModelPart head, ModelPart body, ModelPart leftHind, ModelPart leftFront, ModelPart rightHind, ModelPart rightFront) {
        float speed = Math.min(state.walkAnimationSpeed, 1);
        float stride = state.walkAnimationPos * STEP;
        float hurry = Math.clamp((speed - 0.55f) / 0.25f, 0.0f, 1.0f);
        float size = state.isBaby ? 0.5f : 1;
        leg(leftHind, stride, speed, size);
        leg(leftFront, stride + Mth.lerp(hurry, 0.25f, 0.5f), speed, size);
        leg(rightHind, stride + 0.5f, speed, size);
        leg(rightFront, stride + Mth.lerp(hurry, 0.75f, 1.0f), speed, size);

        // The body rises and falls twice in a step and leans towards the legs that stand
        float moving = Math.min(speed * 2.2f, 1);
        float bob = Mth.sin(stride * 2 * Mth.TWO_PI) * 0.32f * moving * size;
        body.y += bob;
        body.zRot += Mth.sin(stride * Mth.TWO_PI) * 0.035f * moving;
        body.yRot += Mth.sin(stride * Mth.TWO_PI + 0.9f) * 0.025f * moving;
        // The head swings against the front legs to keep the balance
        head.y += bob * 0.6f;
        head.z += Mth.sin(stride * 2 * Mth.TWO_PI + 1.1f) * 0.45f * moving * size;
        head.xRot += Mth.sin(stride * 2 * Mth.TWO_PI + 0.6f) * 0.075f * moving;

        // Standing still, it breathes and looks around a little.
        float time = state.ageInTicks / 20;
        float calm = 1 - moving;
        float breath = Mth.sin(time * 2.1f);
        body.xScale *= 1 + 0.012f * breath;
        body.zScale *= 1 + 0.016f * breath;
        head.y += breath * 0.10f * size;
        head.xRot += calm * (0.045f * Mth.sin(time * 0.53f) + 0.02f * Mth.sin(time * 1.31f));
        head.zRot += calm * 0.035f * Mth.sin(time * 0.37f);
        head.yRot += calm * 0.05f * Mth.sin(time * 0.29f);
    }

    /** On the ground the foot goes back evenly, in the air it swings forward fast and high. */
    private static void leg(ModelPart leg, float step, float speed, float size) {
        step = Mth.frac(step);
        float reach = Math.min(speed * 1.15f, 0.75f), swing, lift = 0;
        if (step < STANDING) {
            swing = 1 - 2 * step / STANDING;
        } else {
            float air = (step - STANDING) / (1 - STANDING);
            swing = -Mth.cos(air * Mth.PI);
            lift = Mth.sin(air * Mth.PI);
        }
        // A positive turn moves the foot backwards
        leg.xRot = -swing * reach - lift * 0.18f * Math.min(speed * 2, 1);
        leg.y -= lift * 1.3f * Math.min(speed * 2, 1) * size;
    }
}

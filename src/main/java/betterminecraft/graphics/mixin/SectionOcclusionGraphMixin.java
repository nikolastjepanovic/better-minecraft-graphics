package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Sight;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.llamalad7.mixinextras.sugar.Share;
import com.llamalad7.mixinextras.sugar.ref.LocalRef;
import java.util.Queue;
import net.minecraft.client.renderer.Octree;
import net.minecraft.client.renderer.SectionOcclusionGraph;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher.RenderSection;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/** The search for everything that can be seen also looks whether there is a straight way from the camera. */
@Mixin(SectionOcclusionGraph.class)
abstract class SectionOcclusionGraphMixin {
    @Unique
    private static final String BMG$NODE = "Lnet/minecraft/client/renderer/SectionOcclusionGraph$Node;";

    @WrapOperation(method = "runUpdates", at = @At(value = "INVOKE", target = "Ljava/util/Queue;poll()Ljava/lang/Object;"))
    private Object rememberStep(Queue<?> queue, Operation<Object> original, @Local(argsOnly = true) Vec3 camera, @Share("step") LocalRef<SectionOcclusionGraph.Node> step, @Share("pass") LocalRef<Sight.Pass> pass) {
        SectionOcclusionGraph.Node node = (SectionOcclusionGraph.Node) original.call(queue);
        if (pass.get() == null) {
            pass.set(new Sight.Pass(camera));
        }
        step.set(node);
        Sight.Seen seen = ((Sight.Step) node).betterMinecraftGraphics$seen();
        seen.done = true;
        if (!node.hasSourceDirections()) {
            seen.start();
        }
        return node;
    }

    @WrapOperation(method = "runUpdates", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/SectionOcclusionGraph;getRelativeFrom("
        + "JLnet/minecraft/client/renderer/chunk/SectionRenderDispatcher$RenderSection;Lnet/minecraft/core/Direction;)Lnet/minecraft/client/renderer/chunk/SectionRenderDispatcher$RenderSection;"))
    private RenderSection look(SectionOcclusionGraph self, long camera, RenderSection from, Direction direction, Operation<RenderSection> original, @Local(argsOnly = true) boolean smart,
        @Share("step") LocalRef<SectionOcclusionGraph.Node> step, @Share("pass") LocalRef<Sight.Pass> pass) {
        SectionOcclusionGraph.Node node = step.get();
        if (smart && node.hasDirection(direction.getOpposite())) {
            return null; // never back towards the camera
        }
        RenderSection to = original.call(self, camera, from, direction);
        if (to != null && smart) {
            pass.get().look(((Sight.Step) node).betterMinecraftGraphics$seen(), from, to, direction);
        }
        return to;
    }

    @WrapOperation(method = "runUpdates", at = @At(value = "INVOKE", target = BMG$NODE + "addSourceDirection(Lnet/minecraft/core/Direction;)V"))
    private void seeMore(SectionOcclusionGraph.Node node, Direction direction, Operation<Void> original, @Local(argsOnly = true) Queue<SectionOcclusionGraph.Node> queue,
        @Local(argsOnly = true) boolean smart, @Share("pass") LocalRef<Sight.Pass> pass) {
        original.call(node, direction);
        Sight.Seen seen = ((Sight.Step) node).betterMinecraftGraphics$seen();
        if (smart && pass.get().arrive(seen) && seen.done) {
            // What is behind it can be seen better now
            seen.done = false;
            queue.add(node);
        }
    }

    @ModifyExpressionValue(method = "runUpdates", at = @At(value = "NEW", target = "net/minecraft/client/renderer/SectionOcclusionGraph$Node"))
    private SectionOcclusionGraph.Node seeFirst(SectionOcclusionGraph.Node node, @Local(argsOnly = true) boolean smart, @Share("pass") LocalRef<Sight.Pass> pass) {
        if (smart) {
            pass.get().arrive(((Sight.Step) node).betterMinecraftGraphics$seen());
        } else {
            ((Sight.Step) node).betterMinecraftGraphics$seen().start();
        }
        return node;
    }

    /** What cannot be seen stays part of the search, but it is neither prepared nor drawn. */
    @WrapOperation(method = "runUpdates", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/Octree;add(Lnet/minecraft/client/renderer/chunk/SectionRenderDispatcher$RenderSection;)Z"))
    private boolean onlyWhatIsSeen(Octree all, RenderSection section, Operation<Boolean> original, @Share("step") LocalRef<SectionOcclusionGraph.Node> step) {
        return ((Sight.Step) step.get()).betterMinecraftGraphics$seen().isNeeded() && original.call(all, section);
    }
}

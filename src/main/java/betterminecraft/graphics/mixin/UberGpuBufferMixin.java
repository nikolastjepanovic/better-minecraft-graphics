package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Terrain;
import com.mojang.blaze3d.vertex.UberGpuBuffer;
import java.util.Map;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Notices when a shape gets or loses its place on the graphics card. */
@Mixin(UberGpuBuffer.class)
abstract class UberGpuBufferMixin {
    @Redirect(method = "uploadStagedAllocations", at = @At(value = "INVOKE", target = "Ljava/util/Map;put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;"))
    private Object stored(Map<Object, Object> places, Object shape, Object place) {
        Object old = places.put(shape, place);
        betterMinecraftGraphics$changed(shape);
        return old;
    }

    @Redirect(method = "freeAllocation", at = @At(value = "INVOKE", target = "Ljava/util/Map;remove(Ljava/lang/Object;)Ljava/lang/Object;"))
    private Object removed(Map<Object, Object> places, Object shape) {
        Object old = places.remove(shape);
        betterMinecraftGraphics$changed(shape);
        return old;
    }

    @Unique
    private static void betterMinecraftGraphics$changed(Object shape) {
        if (shape instanceof Terrain.Shape known) {
            Terrain.Section section = known.betterMinecraftGraphics$section();
            if (section != null) {
                section.betterMinecraftGraphics$setChanged(true);
            }
        }
    }
}

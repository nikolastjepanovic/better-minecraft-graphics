package betterminecraft.graphics.mixin;

import net.minecraft.client.renderer.texture.atlas.SpriteSource;
import net.minecraft.client.renderer.texture.atlas.sources.DirectoryLister;
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The pictures of depth and shine are not blocks. Without this they would take two thirds of the memory for nothing. */
@Mixin(DirectoryLister.class)
abstract class DirectoryListerMixin {
    @Inject(method = "lambda$run$0", at = @At("HEAD"), cancellable = true)
    private void skipSurfaces(FileToIdConverter converter, SpriteSource.Output output, Identifier file, Resource resource, CallbackInfo ci) {
        String path = file.getPath();
        if (path.startsWith("textures/block/") && (path.endsWith("_n.png") || path.endsWith("_s.png"))) {
            ci.cancel();
        }
    }
}

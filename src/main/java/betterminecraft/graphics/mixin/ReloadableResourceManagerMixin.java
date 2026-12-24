package betterminecraft.graphics.mixin;

import betterminecraft.graphics.GameShaders;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.server.packs.resources.ReloadableResourceManager;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Loads our shaders right after the ones of the game. */
@Mixin(ReloadableResourceManager.class)
abstract class ReloadableResourceManagerMixin {
    @Shadow
    @Final
    private PackType type;

    @ModifyVariable(method = "createReload", at = @At("HEAD"), argsOnly = true)
    private List<PackResources> addShaders(List<PackResources> selected) {
        if (type != PackType.CLIENT_RESOURCES) {
            return selected;
        }
        List<PackResources> packs = new ArrayList<>(selected);
        PackLocationInfo info = new PackLocationInfo("better-minecraft-graphics", Component.literal("Better Minecraft Graphics"), PackSource.BUILT_IN, Optional.empty());
        // While working on the shaders they can be read from a folder instead
        String folder = System.getProperty("bmg.pack");
        packs.add(Math.min(1, packs.size()), GameShaders.pack(info, folder != null ? java.nio.file.Path.of(folder)
            : FabricLoader.getInstance().getModContainer("better-minecraft-graphics").orElseThrow().findPath("pack").orElseThrow()));
        return packs;
    }
}

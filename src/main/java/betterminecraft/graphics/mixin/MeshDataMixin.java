package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Terrain;
import com.mojang.blaze3d.vertex.MeshData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(MeshData.class)
abstract class MeshDataMixin implements Terrain.Levels {
    @Unique
    private int betterMinecraftGraphics$far, betterMinecraftGraphics$near, betterMinecraftGraphics$plants;

    @Override
    public int betterMinecraftGraphics$far() {
        return betterMinecraftGraphics$far;
    }

    @Override
    public int betterMinecraftGraphics$near() {
        return betterMinecraftGraphics$near;
    }

    @Override
    public int betterMinecraftGraphics$plants() {
        return betterMinecraftGraphics$plants;
    }

    @Override
    public void betterMinecraftGraphics$setLevels(int far, int near, int plants) {
        betterMinecraftGraphics$plants = plants;
        betterMinecraftGraphics$far = far;
        betterMinecraftGraphics$near = near;
    }
}

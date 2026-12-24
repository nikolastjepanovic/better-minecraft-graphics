package betterminecraft.graphics.mixin;

import betterminecraft.graphics.Terrain;
import betterminecraft.graphics.Trees;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.SectionBufferBuilder;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Sorts the faces of a section: first those for far away, then those that are always there, then small plants, then those for nearby. */
@Mixin(SectionBufferBuilder.class)
abstract class SectionBufferBuilderMixin {
    @Shadow
    private int vertices;
    @Shadow
    @Final
    private ChunkSectionLayer layer;
    @Shadow
    @Final
    private ArrayList<BakedQuad> bakedQuads;

    /** Where the number of the shape stands in what is stored for a face. */
    @Unique
    private static final int SHAPE = 20;

    @Inject(method = "storeMesh", at = @At("RETURN"))
    private void sort(CallbackInfoReturnable<MeshData> ci) {
        MeshData mesh = ci.getReturnValue();
        if (mesh == null || layer.translucent()) {
            return;
        }
        byte[] levels = null;
        for (int i = 0; i < bakedQuads.size(); i++) {
            int level = Trees.level(bakedQuads.get(i));
            if (level != 0) {
                if (levels == null) {
                    levels = new byte[bakedQuads.size()];
                }
                levels[i] = (byte) level;
            }
        }
        if (levels == null) {
            return;
        }
        ByteBuffer faces = mesh.vertexBuffer().duplicate().order(ByteOrder.nativeOrder());
        int count = vertices / 4, size = layer.vertexBufferFaceSize(), start = faces.position();
        int[] ends = new int[4];
        for (int i = 0; i < count; i++) {
            ends[levels[faces.getInt(start + i * size + SHAPE)]]++;
        }
        int far = ends[1], near = ends[2], plants = ends[3];
        int[] next = {far, 0, count - near, count - near - plants};
        byte[] all = new byte[count * size], sorted = new byte[count * size];
        faces.get(start, all);
        for (int i = 0; i < count; i++) {
            System.arraycopy(all, i * size, sorted, next[levels[faces.getInt(start + i * size + SHAPE)]]++ * size, size);
        }
        faces.put(start, sorted);
        ((Terrain.Levels) mesh).betterMinecraftGraphics$setLevels(far, near, plants);
    }
}

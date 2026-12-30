package betterminecraft.graphics;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Function;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.resources.IoSupplier;

/**
 * Adds our light to the shaders of the game while the game starts. The shaders belong to Mojang, so this mod
 * brings only its own lines and the places where they go, and takes the rest from the copy of the player.
 */
public final class GameShaders {
    private static final String LIT = "#if !defined(EMISSIVE) && !defined(OIT_ALPHA_ONLY)\n";
    private static final String NORMAL = "mat3(ViewToWorld) * (mat3(ModelViewMat) * Normal)";
    private static final String FACE_THE_EYE = "    if (dot(normal, thingPosition) > 0.0) normal = -normal;\n";
    private static final String PLAIN_COLOR = "        vertexColor = Color;\n";
    private static final String GLINT = """
            #ifdef GLINT
            vec4 glint = GlintAlpha * texture(GlintSampler, texCoordGlint);
            color.rgb += glint.rgb * glint.rgb * 0.30; // so that wood stays wood, and diamond stays diamond
            #endif
        """;

    private GameShaders() {
    }

    /** The folder with our files, together with the changed shaders of the game. */
    public static PackResources pack(PackLocationInfo info, Path folder) {
        Map<Identifier, byte[]> made = new TreeMap<>();
        write(GameShaders::fromGame).forEach((name, text) -> made.put(Identifier.parse(name), text.getBytes(StandardCharsets.UTF_8)));
        return new PathPackResources(info, folder) {
            @Override
            public IoSupplier<InputStream> getResource(PackType type, Identifier id) {
                byte[] text = type == PackType.CLIENT_RESOURCES ? made.get(id) : null;
                return text != null ? () -> new ByteArrayInputStream(text) : super.getResource(type, id);
            }

            @Override
            public void listResources(PackType type, String namespace, String path, ResourceOutput output) {
                super.listResources(type, namespace, path, output);
                if (type == PackType.CLIENT_RESOURCES) {
                    made.forEach((id, text) -> {
                        if (id.getNamespace().equals(namespace) && id.getPath().startsWith(path + "/")) {
                            output.accept(id, () -> new ByteArrayInputStream(text));
                        }
                    });
                }
            }
        };
    }

    private static String fromGame(String name) {
        String path = "/assets/minecraft/shaders/core/" + name;
        try (InputStream in = Minecraft.class.getResourceAsStream(path)) {
            if (in == null) {
                throw new IllegalStateException("The game has no shader " + path);
            }
            return new String(in.readAllBytes(), StandardCharsets.UTF_8).replace("\r\n", "\n");
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read the shader " + path, e);
        }
    }

    /** All changed shaders by name. {@code game} gives the original text of a file in {@code shaders/core}. */
    public static Map<String, String> write(Function<String, String> game) {
        Map<String, String> made = new TreeMap<>();
        made.put("bmg:shaders/core/shadow.vsh", shadow(game.apply("terrain.vsh")));
        made.put("minecraft:shaders/core/terrain.vsh", terrainPlaces(game.apply("terrain.vsh")));
        made.put("minecraft:shaders/core/terrain.fsh", terrainColors(game.apply("terrain.fsh")));
        things(made, game, "entity", NORMAL, """
                    #ifdef PER_FACE_LIGHTING
                    vertexPerFaceColorBack = vertexPerFaceColorFront = Color;
                    #else
                    vertexColor = Color;
                    #endif
            """, """
                #ifndef NO_OVERLAY
                color.rgb = mix(overlayColor.rgb, color.rgb, overlayColor.a);
                #endif
            """, FACE_THE_EYE, GLINT);
        things(made, game, "item", NORMAL, PLAIN_COLOR, "    color.rgb = mix(overlayColor.rgb, color.rgb, overlayColor.a);\n", FACE_THE_EYE, GLINT);
        things(made, game, "block", "vec3(0.0)", PLAIN_COLOR, "", FACE_THE_EYE, "");
        // Particles always look at the eye, so they get light from everywhere
        things(made, game, "particle", "vec3(0.0)", PLAIN_COLOR, "", "    normal = normalize(SunDirection.xyz + vec3(0.0, 0.8, 0.0));\n", "");
        made.computeIfPresent("minecraft:shaders/core/particle.fsh", (name, text) -> rain(text));
        return made;
    }

    /** Blocks as the sun sees them: only their place and the holes in their picture. */
    private static String shadow(String text) {
        for (String include : new String[] {"fog", "projection", "sample_lightmap"}) {
            text = put(text, "#include <minecraft:" + include + ".glsl>\n", "");
        }
        text = put(text, "#ifndef OIT_ALPHA_ONLY\nuniform sampler2D Sampler2;\n#endif\n\n", "");
        text = text.substring(0, at(text, "layout(location = 0) out float spherical")) + "layout(location = 0) out vec2 texCoord0;\n\n" + text.substring(at(text, "vec3 unpackPosition"));
        text = text.substring(0, at(text, "void main()")) + """
            void main() {
                VertexData vertexData = decodeVertex(TerrainVertexBuffer, BufferStartOffsets, gl_VertexIndex);
                gl_Position = ModelViewMat * vec4(vertexData.position + (ChunkPosition - CameraBlockPos) + CameraOffset, 1.0);
                texCoord0 = vertexData.UV0;
            #ifdef EYE
                // Exactly the same place as in the shader that paints the blocks
                vec3 pos = vertexData.position + (ChunkPosition - CameraBlockPos) + CameraOffset;
                vec2 middle = (vertexData.UV0 + decodeVertex(TerrainVertexBuffer, BufferStartOffsets, gl_VertexIndex ^ 2).UV0) * 0.5;
                pos += wind(vertexData.position + vec3(ChunkPosition.x & 1023, ChunkPosition.y, ChunkPosition.z & 1023), vertexData.UV0, middle, vertexData.UV2.y * 1.066);
                gl_Position = ProjMat * ModelViewMat * vec4(pos, 1.0);
            #elif defined(ALPHA_CUTOUT)
                vec2 center = (vertexData.UV0 + decodeVertex(TerrainVertexBuffer, BufferStartOffsets, gl_VertexIndex ^ 2).UV0) * 0.5;
                vec3 place = vertexData.position + vec3(ChunkPosition.x & 1023, ChunkPosition.y, ChunkPosition.z & 1023);
                gl_Position += ModelViewMat * vec4(wind(place, vertexData.UV0, center, vertexData.UV2.y * 1.066), 0.0);
                // A flame throws no shadow
                if (abs(textureLod(Kinds, center, 0.0).g - 0.97) < 0.01) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
            #endif
            }
            """;
        return before(text, "uniform usamplerBuffer", "#ifdef EYE\n#include <minecraft:projection.glsl>\n#endif\n#include <bmg:sun.glsl>\n#include <bmg:wind.glsl>\n\n");
    }

    private static String terrainPlaces(String text) {
        text = after(text, "layout(location = 4) out float chunkVisibility;", """

            layout(location = 5) out vec3 worldPosition;
            layout(location = 6) out vec2 lightLevels;
            layout(location = 7) flat out vec3 faceNormal;
            layout(location = 8) flat out vec4 tileBounds; // the part of the picture this face shows
            layout(location = 9) flat out vec3 alongU;     // way in the world for one whole picture
            layout(location = 10) flat out vec3 alongV;""");
        // Our light comes later, for every pixel
        text = put(text, "* sample_lightmap(Sampler2, vertexData.UV2);", ";");
        text = before(text, "void main() {", """
            vec2 cornerOfPicture(usamplerBuffer vertexBuffer, int quad, int corner) {
                int at = quad + corner * PER_BAKED_FACE_VERTEX_INCREMENT;
                return uintBitsToFloat(uvec2(texelFetch(vertexBuffer, at).w, texelFetch(vertexBuffer, at + 1).r));
            }

            // Exact, unlike what can be measured on the screen
            vec3 normalOfFace(usamplerBuffer vertexBuffer, ivec2 offsets, int face) {
                int quad = offsets.y + int(texelFetch(vertexBuffer, offsets.x + face * PER_FACE_INCREMENT + 1).y) * PER_BAKED_FACE_INCREMENT;
                vec3 a = uintBitsToFloat(texelFetch(vertexBuffer, quad).xyz);
                vec3 b = uintBitsToFloat(texelFetch(vertexBuffer, quad + PER_BAKED_FACE_VERTEX_INCREMENT).xyz);
                vec3 c = uintBitsToFloat(texelFetch(vertexBuffer, quad + 2 * PER_BAKED_FACE_VERTEX_INCREMENT).xyz);
                vec3 d = uintBitsToFloat(texelFetch(vertexBuffer, quad + 3 * PER_BAKED_FACE_VERTEX_INCREMENT).xyz);
                vec2 ta = cornerOfPicture(vertexBuffer, quad, 0), tb = cornerOfPicture(vertexBuffer, quad, 1), tc = cornerOfPicture(vertexBuffer, quad, 2), td = cornerOfPicture(vertexBuffer, quad, 3);
                tileBounds = vec4(min(min(ta, tb), min(tc, td)), max(max(ta, tb), max(tc, td)));
                vec2 p = tb - ta, q = td - ta;
                float area = p.x * q.y - p.y * q.x;
                alongU = abs(area) < 1e-12 ? vec3(0.0) : ((b - a) * q.y - (d - a) * p.y) / area;
                alongV = abs(area) < 1e-12 ? vec3(0.0) : ((d - a) * p.x - (b - a) * q.x) / area;
                vec3 n = cross(c - a, d - b);
                float size = length(n);
                return size > 0.0 ? n / size : vec3(0.0, 1.0, 0.0);
            }

            """);
        int light = at(text, "vertexColor = vertexData.color ;");
        int end = text.indexOf("#endif", light) + "#endif\n".length();
        text = text.substring(0, end) + """
                worldPosition = pos;
                lightLevels = vertexData.UV2;
                faceNormal = normalOfFace(TerrainVertexBuffer, BufferStartOffsets, gl_VertexIndex >> 2);
                // A tuft of leaves is round, whatever way its picture stands
                if (abs(textureLod(Kinds, center, 0.0).r - 0.33) < 0.02) faceNormal = normalize(vec3(0.0, 0.8, 0.0) - normalize(pos));
            """ + text.substring(end);
        text = before(text, "    gl_Position = ProjMat", """
                vec2 center = (vertexData.UV0 + decodeVertex(TerrainVertexBuffer, BufferStartOffsets, gl_VertexIndex ^ 2).UV0) * 0.5;
                vec3 place = vertexData.position + vec3(ChunkPosition.x & 1023, ChunkPosition.y, ChunkPosition.z & 1023);
                pos += wind(place, vertexData.UV0, center, vertexData.UV2.y * 1.066);
            """);
        return before(text, "uniform usamplerBuffer", "#include <bmg:sun.glsl>\n#include <bmg:wind.glsl>\n\n");
    }

    private static String terrainColors(String text) {
        text = put(text, "#version 330\n", "#version 450\n");
        text = after(text, "layout(location = 4) in float chunkVisibility;", """

            layout(location = 5) in vec3 worldPosition;
            layout(location = 6) in vec2 lightLevels;
            layout(location = 7) flat in vec3 faceNormal;
            layout(location = 8) flat in vec4 tileBounds;
            layout(location = 9) flat in vec3 alongU;
            layout(location = 10) flat in vec3 alongV;

            #ifndef OIT_ALPHA_ONLY
            #include <bmg:sun.glsl>
            #include <bmg:atmosphere.glsl>
            #include <bmg:tonemap.glsl>
            #include <bmg:lighting.glsl>
            #endif""");
        text = put(text, "void main() {\n    vec4 color = ", """
            void main() {
                vec2 place = texCoord0;
                #ifndef OIT_ALPHA_ONLY
                if (!isWater(texCoord0)) place = readSkin(texCoord0, worldPosition, surfaceNormal(worldPosition));
                #endif
                vec4 color = place != texCoord0 ? textureGrad(Sampler0, place, dFdx(texCoord0) * 0.7, dFdy(texCoord0) * 0.7) * vertexColor :\s""");
        text = before(text, "    fragColor = calculateFinalColor(color);", """
                {
                    if (isWater(texCoord0)) {
                        vec2 world = worldPosition.xz + vec2(CameraBlockPos.xz % 11776) - CameraOffset.xz;
                        color = vec4(waterSurface(vertexColor.rgb, worldPosition, world, lightLevels), 1.0);
                        if (ownAir() && FogEnvironmentalEnd > 192.0) {
                            vec4 air = airBetween(worldPosition, max(lightLevels.y, smoothstep(24.0, 96.0, length(worldPosition))));
                            color.rgb = mix(color.rgb, toScreen(air.rgb), air.a);
                        }
                        fragColor = calculateFinalColor(color);
                        return;
                    }
                    color.rgb = lightSurface(Sampler0, place, color.rgb, vertexColor.rgb, worldPosition, lightLevels);
                    color.rgb = toScreen(color.rgb);
                    vec4 mirror = solidMirror(Sampler0, place, color.rgb, worldPosition, lightLevels);
                    color.rgb = mix(color.rgb, mirror.rgb, mirror.a);
                    // Under water, in lava or blind, the fog of the game is much thicker than air
                    if (ownAir() && FogEnvironmentalEnd > 192.0) {
                        vec4 air = airBetween(worldPosition, max(lightLevels.y, smoothstep(24.0, 96.0, length(worldPosition))));
                        color.rgb = mix(color.rgb, toScreen(air.rgb), air.a);
                    }
                    color.rgb = dither(color.rgb, gl_FragCoord.xy);
                }
            """);
        return before(text, "    float renderDistanceValue", """
                if ((SunColor.a > 0.5 || SunDirection.a > 0.5) && FogEnvironmentalEnd > 192.0) {
                    environmentalValue = 0.0;
                }
            """);
    }

    /** Creatures, items, falling blocks and particles. */
    private static void things(Map<String, String> made, Function<String, String> game, String name, String normal, String color, String first, String turn, String last) {
        String text = before(game.apply(name + ".vsh"), "void main() {", LIT + """
            #include <bmg:sun.glsl>
            layout(location = 9) out vec3 thingPosition;
            layout(location = 10) out vec3 thingNormal;
            layout(location = 11) out vec3 thingLight; // light of blocks, of the sky, z: 1 in the world, 0 in a menu
            #endif

            """);
        made.put("minecraft:shaders/core/" + name + ".vsh", text.substring(0, text.lastIndexOf('}')) + LIT + """
                // A menu shows things without a vanishing point
                thingLight = vec3(vec2(UV2) / 255.0, ProjMat[3][3] == 0.0 ? Viewer.z : 0.0);
                thingPosition = mat3(ViewToWorld) * (ModelViewMat * vec4(%s, 1.0)).xyz;
                thingNormal = %s;
                if (thingLight.z > 0.5) {
            %s    }
            #endif
            }
            """.formatted(name.equals("block") ? "Position + ModelOffset" : "Position", normal, color));

        text = put(game.apply(name + ".fsh"), "#version 330\n", "#version 450\n");
        text = before(text, "void main() {", LIT + """
            layout(location = 9) in vec3 thingPosition;
            layout(location = 10) in vec3 thingNormal;
            layout(location = 11) in vec3 thingLight;
            #include <bmg:sun.glsl>
            #include <bmg:atmosphere.glsl>
            #include <bmg:tonemap.glsl>
            #include <bmg:surface.glsl>

            vec4 inWorld(vec4 color) {
            %s    vec3 normal = thingNormal;
                if (dot(normal, normal) < 0.01) normal = cross(dFdx(thingPosition), dFdy(thingPosition));
                normal = normalize(normal);
            %s    color.rgb = toScreen(lightThing(color.rgb, normal, thingPosition, thingLight.xy));
            %s    if (ownAir() && FogEnvironmentalEnd > 192.0) {
                    vec4 air = airBetween(thingPosition, max(thingLight.y, smoothstep(24.0, 96.0, length(thingPosition))));
                    color.rgb = mix(color.rgb, toScreen(air.rgb), air.a);
                    return vec4(dither(color.rgb, gl_FragCoord.xy), color.a);
                }
                return apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
            }
            #endif

            """.formatted(first, turn, last));
        made.put("minecraft:shaders/core/" + name + ".fsh", before(text, "    fragColor = calculateFinalColor(color);", """
                #if !defined(EMISSIVE) && !defined(OIT_ACCUMULATE)
                if (thingLight.z > 0.5) {
                    fragColor = inWorld(color);
                    return;
                }
                #endif
            """));
    }

    /** Rain is like glass that bends the picture behind it. */
    private static String rain(String text) {
        text = before(text, "vec4 inWorld(vec4 color) {", """
            #ifdef WEATHER
            uniform sampler2D SceneColor;
            uniform sampler2D SceneDepth;
            #endif

            #ifdef WEATHER
            vec4 glassOfRain(vec4 drop, float strength) {
                float distance = length(thingPosition), near = 1.0 / (1.0 + distance * 0.35);
                vec2 bend = drop.rg * 2.0 - 1.0;
                vec2 uv = gl_FragCoord.xy / vec2(textureSize(SceneColor, 0));
                vec3 behind = textureLod(SceneColor, clamp(uv - bend * vec2(0.055, 0.10) * near, 0.002, 0.998), 0.0).rgb;
                float edge = dot(bend, bend), sky = thingLight.y * thingLight.y;
                // The picture behind has no water in it yet, and its dark ground must not show in the drops
                behind = max(behind, toScreen(SkyLight.rgb * 0.30 * sky));
                vec3 shine = (SkyLight.rgb * 0.55 + SunColor.rgb * 0.05) * sky + vec3(1.0, 0.56, 0.24) * thingLight.x * thingLight.x * 0.4;
                vec3 color = behind * (1.0 - 0.10 * edge) + shine * (0.10 + 0.55 * smoothstep(0.35, 1.0, edge) * max(bend.y * 0.6 + 0.5, 0.0));
                return vec4(clamp(color, 0.0, 1.0), clamp(drop.a * strength * 1.25, 0.0, 1.0) * smoothstep(0.35, 1.2, distance));
            }
            #endif

            """);
        return after(text, "    if (thingLight.z > 0.5) {\n", """
                #ifdef WEATHER
                    // Our rain has no blue: red and green tell where its glass looks, snow is white
                    vec4 drop = texture(Sampler0, texCoord0);
                    if (drop.b < 0.3 && drop.r + drop.g > 0.3) {
                        fragColor = glassOfRain(drop, vertexColor.a);
                        return;
                    }
                #endif
            """);
    }

    private static int at(String text, String place) {
        int at = text.indexOf(place);
        if (at < 0) {
            throw new IllegalStateException("Better Minecraft Graphics does not know the shaders of this version of the game. Missing: " + place.strip());
        }
        return at;
    }

    /** Puts {@code ours} instead of the first {@code place}. */
    private static String put(String text, String place, String ours) {
        int at = at(text, place);
        return text.substring(0, at) + ours + text.substring(at + place.length());
    }

    private static String before(String text, String place, String ours) {
        return put(text, place, ours + place);
    }

    private static String after(String text, String place, String ours) {
        return put(text, place, place + ours);
    }
}

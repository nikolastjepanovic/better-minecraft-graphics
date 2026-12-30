#ifndef BMG_SKIN_GLSL
#define BMG_SKIN_GLSL

// What the two extra pictures of a block say about the point that is seen
uniform sampler2D Relief;
uniform sampler2D Shine;

vec3 skinNormal;         // where it looks
bool skinKnown = false;  // false if the block has no such pictures
float skinOpen = 1.0;    // less in cracks
float skinSun = 1.0;     // less where the block shades itself
float skinSmooth = 0.0;
float skinMetal = 0.0;
float skinGlow = 0.0;

vec2 insideTile(vec2 uv) {
    vec2 size = tileBounds.zw - tileBounds.xy;
    return tileBounds.xy + clamp(fract((uv - tileBounds.xy) / size), 0.004, 0.996) * size;
}

// Moves the point to where the look runs into the relief, and finds out what is there
vec2 readSkin(vec2 uv, vec3 position, vec3 normal) {
    skinNormal = normal;
    vec2 size = vec2(textureSize(Relief, 0));
    vec2 du = dFdx(uv) * size, dv = dFdy(uv) * size;
    float level = clamp(0.5 * log2(max(max(dot(du, du), dot(dv, dv)), 1e-6)) - 0.35, 0.0, 4.0);
    skinKnown = textureLod(Shine, uv, 0.0).a > 0.002;
    if (!skinKnown) return uv;
    float distance = length(position);
    vec3 view = position / distance;
    float along2 = dot(alongU, alongU), across2 = dot(alongV, alongV);
    bool shaped = along2 > 1e-8 && across2 > 1e-8;
#ifndef ALPHA_CUTOUT
    float deep = 0.25 * (1.0 - smoothstep(18.0, 34.0, distance));
    float slant = -dot(view, normal);
    if (shaped && deep > 0.002 && slant > 0.02 && textureLod(Relief, uv, 4.0).a < 0.992) {
        // One step in depth moves the point this far in the picture
        vec2 way = vec2(dot(view, alongU) / along2, dot(view, alongV) / across2) / max(slant, 0.20) * deep;
        // The further the look goes through the picture, the more steps. No grain here, on bark that would be seen as fine lines
        float steps = clamp(length(way * size) / exp2(level) * 0.16, 8.0, 44.0), one = 1.0 / steps, t = one, before = 0.0;
        for (float i = 0.0; i < steps; i += 1.0) {
            if (1.0 - t <= textureLod(Relief, insideTile(uv + way * t), level).a) break;
            before = t;
            t = min(t + one, 1.0);
        }
        // Then exactly where it runs into it
        for (int i = 0; i < 5; i++) {
            float half_ = 0.5 * (before + t);
            if (1.0 - half_ <= textureLod(Relief, insideTile(uv + way * half_), level).a) t = half_;
            else before = half_;
        }
        vec2 at = insideTile(uv + way * t);
        float facing = dot(normal, SunDirection.xyz);
        if (facing > 0.03 && t > 0.004) {
            vec2 up = vec2(dot(SunDirection.xyz, alongU) / along2, dot(SunDirection.xyz, alongV) / across2) / max(facing, 0.12) * deep;
            float shade = 0.0;
            for (float i = 1.0; i <= 12.0; i += 1.0) {
                float rise = t * i * (0.4 + 0.05 * i) / 12.0;
                shade = max(shade, (textureLod(Relief, insideTile(at + up * rise), level).a - (1.0 - t + rise) - 0.008) / (0.012 + rise * 0.28));
            }
            skinSun = 1.0 - clamp(shade, 0.0, 1.0);
        }
        uv = at;
    }
#endif
    vec4 relief = textureLod(Relief, uv, level), shine = textureLod(Shine, uv, max(level - 1.0, 0.0));
    vec2 slope = relief.rg * 2.0 - 1.0;
    skinOpen = relief.b * relief.b;
    skinSmooth = shine.r;
#ifdef ALPHA_CUTOUT
    // From far away a tuft is many leaves that look everywhere, together they do not mirror the sun
    skinSmooth *= 1.0 - 0.9 * smoothstep(0.8, 2.6, level);
#endif
    skinGlow = max(shine.a - 0.004, 0.0); // the smallest value only says that there is a picture
    skinMetal = step(0.88, shine.g);
    if (shaped) {
        float up = sqrt(max(1.0 - dot(slope, slope), 0.04));
        skinNormal = normalize(alongU / sqrt(along2) * slope.x * 1.35 + alongV / sqrt(across2) * slope.y * 1.35 + normal * up);
    }
    return uv;
}

#endif

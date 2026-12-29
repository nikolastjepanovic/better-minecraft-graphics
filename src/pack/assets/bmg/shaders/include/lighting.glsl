#ifndef BMG_LIGHTING_GLSL
#define BMG_LIGHTING_GLSL


uniform sampler2D SceneColor;
uniform sampler2D SceneDepth;
uniform sampler2D Kinds;

#include <bmg:surface.glsl>
#include <bmg:skin.glsl>
#include <bmg:lava.glsl>
#include <bmg:drops.glsl>

vec3 surfaceNormal(vec3 position) {
    return dot(faceNormal, position) > 0.0 ? -faceNormal : faceNormal;
}

// The picture of a block tells where it is higher: bright parts stand out, dark cracks are deep
vec3 relief(sampler2D blocks, vec2 uv, vec3 normal, vec3 position) {
    float distance = length(position);
    float strength = 1.0 - smoothstep(32.0, 80.0, distance);
    if (strength <= 0.0) return normal;
    vec2 size = vec2(textureSize(blocks, 0));
    vec2 du = dFdx(uv), dv = dFdy(uv);
    vec3 dx = dFdx(position), dy = dFdy(position);
    float level = max(0.5 * log2(max(dot(du * size, du * size), dot(dv * size, dv * size))), 0.0);
    vec2 texel = exp2(level) / size;
    const vec3 gray = vec3(0.3, 0.55, 0.15);
    float right = dot(textureLod(blocks, uv + vec2(texel.x, 0.0), level).rgb, gray) - dot(textureLod(blocks, uv - vec2(texel.x, 0.0), level).rgb, gray);
    float down = dot(textureLod(blocks, uv + vec2(0.0, texel.y), level).rgb, gray) - dot(textureLod(blocks, uv - vec2(0.0, texel.y), level).rgb, gray);
    // Directions of the picture in the world
    vec3 a = cross(dy, normal), b = cross(normal, dx);
    vec3 along = a * du.x + b * dv.x, across = a * du.y + b * dv.y;
    float scale = max(dot(along, along), dot(across, across));
    if (scale <= 0.0) return normal;
    vec2 slope = clamp(vec2(right, down) * 2.6, -1.1, 1.1) * strength;
    return normalize(normal - (along * slope.x + across * slope.y) / sqrt(scale));
}

// Rain leaves puddles on flat ground
float wetness(vec3 position, vec3 normal, float sky) {
    float rain = 1.0 - SkyLight.a;
    if (rain < 0.01 || normal.y < 0.5 || SunColor.a < 0.5) return 0.0;
    float puddle = texture(Noise, (position.xz + Place.xy) / 64.0).b * 0.7 + texture(Noise, (position.xz + Place.xy) / 16.0).a * 0.3;
    return rain * smoothstep(0.88, 0.94, sky) * mix(0.35, 1.0, smoothstep(0.42, 0.56, puddle));
}

vec3 lightSurface(sampler2D blocks, vec2 uv, vec3 color, vec3 tint, vec3 position, vec2 levels) {
    vec3 normal = surfaceNormal(position);
    float molten = textureLod(Kinds, uv, 0.0).g;
    if (molten > 0.98 || abs(molten - 0.56) < 0.015) return moltenSurface(blocks, position, normal, levels, molten > 0.98);

    if (molten > 0.96) {
        // A flame is light itself: nothing shades it, and no shadow of its own sheets draws lines on it
        vec3 flame = toLinear(clamp(color, 0.0, 1.0));
        return flame * (0.35 + 2.3 * smoothstep(0.08, 0.60, max(flame.r, max(flame.g, flame.b))));
    }

    // The game darkens sides by a fixed amount, here the real light does it
    vec3 n2 = normal * normal;
    float side = n2.x * 0.6 + n2.z * 0.8 + n2.y * (normal.y > 0.0 ? 1.0 : 0.5);
    vec3 albedo = toLinear(clamp(color / side, 0.0, 1.0));
    // Plants get their color from the game, and its green does not exist in nature
    float plant = clamp((tint.g - max(tint.r, tint.b)) / max(tint.g, 0.01) * 1.6, 0.0, 1.0);
    albedo = mix(albedo, vec3(albedo.g * 0.56 + albedo.r * 0.28, albedo.g * 0.86, albedo.g * 0.13 + albedo.b * 0.35), plant * 0.8);

    float sky = clamp(levels.y * 1.066, 0.0, 1.0);
    float block = clamp(levels.x * 1.066, 0.0, 1.0);
    float facing = dot(normal, SunDirection.xyz);
    vec3 bumpy = skinKnown ? skinNormal : relief(blocks, uv, normal, position);
    float sun = facing > 0.0 ? max(dot(bumpy, SunDirection.xyz), 0.0) : 0.0;
#ifdef ALPHA_CUTOUT
    // Light shines through leaves and grass
    if (ALPHA_CUTOUT > 0.3) sun = mix(sun, 0.55, 0.45 * max(plant, 0.35));
#endif
    if (sun > 0.0) {
        sun *= skinSun * sunReaching(position, facing < 0.0 ? -normal : normal, 1.0 - abs(facing), sky);
    }

    if (Ambient.a > 0.5 && normal.y > 0.3) {
        // Waves gather the sunlight into moving lines on the ground
        vec2 p = position.xz + Place.xy;
        float a = texture(Noise, p / 32.0 + ShadowTexel.z * vec2(0.016, 0.011)).b, b = texture(Noise, p.yx / 27.0 - ShadowTexel.z * vec2(0.013, 0.017)).a;
        sun *= 0.55 + 2.6 * pow(1.0 - min(abs(a - b) * 4.5, 1.0), 4.0);
    }
    vec3 light = lightHere(bumpy, sun, sky, block);
    light = mix(SunColor.rgb * sun, light, skinOpen);
    vec4 kind = textureLod(Kinds, uv, 0.0);
    if (skinKnown) kind.gba = vec3(skinGlow, max(kind.b * 0.85, skinSmooth), max(kind.a, skinMetal));
    // Metal has hardly any color of its own, only what it mirrors
    vec3 result = albedo * light * (1.0 - 0.55 * kind.a) * (skinKnown ? 1.0 - 0.9 * kind.g : 1.0);
    float top = max(albedo.r, max(albedo.g, albedo.b));
    result += albedo * kind.g * (skinKnown ? 1.9 : 2.9) * smoothstep(0.08, 0.60, top);

    // A little shine
    vec3 view = normalize(position);
    vec3 mirror = reflect(view, bumpy);
    float edge = pow(clamp(1.0 - dot(-view, bumpy), 0.0, 1.0), 5.0);
    float wet = wetness(position, normal, sky);
    float hard = mix(24.0, 420.0, max(kind.b, wet) * max(kind.b, wet));
    float shine = pow(max(dot(mirror, SunDirection.xyz), 0.0), hard) * (0.10 + 0.4 * top + 2.0 * max(kind.b * kind.b, wet)) * skinOpen;
#ifdef ALPHA_CUTOUT
    // Many leaves together look everywhere, from far away they do not mirror the sun
    if (ALPHA_CUTOUT > 0.3) shine *= 1.0 - 0.94 * smoothstep(10.0, 48.0, length(position));
#endif
    result = result * (1.0 - 0.35 * wet) + SunColor.rgb * sun * shine;
    if (max(kind.b, wet) < 0.3) {
        result += atmosphere(normalize(vec3(mirror.x, abs(mirror.y) + 0.02, mirror.z))) * sky * sky * (0.02 + 0.5 * edge) * 0.10 * SunColor.a;
    }
    return result;
}

bool isWater(vec2 uv) {
    // The edges of a block may be a hair outside
    vec2 hair = 0.4 / TextureSize;
    return all(greaterThan(uv, WaterStill.xy - hair)) && all(lessThan(uv, WaterStill.zw + hair))
        || all(greaterThan(uv, WaterFlow.xy - hair)) && all(lessThan(uv, WaterFlow.zw + hair));
}

// Slope of the waves, made of the same hills moving in different directions
vec2 waves(vec2 p, float time) {
    vec2 slope = vec2(0.0);
    vec2 e = vec2(1.0 / 256.0, 0.0);
    vec2 a = p / 46.0 + vec2(time * 0.006, time * 0.004), b = p.yx / 17.0 + vec2(-time * 0.011, time * 0.008);
    slope += vec2(texture(Noise, a + e.xy).b - texture(Noise, a - e.xy).b, texture(Noise, a + e.yx).b - texture(Noise, a - e.yx).b) * 1.1;
    slope += vec2(texture(Noise, b + e.yx).a - texture(Noise, b - e.yx).a, texture(Noise, b + e.xy).a - texture(Noise, b - e.xy).a) * 0.7;
    return slope;
}

vec2 onScreen(mat4 toPicture, vec3 position, out bool visible) {
    vec4 clip = toPicture * vec4(position, 1.0);
    vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
    visible = clip.w > 0.0 && all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)));
    return uv;
}

vec3 fromScreen(mat4 fromPicture, vec2 uv, float depth) {
    vec4 p = fromPicture * vec4(uv * 2.0 - 1.0, max(depth, 1e-6), 1.0);
    return p.xyz / p.w;
}

// Follows the mirrored look over the picture until it runs into something. a: how sure that is
vec4 mirrored(vec3 position, vec3 dir, mat4 toPicture, mat4 fromPicture) {
    float size = 0.12 + length(position) * 0.012;
    float t = size * (0.4 + fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))));
    vec2 uv;
    bool visible;
    for (int i = 0; i < 56; i++) {
        uv = onScreen(toPicture, position + dir * t, visible);
        if (!visible) return vec4(0.0);
        float depth = textureLod(SceneDepth, uv, 0.0).r;
        if (depth > 0.0) {
            float behind = length(position + dir * t) - length(fromScreen(fromPicture, uv, depth));
            if (behind > 0.0 && behind < size * 2.2 + 0.4) {
                float low = t - size, high = t;
                for (int k = 0; k < 7; k++) {
                    float middle = (low + high) * 0.5;
                    uv = onScreen(toPicture, position + dir * middle, visible);
                    if (length(position + dir * middle) > length(fromScreen(fromPicture, uv, textureLod(SceneDepth, uv, 0.0).r))) high = middle;
                    else low = middle;
                }
                vec2 edge = smoothstep(vec2(0.0), vec2(0.08), uv) * smoothstep(vec2(1.0), vec2(0.92), uv);
                return vec4(textureLod(SceneColor, uv, 0.0).rgb, edge.x * edge.y);
            }
        }
        size *= 1.115;
        t += size;
    }
    // Nothing in the way, so it is the sky
    uv = onScreen(toPicture, dir * 4000.0, visible);
    if (visible && textureLod(SceneDepth, uv, 0.0).r == 0.0) {
        vec2 edge = smoothstep(vec2(0.0), vec2(0.12), uv) * smoothstep(vec2(1.0), vec2(0.88), uv);
        return vec4(textureLod(SceneColor, uv, 0.0).rgb, edge.x * edge.y);
    }
    return vec4(0.0);
}

// What a smooth block, metal or a puddle mirrors, taken from the frame before. Ready for the screen, a: how much of it
vec4 solidMirror(sampler2D blocks, vec2 uv, vec3 own, vec3 position, vec2 levels) {
    vec3 normal = surfaceNormal(position);
    float distance = length(position);
    float sky = clamp(levels.y * 1.066, 0.0, 1.0);
    vec4 kind = textureLod(Kinds, uv, 0.0);
    float wet = wetness(position, normal, sky);
    if (skinKnown) kind.gba = vec3(skinGlow, max(kind.b * 0.85, skinSmooth), max(kind.a, skinMetal));
    float smooth_ = max(kind.b, wet * 0.95);
    float near = 1.0 - smoothstep(56.0, 88.0, distance);
    if (smooth_ < 0.42 || near <= 0.0) return vec4(0.0);
    vec3 view = position / distance;
    vec3 bumpy = normalize(mix(skinKnown ? skinNormal : relief(blocks, uv, normal, position), normal, 0.55 + 0.45 * wet));
    // Rougher blocks scatter the light a little
    float a = grain(gl_FragCoord.xy) * 6.2831853, r = (1.0 - smooth_) * 0.16;
    vec3 scatter = vec3(cos(a), sin(a * 1.7 + 1.0), sin(a)) * r;
    if (wet > 0.3) {
        vec2 drops = rainRings(position.xz + Place.xy, ShadowTexel.z) * (1.0 - smoothstep(10.0, 40.0, distance)) * (1.0 - SkyLight.a);
        scatter += vec3(drops.x, 0.0, drops.y) * 0.16;
    }
    bumpy = normalize(bumpy + scatter);
    vec3 dir = reflect(view, bumpy);
    if (dot(dir, normal) < 0.02) dir = normalize(dir + normal * (0.04 - dot(dir, normal)));
    float edge = pow(clamp(1.0 - dot(-view, bumpy), 0.0, 1.0), 5.0);
    float amount = mix(0.06 + 0.94 * pow(edge, 0.75), 0.72 + 0.28 * edge, kind.a) * smoothstep(0.36, 0.85, smooth_) * near * skinOpen;
    if (kind.a < 0.5) amount = max(amount, 0.20 * smoothstep(0.3, 0.9, smooth_) * near);
    vec3 air = hasAir() ? atmosphere(normalize(vec3(dir.x, abs(dir.y) + 0.02, dir.z))) : Ambient.rgb;
    vec3 seen = mix(own * 0.8, toScreen(air), smoothstep(0.55, 0.95, sky) * smoothstep(-0.1, 0.2, dir.y));
    if (LastMove.a > 0.5) {
        vec4 found = mirrored(position + LastMove.xyz + normal * 0.02, dir, LastWorldToScreen, LastScreenToWorld);
        seen = mix(seen, found.rgb, found.a);
    }
    // Metal colors what it mirrors
    vec3 tint = own / max(max(own.r, max(own.g, own.b)), 0.05);
    return vec4(seen * mix(vec3(1.0), tint, kind.a * 0.85), amount);
}

// The result is ready for the screen and hides everything behind it, because it already shows it
vec3 waterSurface(vec3 tint, vec3 position, vec2 world, vec2 levels) {
    vec3 flatNormal = surfaceNormal(position), normal = flatNormal;
    vec3 view = normalize(position);
    float distance = length(position);
    float sky = clamp(levels.y * 1.066, 0.0, 1.0);
    vec2 slope = vec2(0.0);
    if (abs(normal.y) > 0.4) {
        // Seen almost from the side, the measured direction is not exact enough
        normal = flatNormal = vec3(0.0, position.y < 0.0 ? 1.0 : -1.0, 0.0);
        slope = 0.45 * waves(world, ShadowTexel.z) / (1.0 + distance * 0.010);
        if (SkyLight.a < 0.99 && sky > 0.9 && distance < 48.0) slope += rainRings(world, ShadowTexel.z) * (1.0 - SkyLight.a) * 0.24 * (1.0 - smoothstep(12.0, 48.0, distance));
        normal = normalize(vec3(-slope.x, normal.y, -slope.y));
    }

    // Seen through the water, bent by the waves
    vec2 uv = gl_FragCoord.xy / vec2(textureSize(SceneDepth, 0));
    vec2 bent = clamp(uv + slope * 0.35 / (1.0 + distance * 0.06), 0.001, 0.999);
    if (textureLod(SceneDepth, bent, 0.0).r > gl_FragCoord.z) bent = uv;
    float depth = textureLod(SceneDepth, bent, 0.0).r;
    float thick = depth == 0.0 ? 100.0 : length(fromScreen(ScreenToWorld, bent, depth)) - distance;
    // Without the sky there is nothing to mirror, so water in a cave shows its own color instead: a clear blue tint from the first
    // centimeters on, and a surface that catches a little light
    float cave = 1.0 - smoothstep(0.15, 0.75, sky);
    vec3 through = exp(-(max(thick, 0.0) + 0.55 * cave) * mix(vec3(0.30, 0.095, 0.075), vec3(0.85, 0.22, 0.13), cave));
    vec3 behind = textureLod(SceneColor, bent, 0.0).rgb;

    float lit = sunReaching(position, vec3(0.0, 1.0, 0.0), 0.3, sky);
    vec3 body = toLinear(tint) * vec3(0.10, 0.30, 0.15) + vec3(0.002, 0.014, 0.016);
    body *= SunColor.rgb * (0.10 + 0.22 * lit) * sky + SkyLight.rgb * sky * sky + vec3(1.0, 0.56, 0.24) * levels.x * levels.x + Ambient.rgb;
    body += cave * vec3(0.007, 0.048, 0.078) * (1.0 + 2.5 * levels.x);
    vec3 color = mix(toScreen(body), behind, through);

    if (flatNormal.y > -0.5) {
        float facing = max(dot(-view, normal), 0.0);
        float mirror = 0.025 + 0.975 * pow(clamp(1.0 - facing, 0.0, 1.0), 3.6);
        vec3 up = reflect(view, normal);
        up.y = abs(up.y);
        vec3 air = hasAir() ? atmosphere(up) : Ambient.rgb;
        if (hasAir()) air = mix(air, SunColor.rgb * 0.28 + SkyLight.rgb * 0.8, cloudsAlong(position, up) * 0.8);
        // Water without sky above mirrors a cave, not the air
        vec3 seen = toScreen(air) * (hasAir() ? smoothstep(0.2, 0.9, sky) : 1.0);
        vec4 found = mirrored(position, up, WorldToScreen, ScreenToWorld);
        seen = mix(seen, found.rgb, found.a);
        color = mix(color, seen, mirror * (1.0 - 0.45 * cave));
        if (cave > 0.0) {
            // Soft moving lines of light on the waves, or the streaks of a waterfall
            float time = ShadowTexel.z, first, second;
            bool flat_ = abs(flatNormal.y) > 0.4;
            if (flat_) {
                first = texture(Noise, world * 0.19 + vec2(time * 0.018, time * 0.011)).b;
                second = texture(Noise, world.yx * 0.16 + vec2(-time * 0.015, time * 0.016) + 0.37).b;
            } else {
                float along = abs(flatNormal.x) > abs(flatNormal.z) ? world.y : world.x;
                float height = position.y + float(CameraBlockPos.y) - CameraOffset.y;
                first = texture(Noise, vec2(along * 0.21, height * 0.016 + time * 0.045)).b;
                second = texture(Noise, vec2(along * 0.33 + 0.4, height * 0.022 + time * 0.060)).b;
            }
            float gap = abs(first - second);
            float crest = flat_ ? 0.34 * (1.0 - smoothstep(0.0, 0.14, gap)) + 0.10 * first : 1.3 * (1.0 - smoothstep(0.0, 0.07, gap)) + 0.4 * (1.0 - smoothstep(0.0, 0.2, gap));
            float fades = 1.0 - smoothstep(24.0, 72.0, distance);
            color += (1.0 - color) * cave * fades * crest * vec3(0.10, 0.20, 0.25) * (0.45 + 1.1 * levels.x) * (0.55 + 0.9 * mirror);
        }
        float shine = max(dot(up, SunDirection.xyz), 0.0);
        vec3 glitter = SunColor.rgb * (pow(shine, 1100.0) * 9.0 + pow(shine, 120.0) * 0.10) * lit * step(0.001, SunDirection.a);
        color = 1.0 - (1.0 - color) * exp(-glitter);
    }
    return color;
}

#endif

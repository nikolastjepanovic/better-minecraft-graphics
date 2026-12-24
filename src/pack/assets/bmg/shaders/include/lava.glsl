#ifndef BMG_LAVA_GLSL
#define BMG_LAVA_GLSL

vec2 lavaHash(vec2 p) {
    vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.xx + q.yz) * q.zy);
}

// Light of melted stone, from hardly red to almost white
vec3 glowOfHeat(float heat) {
    heat = clamp(heat, 0.0, 1.0);
    vec3 c = vec3(1.0, 0.03 + 0.55 * pow(heat, 1.7), 0.22 * pow(heat, 5.0));
    return c * (0.02 * heat + 6.5 * pow(heat, 3.2));
}

// x: color, y: height of real volcanic rock, one picture is two blocks wide
vec2 volcanicRock(sampler2D blocks, vec2 p, float level) {
    vec2 size = (Rock.zw - Rock.xy), inset = vec2(6.0) / vec2(textureSize(blocks, 0));
    vec2 f = abs(fract(p * 0.25) * 2.0 - 1.0); // mirrored, so that it has no seam
    return textureLod(blocks, Rock.xy + inset + f * (size - 2.0 * inset), min(level, 4.0)).rg;
}

// How far the closest crack between two lumps is
float lumps(vec2 p, float time) {
    vec2 cell = floor(p), f = fract(p);
    float a = 8.0, b = 8.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 o = vec2(x, y), h = lavaHash(cell + o);
        vec2 r = o + 0.5 + 0.42 * sin(time * (0.4 + 0.4 * h.yx) + 6.2831853 * h) - f;
        float d = dot(r, r);
        if (d < a) {
            b = a;
            a = d;
        } else {
            b = min(b, d);
        }
    }
    return sqrt(b) - sqrt(a);
}

// x: height from the melt in the cracks to the top of the crust, y: how open the crust is
vec2 crust(sampler2D blocks, vec2 p, float time, bool flows, float level, float blurred) {
    vec2 rock = volcanicRock(blocks, p, level);
    if (flows) {
        vec2 warp = vec2(texture(Noise, p / 37.0 + time * 0.0012).b, texture(Noise, p.yx / 31.0 - time * 0.0014).b) - 0.5;
        float fine = texture(Noise, p / 11.0 + warp * 0.3).a - 0.5;
        vec2 q = p + warp * 4.0 + vec2(fine, -fine) * 0.5 + (rock.y - 0.5) * 0.16;
        float open = smoothstep(0.53, 0.70, texture(Noise, p / 71.0 + vec2(time * 0.0015, -time * 0.0011)).b * 0.7 + texture(Noise, p / 19.0 - time * 0.002).b * 0.3);
        float big = smoothstep(0.0, 0.26 + blurred, lumps(q * 0.62, time * 0.14) - 0.035 - open * 0.20);
        float small = smoothstep(-0.03, 0.22 + blurred, lumps(q * 1.9 + 13.0, time * 0.18) - open * 0.16);
        return vec2(clamp(big * (0.50 + 0.50 * small) * (0.72 + 0.56 * rock.y), 0.0, 1.0), open);
    }
    vec2 warp = vec2(texture(Noise, p / 13.0).a, texture(Noise, p.yx / 13.0).a) - 0.5;
    vec2 q = p + warp * 0.55 + (rock.y - 0.5) * 0.15;
    float big = smoothstep(0.02, 0.24 + blurred, lumps(q * 1.55 + 5.0, 0.0));
    float small = smoothstep(-0.06, 0.14 + blurred, lumps(q * 4.3 + 21.0, 0.0));
    return vec2(clamp(big * (0.62 + 0.38 * small) * (0.66 + 0.68 * rock.y), 0.0, 1.0), 0.0);
}

// Rock that floats on melted stone. The eye looks down into the cracks, so it has real depth
vec3 moltenSurface(sampler2D blocks, vec3 position, vec3 normal, vec2 levels, bool flows) {
    float time = ShadowTexel.z, distance = length(position);
    vec3 view = position / distance, world = vec3(position.x + Place.x, position.y + Viewer.a, position.z + Place.y);
    vec3 side, up;
    if (abs(normal.y) > 0.6) {
        side = vec3(1.0, 0.0, 0.0);
        up = vec3(0.0, 0.0, 1.0);
    } else {
        side = normalize(vec3(-normal.z, 0.0, normal.x));
        up = vec3(0.0, 1.0, 0.0);
    }
    vec2 p = vec2(dot(world, side), dot(world, up));
    bool falls = flows && abs(normal.y) <= 0.6;
    vec2 moves = flows ? falls ? vec2(0.0, time * 0.5) : vec2(0.05, 0.03) * time : vec2(0.0), stretch = falls ? vec2(1.25, 0.5) : vec2(1.0);
    float pixel = length(fwidth(p)), blurred = clamp(pixel * 1.5, 0.0, 0.4);
    float level = log2(max(pixel * 128.0, 1.0));
    float deep = (flows ? 0.17 : 0.13) * (1.0 - smoothstep(14.0, 28.0, distance));

    float slant = max(-dot(view, normal), 0.12);
    vec2 along = vec2(dot(view, side), dot(view, up)) / slant * deep;
    float t = 0.0;
    vec2 here = crust(blocks, p * stretch + moves, time, flows, level, blurred);
    if (deep > 0.002) {
        const float STEP = 1.0 / 14.0;
        float before = 0.0, wasBelow = 1.0 - here.x, start = grain(gl_FragCoord.xy) * STEP;
        for (int i = 0; i < 14; i++) {
            float next = start + float(i) * STEP;
            here = crust(blocks, (p + along * next) * stretch + moves, time, flows, level, blurred);
            float below = 1.0 - next - here.x;
            if (below <= 0.0) {
                t = mix(before, next, wasBelow / max(wasBelow - below, 1e-4));
                break;
            }
            before = t = next;
            wasBelow = below;
        }
        here = crust(blocks, (p + along * t) * stretch + moves, time, flows, level, blurred);
    }
    vec2 at = (p + along * t) * stretch + moves;
    float e = max(0.012, pixel);
    vec2 slope = vec2(crust(blocks, at + vec2(e, 0.0), time, flows, level, blurred).x, crust(blocks, at + vec2(0.0, e), time, flows, level, blurred).x) - here.x;
    slope = clamp(slope / e * max(deep, 0.03) * 1.6, -2.5, 2.5);
    vec3 bumpy = normalize(normal - side * slope.x - up * slope.y);

    vec2 rock = volcanicRock(blocks, at, level);
    float sky = clamp(levels.y * 1.066, 0.0, 1.0), sun = max(dot(bumpy, SunDirection.xyz), 0.0);
    if (sun > 0.0) sun *= sunReaching(position, normal, 0.3, sky);
    float open = smoothstep(0.0, 0.75, here.x); // deep places get less light
    vec3 albedo = mix(vec3(0.020, 0.017, 0.016), vec3(0.125, 0.112, 0.105), rock.x * (0.45 + 0.55 * rock.y));
    vec3 color = albedo * lightHere(bumpy, sun, sky, 0.0) * open;
    color += SunColor.rgb * sun * pow(max(dot(reflect(view, bumpy), SunDirection.xyz), 0.0), 40.0) * 0.10 * rock.y;

    // The melt lights the walls of its cracks
    float beat = 0.93 + 0.07 * sin(time * 0.8 + at.x * 0.7 + at.y * 0.5);
    float wall = exp(-here.x * 5.5);
    color += (albedo + 0.03) * vec3(1.0, 0.26, 0.045) * wall * 9.0 * beat;
    float swirl = texture(Noise, at / 5.0 + vec2(time * 0.004, 0.0)).a * 0.6 + texture(Noise, at / 1.9 - time * 0.006).a * 0.4;
    float heat = (1.0 - smoothstep(0.0, flows ? 0.30 : 0.22, here.x)) * (0.66 + 0.46 * swirl + 0.10 * here.y) * beat;
    return color + glowOfHeat(heat) * (flows ? 1.0 : 0.85);
}

#endif

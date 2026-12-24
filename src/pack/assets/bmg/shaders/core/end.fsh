#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <bmg:atmosphere.glsl>
#include <bmg:tonemap.glsl>

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor;

float hash(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

float soft(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
        mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float mist(vec3 p) {
    float sum = 0.0, part = 0.5;
    for (int i = 0; i < 5; i++) {
        sum += soft(p) * part;
        p = p.yzx * 2.03 + 17.3;
        part *= 0.5;
    }
    return sum;
}

vec3 stars(vec3 dir, float size, float rare) {
    vec3 d = dir * size, cell = floor(d);
    float h = hash(cell);
    if (h < rare) return vec3(0.0);
    vec3 center = cell + 0.3 + 0.4 * vec3(hash(cell + 7.0), hash(cell + 13.0), hash(cell + 29.0));
    float bright = pow((h - rare) / (1.0 - rare), 5.0) * 2.4 + 0.22;
    vec3 tint = mix(vec3(1.0, 0.72, 0.85), vec3(0.70, 0.80, 1.0), hash(cell + 3.0));
    return tint * bright * smoothstep(0.45, 0.0, length(d - center));
}

float square(float x) {
    return x * x;
}

void main() {
    vec3 dir = normalize(direction), hole = SunDirection.xyz;
    vec3 side = normalize(cross(vec3(0.25, 1.0, 0.1), hole)), top = cross(hole, side);
    vec2 p = vec2(dot(dir, side), dot(dir, top)) / 0.105;
    float r = dot(dir, hole) > 0.0 ? length(p) : 100.0;

    // The hole bends the light of everything behind it
    vec3 bent = normalize(dir - (side * p.x + top * p.y) / max(r, 0.3) * 0.12 / max(r * r, 0.6));

    // Clouds of gas between the stars
    vec3 q = bent * 2.1 + vec3(3.0, 11.0, 5.0);
    float warp = mist(q * 1.3 + 4.0);
    float gas = mist(q + warp * 1.7), dust = mist(q * 2.3 - warp * 1.1 + 9.0);
    float band = exp(-square(dot(bent, normalize(vec3(0.35, 0.75, 0.55))) * 1.9));
    float thick = smoothstep(0.38, 0.80, gas) * (0.30 + 1.05 * band);
    vec3 tint = mix(vec3(0.20, 0.07, 0.44), vec3(0.72, 0.17, 0.52), smoothstep(0.38, 0.66, warp));
    tint = mix(tint, vec3(0.10, 0.36, 0.55), smoothstep(0.48, 0.70, dust) * 0.8);
    vec3 color = vec3(0.008, 0.005, 0.016) + tint * thick * 0.62;
    color += vec3(1.0, 0.72, 0.86) * pow(thick, 4.0) * 0.45;
    color *= 1.0 - 0.62 * smoothstep(0.45, 0.66, dust) * band;
    color += stars(bent, 150.0, 0.9945) * (1.0 - 0.6 * thick) + stars(bent, 310.0, 0.990) * 0.5;

    // The hole itself, with a disk of glowing gas around it
    if (r < 12.0) {
        float time = ShadowTexel.z;
        color *= smoothstep(0.97, 1.05, r);
        float ring = exp(-square((r - 1.09) / 0.035)) * 2.2 + exp(-square((r - 1.27) / 0.16)) * 0.75;
        vec2 flat_ = vec2(p.x, p.y / 0.17);
        float d = length(flat_), a = atan(flat_.y, flat_.x);
        float swirl = a + 5.5 / sqrt(max(d, 0.4)) - time * 0.05;
        float streak = mist(vec3(cos(swirl) * 2.2, sin(swirl) * 2.2, d * 5.5));
        float disk = smoothstep(1.25, 1.55, d) * smoothstep(4.6, 1.7, d) * (0.25 + 1.5 * smoothstep(0.28, 0.72, streak));
        // Its far half is hidden behind the hole
        disk *= p.y > 0.0 ? smoothstep(0.98, 1.06, r) : 1.0;
        float side_ = 1.0 + 0.62 * p.x / max(d, 1.0);
        vec3 hot = mix(vec3(1.0, 0.86, 0.95), vec3(0.86, 0.30, 0.95), smoothstep(1.4, 3.4, d));
        color = color * (1.0 - clamp(disk * 0.8, 0.0, 1.0)) + hot * disk * 4.5 * side_;
        color += vec3(1.0, 0.80, 0.97) * ring * 2.0 * (1.0 + 0.4 * p.x / max(r, 1.0));
        color += vec3(0.62, 0.26, 0.95) * 0.26 / (0.6 + r * r * 0.34) * smoothstep(12.0, 5.0, r) * smoothstep(0.9, 1.1, r);
    }
    // Far away everything sinks into violet haze
    color = mix(color, endHaze(dir), 0.92 * exp(-pow(max(dir.y + 0.04, 0.0) * 6.5, 1.3)) * smoothstep(-0.75, -0.25, dir.y));
    fragColor = vec4(dither(toScreen(color), gl_FragCoord.xy), 1.0);
}

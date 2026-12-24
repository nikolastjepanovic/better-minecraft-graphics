#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <bmg:atmosphere.glsl>

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor; // light, a: how much of the sky is still visible

const int STEPS = 48;

float noise3(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    vec2 rg = textureLod(Noise, (i.xy + vec2(37.0, 17.0) * i.z + f.xy + 0.5) / 256.0, 0.0).rg;
    return mix(rg.x, rg.y, f.z);
}

float density(vec3 p, bool fine) {
    float h = (p.y - CLOUD_BASE) / (CLOUD_TOP - CLOUD_BASE);
    if (h < 0.0 || h > 1.0) return 0.0;
    float cover = cloudCover(p.xz);
    // Flat below, round above, and higher where there is more of it
    float d = cover * smoothstep(0.0, 0.10, h) - max(h - 0.15, 0.0) * 0.95;
    if (d <= 0.0) return 0.0;
    vec3 q = (p + vec3(Viewer.x, -ShadowTexel.z * 1.5, Viewer.y)).xzy;
    float detail = noise3(q / 96.0) * 0.50 + noise3(q / 41.0) * 0.30;
    if (fine) detail += noise3(q / 17.0) * 0.20;
    else detail += 0.10;
    return clamp((d - detail * 0.74) * 3.2 + 0.05 * cover, 0.0, 1.0) * step(detail * 0.5, d);
}

float phase(float mu, float g) {
    return (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * mu, 1.5);
}

void main() {
    vec3 dir = normalize(direction);
    fragColor = vec4(0.0, 0.0, 0.0, 1.0);
    float height = min(Viewer.a, CLOUD_BASE - 40.0);
    if (dir.y < 0.015) return;
    float from = (CLOUD_BASE - height) / dir.y;
    float to = min((CLOUD_TOP - height) / dir.y, from + 1600.0);
    if (from > 14000.0) return;
    float jitter = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    float size = (to - from) / float(STEPS);
    float mu = dot(dir, SunDirection.xyz);
    float glow = mix(phase(mu, 0.72), phase(mu, -0.15), 0.6);
    vec3 above = atmosphere(vec3(0.0, 1.0, 0.0)) * 1.15 + SkyLight.rgb * 0.5;
    vec3 below = atmosphere(normalize(vec3(dir.x, 0.12, dir.z))) * 0.42;
    vec3 light = vec3(0.0);
    float left = 1.0;
    for (int i = 0; i < STEPS; i++) {
        float t = from + (float(i) + jitter) * size;
        vec3 p = vec3(0.0, height, 0.0) + dir * t;
        float d = density(p, true);
        if (d > 0.0) {
            float shade = 0.0;
            shade += density(p + SunDirection.xyz * 22.0, false) * 30.0;
            shade += density(p + SunDirection.xyz * 62.0, false) * 55.0;
            shade += density(p + SunDirection.xyz * 140.0, false) * 60.0;
            shade += density(p + SunDirection.xyz * 230.0, false) * 60.0;
            float direct = exp(-shade * 0.035) * 0.72 + exp(-shade * 0.008) * 0.28;
            float h = (p.y - CLOUD_BASE) / (CLOUD_TOP - CLOUD_BASE);
            vec3 color = SunColor.rgb * direct * glow * 0.62 * (1.0 - exp(-d * 9.0) * 0.45) + mix(below, above, 0.25 + 0.75 * h);
            float pass = exp(-d * size * 0.045);
            light += left * (1.0 - pass) * color * mix(0.42, 1.0, SkyLight.a);
            left *= pass;
            if (left < 0.02) { left = 0.0; break; }
        }
    }
    // Far clouds disappear in the haze
    float far = exp(-from / 5200.0) * smoothstep(0.015, 0.07, dir.y);
    fragColor = vec4(light * far, mix(1.0, left, far));
}

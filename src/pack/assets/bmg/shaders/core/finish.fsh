#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <bmg:tonemap.glsl>
#include <bmg:drops.glsl>

uniform sampler2D SceneColor;
uniform sampler2D Noise;
uniform sampler2D SceneDepth;
uniform sampler2D Rays;
uniform sampler2D Bounce;
uniform sampler2D Glow0;
uniform sampler2D Glow1;
uniform sampler2D Glow2;
uniform sampler2D Glow3;
uniform sampler2D Glow4;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor;

vec2 seen; // the place on the picture, moved where drops bend the light

vec3 soft(sampler2D picture) {
    vec2 t = 0.75 / vec2(textureSize(picture, 0));
    return (textureLod(picture, seen + t, 0.0).rgb + textureLod(picture, seen - t, 0.0).rgb
        + textureLod(picture, seen + vec2(t.x, -t.y), 0.0).rgb + textureLod(picture, seen + vec2(-t.x, t.y), 0.0).rgb) * 0.25;
}

// Water takes the red out of the light first, and shafts of sunlight hang in it
vec3 underWater(vec3 linear, float distance, vec3 dir) {
    float d = min(distance, 160.0);
    float day = dot(SkyLight.rgb, vec3(0.33)) * 1.6 + dot(SunColor.rgb, vec3(0.05));
    vec3 deep = mix(vec3(0.004, 0.050, 0.085), vec3(0.035, 0.24, 0.27), smoothstep(-0.6, 0.9, dir.y)) * day;
    vec3 side = normalize(cross(SunDirection.xyz, vec3(0.31, 0.12, 0.94))), other = cross(SunDirection.xyz, side);
    float a = atan(dot(dir, side), dot(dir, other)), time = ShadowTexel.z;
    float shaft = 0.5 + 0.25 * sin(a * 9.0 + time * 0.23) + 0.25 * sin(a * 23.0 - time * 0.31 + 2.0 * sin(a * 5.0));
    shaft *= 0.6 + 0.4 * sin(a * 47.0 + time * 0.4);
    float near = max(dot(dir, SunDirection.xyz), 0.0);
    vec3 rays = SunColor.rgb * vec3(0.30, 0.85, 0.90) * shaft * shaft * (0.02 + 0.16 * near * near) * (1.0 - exp(-d * 0.05)) * smoothstep(-0.7, 0.6, dir.y);
    return linear * exp(-d * vec3(0.150, 0.034, 0.022)) + deep * (1.0 - exp(-d * vec3(0.060, 0.046, 0.042))) + rays;
}

void main() {
    vec4 drop = vec4(0.0);
    seen = texCoord;
    if (Place.w > 0.01) {
        float wide = float(textureSize(SceneColor, 0).x) / float(textureSize(SceneColor, 0).y);
        drop = dropsOnEye(texCoord * vec2(wide, 1.0), ShadowTexel.z, Place.w);
        seen = clamp(texCoord + drop.xy * 2.2 / vec2(wide, 1.0), 0.002, 0.998);
    }
    if (Ambient.a > 0.5) seen += vec2(sin(texCoord.y * 17.0 + ShadowTexel.z * 1.7), cos(texCoord.x * 13.0 + ShadowTexel.z * 1.3)) * 0.0014;
    if (SunColor.a < 0.5 && SunDirection.a < 0.5 && Ambient.r > Ambient.b) {
        // Hot air makes things far away tremble
        vec4 there = ScreenToWorld * vec4(texCoord * 2.0 - 1.0, max(textureLod(SceneDepth, texCoord, 0.0).r, 1e-6), 1.0);
        float hot = smoothstep(14.0, 60.0, length(there.xyz / there.w));
        vec2 wave = texture(Noise, texCoord * vec2(2.3, 1.1) - vec2(0.0, ShadowTexel.z * 0.05)).ba + texture(Noise, texCoord * vec2(5.1, 2.7) - vec2(0.02, 0.11) * ShadowTexel.z).ab - 1.0;
        seen = clamp(seen + wave * 0.0034 * hot, 0.001, 0.999);
    }
    vec3 color = textureLod(SceneColor, seen, 0.0).rgb;
    float depth = textureLod(SceneDepth, seen, 0.0).r;
    vec4 p = ScreenToWorld * vec4(seen * 2.0 - 1.0, max(depth, 1e-6), 1.0);
    float distance = depth == 0.0 ? 5000.0 : length(p.xyz / p.w);

    // Both pictures are half as large and grainy. Neighbors at the same distance smooth them out
    vec2 texel = 1.0 / vec2(textureSize(Rays, 0));
    float sum = 0.0, weights = 0.0, others = 0.0;
    vec4 bounce = vec4(0.0);
    vec2 corner = (floor(seen / texel - 0.5) + 0.5) * texel;
    for (int x = -1; x <= 2; x++) {
        for (int y = -1; y <= 2; y++) {
            vec2 uv = corner + vec2(x, y) * texel;
            vec2 r = textureLod(Rays, uv, 0.0).rb;
            float apart = abs(r.y - distance), w = exp(-apart / (0.04 * distance + 0.05)) + 1e-4;
            sum += r.x * w;
            weights += w;
            w = exp(-apart / (0.02 * distance + 0.05)) + 1e-4;
            bounce += textureLod(Bounce, uv, 0.0) * w;
            others += w;
        }
    }
    sum /= weights;
    bounce /= others;
    vec3 linear = color * color;
    vec3 own = linear / (max(linear.r, max(linear.g, linear.b)) + 0.06) * 0.6;
    color = sqrt(linear * mix(0.08, 1.0, bounce.a) + own * bounce.rgb);

    if (Ambient.a > 0.5 && SunColor.a > 0.5) color = sqrt(clamp(underWater(color * color, distance, normalize(direction)), 0.0, 1.0));

    float mu = dot(normalize(direction), SunDirection.xyz);
    float glow = 0.16 / pow(1.30 - 1.12 * mu, 1.5) + 0.05;
    vec3 rays = SunColor.rgb * sum * glow * mix(0.55, 0.16, smoothstep(0.05, 0.7, RealSun.y));
    // The black hole stays black
    if (SunColor.a < 0.5 && depth == 0.0) rays *= 0.22;
    color = 1.0 - (1.0 - color) * exp(-rays);

    vec3 light = soft(Glow0) * 0.30 + soft(Glow1) * 0.25 + soft(Glow2) * 0.20 + soft(Glow3) * 0.15 + soft(Glow4) * 0.10;
    color = 1.0 - (1.0 - color) * (1.0 - clamp(light * 0.42, 0.0, 1.0));
    // Light of the sky gathers on the rim of a drop
    vec3 rim = sqrt(SkyLight.rgb * 1.1 + SunColor.rgb * 0.10 + Ambient.rgb);
    color = mix(color, color * 0.90 + 0.02, drop.w);
    color = 1.0 - (1.0 - color) * (1.0 - clamp(rim * drop.z * 0.8, 0.0, 1.0));
    fragColor = vec4(dither(color, gl_FragCoord.xy), 1.0);
}

#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <bmg:atmosphere.glsl>
#include <bmg:tonemap.glsl>

uniform sampler2D CloudPicture;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor;

float hash(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

vec3 stars(vec3 dir) {
    // They turn together with the sun
    vec3 d = vec3(dir.x * RealSun.y - dir.y * RealSun.x, dir.x * RealSun.x + dir.y * RealSun.y, dir.z) * 170.0;
    vec3 cell = floor(d);
    float h = hash(cell);
    if (h < 0.9955) return vec3(0.0);
    vec3 center = cell + 0.3 + 0.4 * vec3(hash(cell + 7.0), hash(cell + 13.0), hash(cell + 29.0));
    float size = length(d - center);
    float bright = pow((h - 0.9955) / 0.0045, 4.0) * 1.6 + 0.35;
    vec3 tint = mix(vec3(1.0, 0.78, 0.6), vec3(0.7, 0.82, 1.0), hash(cell + 3.0));
    return tint * bright * smoothstep(0.5, 0.0, size);
}

vec3 moon(vec3 dir) {
    vec3 m = -RealSun.xyz;
    vec3 side = vec3(0.0, 0.0, 1.0), top = cross(m, side);
    vec2 p = vec2(dot(dir, side), dot(dir, top)) / 0.045;
    float r = dot(p, p);
    if (dot(dir, m) < 0.0) return vec3(0.0);
    vec3 color = vec3(0.30, 0.42, 0.7) * 0.02 / (0.4 + r * 0.25);
    if (r < 1.0) {
        vec3 n = vec3(p, sqrt(1.0 - r));
        float a = ShadowTexel.a * 6.2831853;
        float lit = smoothstep(-0.02, 0.25, dot(n, vec3(sin(a), 0.0, cos(a))));
        float spots = texture(Noise, p * 0.035 + 0.4).a;
        color += vec3(0.95, 0.97, 1.0) * (0.55 + 0.75 * smoothstep(0.3, 0.7, spots)) * (lit * 1.3 + 0.012) * smoothstep(1.0, 0.93, r);
    }
    return color;
}

void main() {
    vec3 dir = normalize(direction);
    vec3 color = atmosphere(dir);
    float clear = SkyLight.a * SkyLight.a;
    float over = smoothstep(-0.01, 0.03, dir.y);
    float mu = dot(dir, RealSun.xyz);
    vec3 sunTint = exp(-(AIR + MIST) / (max(RealSun.y, 0.0) + 0.075) * 0.55);
    color += sunTint * smoothstep(0.99935, 0.99965, mu) * 60.0 * over * clear;
    color += sunTint * pow(max(mu, 0.0), 900.0) * 1.8 * clear * smoothstep(-0.1, 0.05, RealSun.y);
    if (RealSun.a > 0.0) {
        color += stars(dir) * RealSun.a * over * smoothstep(0.0, 0.25, dir.y) * clear;
    }
    color += moon(dir) * over * clear * smoothstep(0.25, -0.1, RealSun.y);

    // High thin clouds of ice
    if (dir.y > 0.02) {
        vec2 p = dir.xz / (dir.y + 0.12) * 2600.0 + Viewer.xy * 0.6;
        float streaks = texture(Noise, p * vec2(1.0, 3.2) / 26000.0).b * 0.62 + texture(Noise, (p + p.yx * 0.3) * vec2(1.0, 4.5) / 7000.0).a * 0.38;
        float ice = smoothstep(0.50, 0.85, streaks) * 0.24 * smoothstep(0.02, 0.45, dir.y) * clear;
        color = mix(color, SunColor.rgb * (0.22 + 0.35 * pow(max(mu, 0.0), 6.0)) + SkyLight.rgb * 0.9, ice);
    }

    // Four looks smooth out the grain of the smaller picture
    vec2 texel = 0.75 / vec2(textureSize(CloudPicture, 0));
    vec4 clouds = texture(CloudPicture, texCoord + texel * vec2(1.0, 0.4)) + texture(CloudPicture, texCoord + texel * vec2(-0.4, 1.0))
        + texture(CloudPicture, texCoord + texel * vec2(-1.0, -0.4)) + texture(CloudPicture, texCoord + texel * vec2(0.4, -1.0));
    clouds *= 0.25;
    color = color * clouds.a + clouds.rgb;
    fragColor = vec4(dither(toScreen(color), gl_FragCoord.xy), 1.0);
}

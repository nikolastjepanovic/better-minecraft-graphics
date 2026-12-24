#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>

uniform sampler2D SceneColor;
uniform sampler2D SceneDepth;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor; // light that comes from the things around, a: how open the corner is

vec3 at(vec2 uv) {
    vec4 p = ScreenToWorld * vec4(uv * 2.0 - 1.0, max(textureLod(SceneDepth, uv, 0.0).r, 1e-6), 1.0);
    return p.xyz / p.w;
}

void main() {
    vec3 position = at(texCoord);
    float distance = length(position);
    fragColor = vec4(0.0, 0.0, 0.0, 1.0);
    if (textureLod(SceneDepth, texCoord, 0.0).r == 0.0 || distance > 128.0) return;
    vec3 dir = position / distance;
    vec2 texel = 1.0 / vec2(textureSize(SceneDepth, 0));
    vec3 l = position - at(texCoord - vec2(texel.x, 0.0)), r = at(texCoord + vec2(texel.x, 0.0)) - position;
    vec3 d = position - at(texCoord - vec2(0.0, texel.y)), u = at(texCoord + vec2(0.0, texel.y)) - position;
    vec3 normal = normalize(cross(dot(l, l) < dot(r, r) ? l : r, dot(d, d) < dot(u, u) ? d : u));
    if (dot(normal, dir) > 0.0) normal = -normal;

    // Sixteen different patterns that repeat every 4 x 4 pixels, exactly what gets smoothed out later
    ivec2 cell = ivec2(gl_FragCoord.xy) & 3;
    int order = (cell.x * 5 + cell.y * 3 + (cell.x ^ cell.y) * 4) & 15;
    float noise = (float(order) + 0.5) / 16.0;

    const float radius = 1.1;
    vec2 scale = vec2(texel.x / texel.y, 1.0) * 0.75 / max(distance, 0.6);
    float closed = 0.0;
    for (int i = 0; i < 16; i++) {
        float a = (float(i) + noise) * 2.3999632, q = sqrt((float(i) + noise) / 16.0);
        vec3 v = at(texCoord + vec2(cos(a), sin(a)) * scale * radius * q) - position;
        float far = dot(v, v);
        closed += max(dot(v, normal) / sqrt(far + 1e-4) - 0.12, 0.0) * max(1.0 - far / (radius * radius * 1.6), 0.0);
    }
    float open = clamp(1.0 - closed / 16.0 * 2.1, 0.0, 1.0);

    vec3 light = vec3(0.0);
    for (int i = 0; i < 24; i++) {
        float a = (float(i) + noise) * 2.3999632 + 1.0, q = (float(i) + noise) / 24.0;
        vec2 uv = texCoord + vec2(cos(a), sin(a)) * scale * (0.25 + 6.0 * q * q);
        if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) continue;
        if (textureLod(SceneDepth, uv, 0.0).r == 0.0) continue;
        vec3 v = at(uv) - position;
        float far = dot(v, v);
        float facing = max(dot(v, normal) / sqrt(far + 1e-4) - 0.05, 0.0);
        vec3 color = textureLod(SceneColor, uv, 0.0).rgb;
        light += color * color * facing / (1.0 + far * 0.12);
    }
    float fade = 1.0 - smoothstep(80.0, 128.0, distance);
    fragColor = vec4(light / 24.0 * 3.2 * fade, mix(1.0, open, fade));
}

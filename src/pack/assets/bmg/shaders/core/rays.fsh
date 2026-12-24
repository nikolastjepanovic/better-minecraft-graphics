#version 450
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <bmg:atmosphere.glsl>
#include <bmg:shadows.glsl>

uniform sampler2D SceneDepth;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor; // how much sun is in the air, z: distance

const float REACH = 180.0;

vec3 at(vec2 uv) {
    vec4 p = ScreenToWorld * vec4(uv * 2.0 - 1.0, max(textureLod(SceneDepth, uv, 0.0).r, 1e-6), 1.0);
    return p.xyz / p.w;
}

float lit(vec3 p) {
    vec3 s = shadowPosition(ShadowNearMat, p);
    if (all(lessThan(abs(s.xy - 0.5), vec2(0.48)))) return step(textureLod(ShadowNear, s.xy, 0.0).r, s.z);
    s = shadowPosition(ShadowFarMat, p);
    if (all(lessThan(abs(s.xy - 0.5), vec2(0.49)))) return step(textureLod(ShadowFar, s.xy, 0.0).r, s.z);
    return 1.0;
}

void main() {
    vec3 dir = normalize(direction);
    float depth = textureLod(SceneDepth, texCoord, 0.0).r;
    vec3 position = at(texCoord);
    float distance = depth == 0.0 ? 100000.0 : length(position);
    float noise = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));

    float sum = 0.0;
    if (SunDirection.a > 0.0) {
        float reach = min(distance, REACH);
        float before = 0.0;
        for (int i = 1; i <= 36; i++) {
            // Shorter steps close to the eye
            float x = float(i) / 36.0;
            float next = reach * x * x;
            sum += lit(dir * mix(before, next, noise)) * (next - before);
            before = next;
        }
        sum /= REACH;
    }

    fragColor = vec4(sum, 0.0, min(distance, 5000.0), 1.0);
}

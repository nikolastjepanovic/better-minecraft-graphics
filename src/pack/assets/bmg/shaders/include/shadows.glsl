#ifndef BMG_SHADOWS_GLSL
#define BMG_SHADOWS_GLSL

uniform sampler2D ShadowNear;
uniform sampler2D ShadowFar;
uniform sampler2D ShadowThings;

// The pictures reach so many blocks from front to back
const float SHADOW_DEPTH = 640.0;

float grain(vec2 pixel) {
    return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

// How much sun gets through, smooth between the texels. Reads four texels per fetch.
float shadowGather(sampler2D map, vec2 uv, float depth) {
    vec2 size = vec2(textureSize(map, 0));
    vec2 p = uv * size - 0.5;
    vec2 f = fract(p);
    vec4 lit = step(textureGather(map, (floor(p) + 1.0) / size), vec4(depth));
    vec2 row = mix(lit.wx, lit.zy, f.x);
    return mix(row.x, row.y, f.y);
}

vec3 shadowPosition(mat4 m, vec3 position) {
    vec3 p = (m * vec4(position, 1.0)).xyz;
    return vec3(p.xy * 0.5 + 0.5, p.z);
}

// The sun is a disc: a shadow is sharp next to the thing that throws it and gets softer farther away
float shadowSoft(sampler2D map, mat4 m, vec3 p, vec3 normal, float texel, float widest, int looks) {
    float blocks = texel * float(textureSize(map, 0).x);
    // A lit surface itself gets nearer to the sun to one side. Without this it would shade itself
    vec3 n = mat3(m) * normal;
    n = vec3(n.xy * blocks * blocks * 0.25, n.z * SHADOW_DEPTH * SHADOW_DEPTH);
    vec2 slope = abs(n.z) > 1e-6 ? -n.xy / n.z * 2.0 : vec2(0.0);
    float limit = 3.5 * blocks / SHADOW_DEPTH;
    slope *= min(1.0, limit / max(length(slope), 1e-9));

    float turn = grain(gl_FragCoord.xy) * 6.2831853;
    float sum = 0.0, count = 0.0;
    float search = widest / blocks;
    int first = looks > 10 ? 10 : 6;
    for (int i = 0; i < first; i++) {
        float a = turn + float(i) * 2.3999632;
        vec2 offset = vec2(cos(a), sin(a)) * sqrt((float(i) + 0.5) / float(first)) * search;
        float front = textureLod(map, p.xy + offset, 0.0).r - (p.z + dot(offset, slope));
        if (front > 0.0) {
            sum += front;
            count += 1.0;
        }
    }
    if (count == 0.0) return 1.0;
    // Shadow all around: nothing of the sun is left
    if (int(count) == first) return 0.0;
    float radius = clamp(sum / count * SHADOW_DEPTH * 0.02, texel * 1.3, widest) / blocks;
    float lit = 0.0;
    for (int i = 0; i < looks; i++) {
        float a = turn + float(i) * 2.3999632;
        vec2 offset = vec2(cos(a), sin(a)) * sqrt((float(i) + 0.5) / float(looks)) * radius;
        lit += shadowGather(map, p.xy + offset, p.z + dot(offset, slope));
    }
    return lit / float(looks);
}

float sunVisibility(vec3 position, vec3 normal, float slope) {
    vec3 near = shadowPosition(ShadowNearMat, position + normal * ShadowTexel.x * (1.5 + 2.0 * slope));
    vec2 edge = abs(near.xy * 2.0 - 1.0);
    float inNear = 1.0 - smoothstep(0.85, 0.97, max(edge.x, edge.y));
    float lit = 1.0;
    if (inNear < 1.0) {
        vec3 far = shadowPosition(ShadowFarMat, position + normal * ShadowTexel.y * (1.5 + 2.0 * slope));
        vec2 farEdge = abs(far.xy * 2.0 - 1.0);
        float inFar = 1.0 - smoothstep(0.88, 0.98, max(farEdge.x, farEdge.y));
        if (inFar > 0.0) {
            lit = mix(1.0, shadowSoft(ShadowFar, ShadowFarMat, far, normal, ShadowTexel.y, 0.9, 10), inFar);
        }
    }
    if (inNear > 0.0) {
        lit = mix(lit, shadowSoft(ShadowNear, ShadowNearMat, near, normal, ShadowTexel.x, 0.7, dot(position, position) < 576.0 ? 18 : 10), inNear);
    }
    if (lit > 0.0) {
        vec3 thing = shadowPosition(ShadowThingsMat, position + normal * Place.z * (2.0 + 2.0 * slope));
        if (all(lessThan(abs(thing.xy - 0.5), vec2(0.48)))) {
            lit = min(lit, shadowSoft(ShadowThings, ShadowThingsMat, thing, normal, Place.z, 0.35, 10));
        }
    }
    return lit;
}

#endif

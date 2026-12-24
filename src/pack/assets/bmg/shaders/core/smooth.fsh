#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D Picture;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor;

float luma(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}

// Finds stairs along edges and blends a little along the edge
void main() {
    vec2 t = 1.0 / vec2(textureSize(Picture, 0));
    vec3 center = textureLod(Picture, texCoord, 0.0).rgb;
    float m = luma(center);
    float nw = luma(textureLod(Picture, texCoord + t * vec2(-0.5, -0.5), 0.0).rgb);
    float ne = luma(textureLod(Picture, texCoord + t * vec2(0.5, -0.5), 0.0).rgb);
    float sw = luma(textureLod(Picture, texCoord + t * vec2(-0.5, 0.5), 0.0).rgb);
    float se = luma(textureLod(Picture, texCoord + t * vec2(0.5, 0.5), 0.0).rgb);
    float low = min(m, min(min(nw, ne), min(sw, se))), high = max(m, max(max(nw, ne), max(sw, se)));
    fragColor = vec4(center, 1.0);
    if (high - low < max(0.045, high * 0.11)) return;
    vec2 along = vec2((sw + se) - (nw + ne), (nw + sw) - (ne + se));
    float least = max((nw + ne + sw + se) * 0.03, 0.008);
    along = clamp(along / (min(abs(along.x), abs(along.y)) + least), -6.0, 6.0) * t;
    vec3 a = 0.5 * (textureLod(Picture, texCoord - along / 6.0, 0.0).rgb + textureLod(Picture, texCoord + along / 6.0, 0.0).rgb);
    vec3 b = a * 0.5 + 0.25 * (textureLod(Picture, texCoord - along * 0.5, 0.0).rgb + textureLod(Picture, texCoord + along * 0.5, 0.0).rgb);
    float l = luma(b);
    // Only half, so that the textures stay crisp
    fragColor = vec4(mix(center, l < low || l > high ? a : b, 0.7), 1.0);
}

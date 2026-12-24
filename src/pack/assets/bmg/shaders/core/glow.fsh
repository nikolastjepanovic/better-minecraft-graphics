#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D Picture;

layout(location = 0) in vec2 texCoord;
layout(location = 1) in vec3 direction;

layout(location = 0) out vec4 fragColor;

vec3 look(vec2 uv) {
    vec3 color = textureLod(Picture, uv, 0.0).rgb;
#ifdef FIRST
    // Only bright things glow
    float top = max(color.r, max(color.g, color.b));
    color *= 0.05 + smoothstep(0.72, 1.0, top) * 1.6;
#endif
    return color;
}

void main() {
    vec2 t = 1.0 / vec2(textureSize(Picture, 0));
    vec3 sum = look(texCoord) * 4.0;
    sum += (look(texCoord + t * vec2(-1.0, -1.0)) + look(texCoord + t * vec2(1.0, -1.0)) + look(texCoord + t * vec2(-1.0, 1.0)) + look(texCoord + t)) * 2.0;
    sum += look(texCoord + t * vec2(-2.4, 0.0)) + look(texCoord + t * vec2(2.4, 0.0)) + look(texCoord + t * vec2(0.0, -2.4)) + look(texCoord + t * vec2(0.0, 2.4));
    fragColor = vec4(sum / 16.0, 1.0);
}

#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <minecraft:fullscreen_triangle.glsl>

layout(location = 0) out vec2 texCoord;
layout(location = 1) out vec3 direction;

void main() {
    vec2 position = fullscreen_triangle_position();
    gl_Position = vec4(position, 0.5, 1.0);
    texCoord = position * 0.5 + 0.5;
    vec4 near = ScreenToWorld * vec4(position, 1.0, 1.0);
    direction = near.xyz / near.w;
}

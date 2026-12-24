#version 330
#extension GL_ARB_separate_shader_objects : require

#include <bmg:sun.glsl>
#include <minecraft:dynamictransforms.glsl>

layout(location = 0) in vec3 Position;
layout(location = 2) in vec2 UV0;

layout(location = 0) out vec2 texCoord0;

void main() {
    vec3 position = mat3(ViewToWorld) * (ModelViewMat * vec4(Position, 1.0)).xyz;
    gl_Position = ShadowThingsMat * vec4(position, 1.0);
    texCoord0 = UV0;
}

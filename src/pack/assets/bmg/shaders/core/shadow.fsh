#version 330
#extension GL_ARB_separate_shader_objects : require

#ifdef EYE
#include <minecraft:globals.glsl>
#include <minecraft:texture_sampling.glsl>
#include <minecraft:terrainglobals.glsl>
#endif

uniform sampler2D Sampler0;

layout(location = 0) in vec2 texCoord0;

void main() {
#ifdef ALPHA_CUTOUT
#ifdef EYE
    // Exactly like the shader that paints the blocks. Otherwise it leaves out a point that hides everything behind it already
    float alpha = (UseRgss == 1 ? sampleRGSS(Sampler0, texCoord0, 1.0 / TextureSize) : sampleNearest(Sampler0, texCoord0, 1.0 / TextureSize)).a;
#else
    float alpha = texture(Sampler0, texCoord0).a;
#endif
    if (alpha < ALPHA_CUTOUT) {
        discard;
    }
#endif
}

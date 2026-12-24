#ifndef BMG_SUN_GLSL
#define BMG_SUN_GLSL

layout(std140) uniform Sun {
    mat4 ShadowNearMat;
    mat4 ShadowFarMat;
    mat4 ScreenToWorld;
    mat4 WorldToScreen;
    mat4 ViewToWorld;
    mat4 LastWorldToScreen; // the frame before
    mat4 LastScreenToWorld;
    mat4 ShadowThingsMat;
    vec4 SunDirection; // towards the sun or moon, a: how much of it is above the horizon
    vec4 SunColor;     // a: 1 if this world has a sky
    vec4 SkyLight;     // a: 1 in clear weather, less in rain
    vec4 ShadowTexel;  // blocks per texel, near and far, z: seconds, a: phase of the moon
    vec4 RealSun;      // towards the sun, also at night, a: how bright the stars are
    vec4 Viewer;       // position for the noise of the clouds, z: 1 in a world, a: height
    vec4 WaterStill;   // where these are in the picture of all blocks
    vec4 WaterFlow;
    vec4 LastMove;     // how far the camera moved since the frame before, a: 1 if there was one
    vec4 Ambient;      // light that is everywhere, a: 1 if the eye is under water
    vec4 Place;        // position in the world, starts again every 1024 blocks, z: blocks per texel of the shadows of things, w: drops on the eye
    vec4 Rock;         // where the volcanic rock is in the picture of all blocks, red: color, green: height
};

#endif

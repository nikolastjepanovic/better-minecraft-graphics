#ifndef BMG_WIND_GLSL
#define BMG_WIND_GLSL

uniform sampler2D Noise;
uniform sampler2D Kinds;

// How far leaves and plants are moved. center is the middle of the face in the picture of all blocks
vec3 wind(vec3 place, vec2 uv, vec2 center, float sky) {
    float kind = textureLod(Kinds, center, 0.0).r;
    if (kind < 0.1) return vec3(0.0);
    float time = ShadowTexel.z;
    float amount = 1.0;
    bool top = uv.y < center.y;
    if (kind > 0.7) amount = top ? 2.1 : 1.0;
    else if (kind > 0.4) amount = top ? 1.0 : 0.0;
    else amount = 0.42;
    float gust = textureLod(Noise, (place.xz - vec2(time * 3.0, time * 1.4)) / 128.0, 0.0).b;
    float strength = (0.25 + 1.1 * gust * gust) * mix(1.9, 1.0, SkyLight.a) * smoothstep(0.45, 0.95, sky);
    const float turn = 6.2831853 / 1024.0; // fits the place where the numbers start again
    float a = sin(time * 2.3 + dot(place.xz, vec2(112.0, 81.0)) * turn + place.y * 0.6);
    float b = sin(time * 3.9 + dot(place.xz, vec2(-190.0, 233.0)) * turn + place.y * 1.1);
    float c = sin(time * 3.1 + dot(place.xz, vec2(270.0, -141.0)) * turn);
    vec3 move = vec3(a * 0.6 + b * 0.4 + gust * 1.1, (b * c) * (kind < 0.4 ? 0.35 : 0.0), c * 0.6 - b * 0.3 + gust * 0.5);
    return move * amount * strength * 0.075;
}

#endif

#ifndef BMG_ATMOSPHERE_GLSL
#define BMG_ATMOSPHERE_GLSL

uniform sampler2D Noise;

const float CLOUD_BASE = 420.0;
const float CLOUD_TOP = 700.0;

// How much light air and mist scatter, on the way straight up
const vec3 AIR = vec3(0.046, 0.108, 0.265);
const float MIST = 0.035;

vec3 atmosphere(vec3 dir) {
    float h = max(dir.y, 0.0);
    float mu = clamp(dot(dir, RealSun.xyz), -1.0, 1.0);
    float up = RealSun.y;
    float day = smoothstep(-0.2, 0.12, up);
    vec3 loss = AIR + MIST;
    vec3 seen = 1.0 - exp(-loss / (h + 0.16));
    // Low sunlight goes a long way through the air and gets red, most of all near the ground
    vec3 sun = exp(-(AIR + MIST * 0.5) / (max(up, 0.0) + 0.062) * mix(0.3, 1.0, exp(-h * 4.0)));
    float air = 0.75 * (1.0 + mu * mu);
    float g = 0.76;
    float mist = 0.42 * (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * mu, 1.5) + 0.35;
    vec3 color = (AIR * air + MIST * mist) / loss * seen * sun * 3.1 * day;
    // Near the horizon the light has bounced around so often that it is almost white
    float gray = dot(color, vec3(0.25, 0.45, 0.3));
    color = mix(color, gray * vec3(0.94, 1.0, 1.08), 0.55 * exp(-h * 7.0) * smoothstep(0.12, 0.5, up));
    // The blue hour and the night
    color += vec3(0.035, 0.06, 0.15) * smoothstep(-0.32, -0.02, up) * (1.0 - smoothstep(0.0, 0.35, up)) * (0.5 + 0.5 * h);
    color += vec3(0.007, 0.013, 0.030) * (1.3 - h * 0.6);
    // Rain clouds hide all of it
    float dull = dot(color, vec3(0.3, 0.45, 0.25));
    return mix(dull * vec3(0.52, 0.56, 0.62), color, SkyLight.a * SkyLight.a);
}

// The End: violet dust, brighter towards the black hole
vec3 endHaze(vec3 dir) {
    float near = max(dot(dir, SunDirection.xyz), 0.0);
    return vec3(0.034, 0.018, 0.058) + vec3(0.115, 0.050, 0.165) * near * near * near;
}

float cloudCover(vec2 p) {
    p += Viewer.xy;
    float cover = texture(Noise, p / 7168.0).b * 0.72 + texture(Noise, p / 1792.0).a * 0.28;
    return smoothstep(mix(0.30, 0.50, SkyLight.a), 0.74, cover);
}

// The clouds as a flat picture, for shadows and reflections
float cloudsAlong(vec3 from, vec3 dir) {
    if (dir.y < 0.03) return 0.0;
    float t = (CLOUD_BASE + 60.0 - Viewer.a - from.y) / dir.y;
    return cloudCover(from.xz + dir.xz * t) * smoothstep(0.03, 0.2, dir.y);
}

#endif

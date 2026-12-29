#ifndef BMG_SURFACE_GLSL
#define BMG_SURFACE_GLSL

#include <bmg:shadows.glsl>

vec3 toLinear(vec3 c) {
    c = c * 0.985 + 0.015; // nothing is completely black
    return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

// Direct light of the sun or moon that arrives here
float sunReaching(vec3 position, vec3 normal, float slope, float sky) {
    if (SunDirection.a <= 0.0 || sky <= 0.0) return 0.0;
    float lit = sunVisibility(position, normal, slope);
    if (lit > 0.0) {
        lit *= 1.0 - 0.72 * cloudsAlong(position, SunDirection.xyz);
    }
    // Caves far from the shadow maps still stay dark
    return lit * smoothstep(0.0, 0.35, sky);
}

// All the light that arrives, up says how much the surface looks at the sky
vec3 lightHere(vec3 normal, float sun, float sky, float block) {
    vec3 light = SunColor.rgb * sun;
    light += SkyLight.rgb * sky * sky * (0.72 + 0.28 * normal.y);
    // Sunlight that bounced off the ground
    light += SunColor.rgb * sky * sky * 0.05 * (1.0 - 0.5 * normal.y);
    float torch = block * block;
    light += vec3(1.0, 0.56, 0.24) * (torch * torch * 3.3 + torch * 0.50);
    if (SunColor.a < 0.5 && SunDirection.a < 0.5 && Ambient.r > Ambient.b) {
        // The Nether: seas of lava shine from below, dark smoke hangs above
        float below = 0.5 - 0.5 * normal.y;
        float side = 0.5 + 0.5 * dot(normal, normalize(vec3(0.55, 0.0, 0.83)));
        return light + Ambient.rgb * (0.42 + 0.30 * side) + Ambient.r * vec3(1.55, 0.44, 0.08) * below * sqrt(below);
    }
    return light + Ambient.rgb * (0.85 + 0.15 * normal.y);
}

// Creatures, items and particles
vec3 lightThing(vec3 color, vec3 normal, vec3 position, vec2 levels) {
    vec3 albedo = toLinear(clamp(color, 0.0, 1.0));
    float sky = clamp(levels.y * 1.066, 0.0, 1.0), block = clamp(levels.x * 1.066, 0.0, 1.0);
    float facing = dot(normal, SunDirection.xyz);
    float sun = max(facing, 0.0);
    // Full light of blocks: it burns or shines itself, and the flames around a creature must not shade each other
    if (levels.x > 0.93) sun = 0.0;
    if (sun > 0.0) sun *= sunReaching(position, normal, 1.0 - facing, sky);
    vec3 light = lightHere(normal, sun, sky, block);
    vec3 view = normalize(position);
    float shine = pow(max(dot(reflect(view, normal), SunDirection.xyz), 0.0), 20.0) * 0.06;
    float edge = pow(clamp(1.0 - dot(-view, normal), 0.0, 1.0), 4.0);
    return albedo * light + SunColor.rgb * sun * shine + SkyLight.rgb * sky * sky * edge * 0.10;
}

// Air between the eye and the thing, a: how much of it
vec4 airBetween(vec3 position, float sky) {
    float distance = length(position);
    vec3 view = position / distance;
    if (SunColor.a < 0.5) return vec4(endHaze(view), 0.92 * (1.0 - exp(-pow(distance / 330.0, 1.6))));
    float amount = 1.0 - exp(-distance * mix(0.0042, 0.00105, SkyLight.a) * mix(1.5, 1.0, smoothstep(0.0, 0.4, RealSun.y)));
    return vec4(atmosphere(normalize(vec3(view.x, max(view.y, 0.0) + 0.05, view.z))) * 0.92, amount * smoothstep(0.0, 0.5, sky));
}

// Worlds with haze of our own instead of the fog of the game
bool ownAir() {
    return SunColor.a > 0.5 || SunDirection.a > 0.5;
}

bool hasAir() {
    return SunColor.a > 0.5;
}

#endif

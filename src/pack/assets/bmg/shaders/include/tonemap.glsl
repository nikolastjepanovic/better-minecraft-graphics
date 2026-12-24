#ifndef BMG_TONEMAP_GLSL
#define BMG_TONEMAP_GLSL

vec3 toScreen(vec3 x) {
    x *= 0.62;
    // Mixing the colors a little first keeps bright green from turning neon
    x = mat3(0.842, 0.0423, 0.0424, 0.0784, 0.8785, 0.0784, 0.0792, 0.0792, 0.8792) * x;
    // Bright light rolls off softly instead of being cut
    x = clamp(log2(max(x, 1e-6)) / 16.5 + 0.7557, 0.0, 1.0);
    vec3 x2 = x * x, x4 = x2 * x2;
    x = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232;
    x = mat3(1.1969, -0.0529, -0.0530, -0.0980, 1.1519, -0.0980, -0.0990, -0.0990, 1.1511) * x;
    // More contrast and color, like a photo
    x = max(x, 0.0);
    x = pow(x, vec3(1.15)) * 1.05;
    float gray = dot(x, vec3(0.2126, 0.7152, 0.0722));
    return clamp(gray + (x - gray) * 1.22, 0.0, 1.0);
}

// Hides the steps between the 256 shades of a screen
vec3 dither(vec3 color, vec2 pixel) {
    return color + (fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
}

#endif

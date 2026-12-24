#ifndef BMG_DROPS_GLSL
#define BMG_DROPS_GLSL

vec3 dropHash(vec2 p) {
    vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yzz) * q.zyx);
}

// Rings that raindrops leave on water, as a slope
vec2 rainRings(vec2 p, float time) {
    vec2 slope = vec2(0.0);
    for (int i = 0; i < 3; i++) {
        vec2 q = p * (1.7 + 0.6 * float(i)) + float(i) * 17.3, cell = floor(q);
        vec3 h = dropHash(cell + float(i) * 31.0);
        float t = time * (1.1 + 0.5 * h.z) + h.z * 7.0, age = fract(t);
        h = dropHash(cell + float(i) * 31.0 + floor(t) * 1.7);
        vec2 d = q - cell - (0.30 + 0.40 * h.xy);
        float r = length(d), x = (r - age * 0.30) * 38.0;
        slope += d / max(r, 0.01) * cos(x) * exp(-x * x * 0.09) * (1.0 - age) * smoothstep(0.30, 0.26, r);
    }
    return slope;
}

// One drop is a thick lens. xy: how far it bends, z: light on its rim, w: how much of a drop is here
vec4 lens(vec2 d, float radius) {
    float r = length(d) / radius;
    if (r >= 1.0) return vec4(0.0);
    vec2 to = d / max(length(d), 1e-4);
    float height = sqrt(1.0 - r * r), edge = smoothstep(0.62, 1.0, r);
    float up = dot(to, normalize(vec2(-0.45, 0.9)));
    float rim = edge * (pow(max(up, 0.0), 3.0) * 0.85 + pow(max(-up, 0.0), 4.0) * 0.45) + 0.55 * smoothstep(0.30, 0.0, length(d / radius - vec2(-0.32, 0.42)));
    // In the middle it makes things smaller, at the rim it bends them hard
    return vec4(-d * (0.55 + 1.9 * r * r * r) - to * edge * radius * 0.9, rim * smoothstep(1.0, 0.90, r), smoothstep(1.0, 0.86, r) * (0.65 + 0.35 * height));
}

// Drops on the eye. p: place on the screen, its height is 1 and up is positive
vec4 dropsOnEye(vec2 p, float time, float wet) {
    vec4 found = vec4(0.0);
    // Big ones run down, stop and run again
    for (int i = 0; i < 2 && found.w <= 0.0; i++) {
        vec2 size = i == 0 ? vec2(0.150, 0.92) : vec2(0.085, 0.58);
        vec2 q = p / size + float(i) * 5.7;
        float column = floor(q.x);
        vec3 h = dropHash(vec2(column, 3.0 + float(i)));
        float t = time * (0.10 + 0.10 * h.x) + h.y * 9.0;
        q.y += t + 0.11 * sin(t * 17.0 + h.z * 6.0) + 0.05 * sin(t * 41.0);
        vec2 cell = vec2(column, floor(q.y));
        h = dropHash(cell + 11.0 * float(i + 1));
        if (h.z > wet * 0.62) continue;
        float sway = (0.10 * sin(q.y * 7.0 + h.x * 6.0) + 0.05 * sin(q.y * 17.0)) * smoothstep(0.0, 0.3, fract(q.y));
        vec2 at = vec2(0.32 + 0.36 * h.x + sway * 0.6, 0.16);
        vec2 d = (vec2(fract(q.x), fract(q.y)) - at) * size;
        float radius = size.x * (0.125 + 0.085 * h.y);
        vec2 stretched = d.y > 0.0 ? vec2(d.x * (1.0 + d.y / radius * 0.30), d.y * 0.62) : d;
        found = lens(stretched, radius);
        if (found.w <= 0.0 && d.y > 0.0) {
            // Small ones stay behind on its way
            float line = fract(q.y) - at.y;
            float grid = 26.0, row = floor(p.y / size.y * grid + t * 0.0);
            vec3 k = dropHash(vec2(column * 7.0 + float(i), row));
            vec2 c = vec2((fract(q.x) - at.x) * size.x + (k.x - 0.5) * radius * 0.7, (fract(p.y / size.y * grid) - 0.5) * size.y / grid);
            found = lens(c, radius * (0.18 + 0.26 * k.y) * (1.0 - smoothstep(0.1, 0.8, line)) * step(k.z, 0.75));
        }
    }
    // Small ones sit still, come and dry
    for (int i = 0; i < 2 && found.w <= 0.0; i++) {
        float size = i == 0 ? 0.075 : 0.034;
        vec2 q = p / size + float(i) * 9.1, cell = floor(q);
        vec3 h = dropHash(cell + 71.0 * float(i + 1));
        float t = time * 0.09 * (0.6 + h.z) + h.x * 13.0, age = fract(t);
        h = dropHash(cell + 71.0 * float(i + 1) + floor(t) * 3.1);
        if (h.z > wet * (i == 0 ? 0.34 : 0.46)) continue;
        vec2 d = (q - cell - (0.34 + 0.32 * h.xy)) * size;
        d *= 1.0 + 0.16 * vec2(sin(h.x * 40.0), cos(h.y * 40.0));
        found = lens(d, size * (0.12 + 0.18 * h.x) * smoothstep(0.0, 0.04, age) * smoothstep(1.0, 0.65, age));
    }
    return found;
}

#endif

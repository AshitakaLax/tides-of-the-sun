shader_type canvas_item;
// Fog in whole pixels: two shades, broken up like the skies of the battle pictures, with a clear
// circle where the light is.

uniform vec2 light_at = vec2(160.0, 120.0);
uniform float radius = 80.0;
uniform float drift = 0.0;

const vec3 PALE = vec3(0.714, 0.749, 0.761);
const vec3 DEEP = vec3(0.541, 0.592, 0.639);

varying vec2 place;

float grain(vec2 cell) {
	return fract(sin(dot(cell, vec2(12.99, 78.23))) * 43758.5);
}

float cloud(vec2 at) {
	vec2 cell = floor(at);
	vec2 inside = smoothstep(0.0, 1.0, fract(at));
	return mix(mix(grain(cell), grain(cell + vec2(1.0, 0.0)), inside.x),
			mix(grain(cell + vec2(0.0, 1.0)), grain(cell + vec2(1.0, 1.0)), inside.x), inside.y);
}

void vertex() {
	place = VERTEX;
}

void fragment() {
	vec2 pixel = floor(place);
	float puffs = cloud(vec2(pixel.x + drift, pixel.y * 2.0) / 46.0) * 0.7 + cloud(vec2(pixel.x + drift * 1.4, pixel.y * 2.0) / 19.0) * 0.3;
	// A 4x4 ordered pattern decides which pixels are fog.
	ivec2 spot = ivec2(pixel) & ivec2(3);
	int order = ((spot.x ^ spot.y) & 1) * 8 + (spot.y & 1) * 4 + (((spot.x ^ spot.y) >> 1) & 1) * 2 + ((spot.y >> 1) & 1);
	float threshold = (float(order) + 0.5) / 16.0;
	float thick = clamp((distance(pixel, light_at) - radius + puffs * 34.0) / 46.0, 0.0, 1.0);
	if (thick <= threshold) {
		discard;
	}
	COLOR = vec4(puffs > 0.5 ? PALE : DEEP, 1.0);
}

shader_type canvas_item;
// Takes the color out of the land. Color stays, or comes back, inside a circle around `heart`.

// 0 is healthy, 1 is grey.
uniform float drain : hint_range(0.0, 1.0) = 0.0;
// In map pixels.
uniform vec2 heart = vec2(0.0);
uniform float healthy_radius = 0.0;

const vec3 STATIC_GREY = vec3(0.541, 0.561, 0.596);

varying vec2 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	// COLOR already is the picture here.
	vec4 color = COLOR;
	float light = dot(color.rgb, vec3(0.299, 0.587, 0.114));
	vec3 grey = mix(vec3(light), STATIC_GREY * (0.35 + light), 0.5);
	// Whole pixels, so the edge of the circle is as rough as everything else.
	float inside = step(distance(floor(place), heart), healthy_radius);
	COLOR = vec4(mix(color.rgb, grey, drain * (1.0 - inside)), color.a);
}

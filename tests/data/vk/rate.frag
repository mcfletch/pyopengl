#version 450

// The column and row of the pixel the invocation shades, which a coarse shading rate shares between pixels.
layout(location = 0) out uvec2 position;

void main() {
    position = uvec2(gl_FragCoord.xy);
}

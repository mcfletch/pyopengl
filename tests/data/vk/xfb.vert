#version 450
// Writes (position, vertex index, 1) of every vertex to transform feedback buffer 0.
layout(location = 0) in vec2 position;
layout(location = 0, xfb_buffer = 0, xfb_stride = 16, xfb_offset = 0) out vec4 captured;
void main() {
    captured = vec4(position, float(gl_VertexIndex), 1.0);
    gl_Position = vec4(position, 0.0, 1.0);
}

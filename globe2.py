import moderngl
import pyglet
import numpy as np
from pyrr import Matrix44
import math
from PIL import Image

# Bolparameters
radius = 2.0
stacks = 30
slices = 60

def create_sphere(radius, stacks, slices):
    vertices = []
    indices = []

    # Vertices met texture-coördinaten
    for i in range(stacks + 1):
        theta = math.pi * i / stacks
        v = 1 - i / stacks
        for j in range(slices + 1):
            phi = 2 * math.pi * j / slices
            u = j / slices
            x = radius * math.sin(theta) * math.cos(phi)
            y = radius * math.sin(theta) * math.sin(phi)
            z = radius * math.cos(theta)
            vertices.append([x, y, z, u, v])

    vertices = np.array(vertices, dtype='f4')

    # Indices
    for i in range(stacks):
        for j in range(slices):
            first = i * (slices + 1) + j
            second = first + slices + 1
            indices.extend([first, second, first + 1])
            indices.extend([second, second + 1, first + 1])
    indices = np.array(indices, dtype='i4')

    return vertices, indices


class GlobeWindow(pyglet.window.Window):
    def __init__(self):
        super().__init__(800, 600, "Earth", resizable=True)

        # --- ModernGL context ---
        self.ctx = moderngl.create_context()
        self.rotation = 0.0

        # Orbit camera variabelen
        self.cam_theta = 0.0
        self.cam_phi = 0.3
        self.cam_dist = 6.0

        # --- Fullscreen quad voor sterrenhemel ---
        quad_vertices = np.array([
            -1.0, -1.0,
             1.0, -1.0,
            -1.0,  1.0,
             1.0,  1.0
        ], dtype='f4')

        self.bg_vbo = self.ctx.buffer(quad_vertices.tobytes())

        self.bg_prog = self.ctx.program(
            vertex_shader="""
                #version 330
                in vec2 in_pos;
                out vec2 uv;
                void main() {
                    uv = (in_pos + 1.0) / 2.0;  // [-1,1] -> [0,1]
                    gl_Position = vec4(in_pos, 0.0, 1.0);
                }
            """,
            fragment_shader="""
                #version 330
                in vec2 uv;
                uniform sampler2D bg_tex;
                out vec4 f_color;
                void main() {
                    f_color = texture(bg_tex, uv);
                }
            """
        )

        self.bg_vao = self.ctx.vertex_array(
            self.bg_prog,
            [(self.bg_vbo, "2f", "in_pos")]
        )

        # --- Laad sterrenhemel PNG ---
        bg_img = Image.open("sterrenhemel.jpg").transpose(Image.FLIP_TOP_BOTTOM).convert("RGB")
        self.bg_tex = self.ctx.texture(bg_img.size, 3, bg_img.tobytes())
        self.bg_tex.build_mipmaps()

        # --- Maak bol ---
        self.vertices, self.indices = create_sphere(radius, stacks, slices)
        self.vbo = self.ctx.buffer(self.vertices.tobytes())
        self.ibo = self.ctx.buffer(self.indices.tobytes())

        self.prog = self.ctx.program(
            vertex_shader="""
                #version 330
                uniform mat4 model;
                uniform mat4 view;
                uniform mat4 proj;
                in vec3 in_pos;
                in vec2 in_texcoord;
                out vec2 v_texcoord;
                void main() {
                    gl_Position = proj * view * model * vec4(in_pos, 1.0);
                    v_texcoord = in_texcoord;
                }
            """,
            fragment_shader="""
                #version 330
                in vec2 v_texcoord;
                uniform sampler2D tex;
                out vec4 f_color;
                void main() {
                    f_color = texture(tex, v_texcoord);
                }
            """
        )

        self.vao = self.ctx.vertex_array(
            self.prog,
            [(self.vbo, '3f 2f', 'in_pos', 'in_texcoord')],
            self.ibo
        )

        # Projection matrix
        self.proj_mat = Matrix44.perspective_projection(
            45.0, self.width / self.height, 0.1, 100.0
        )

        # Planeet-texture
        img = Image.open("earth.png").transpose(Image.FLIP_TOP_BOTTOM).convert('RGB')
        self.texture = self.ctx.texture(img.size, 3, img.tobytes())
        self.texture.build_mipmaps()

    # Orbit camera
    def update_camera(self):
        x = self.cam_dist * math.cos(self.cam_phi) * math.sin(self.cam_theta)
        y = self.cam_dist * math.cos(self.cam_phi) * math.cos(self.cam_theta)
        z = self.cam_dist * math.sin(self.cam_phi)

        self.view_mat = Matrix44.look_at(
            eye=(x, y, z),
            target=(0, 0, 0),
            up=(0, 0, 1)
        )

    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        self.cam_theta += dx * 0.01
        self.cam_phi   += dy * 0.01
        self.cam_phi = max(-1.2, min(1.2, self.cam_phi))

    def on_draw(self):
        self.ctx.clear(0.0, 0.0, 0.0)

        # --- teken sterrenhemel ---
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.bg_tex.use()
        self.bg_vao.render(mode=moderngl.TRIANGLE_STRIP)
        self.ctx.enable(moderngl.DEPTH_TEST)

        # --- draai de aarde ---
        self.rotation += 0.05
        model_mat = Matrix44.from_z_rotation(math.radians(self.rotation))

        self.update_camera()
        self.prog['model'].write(model_mat.astype('f4').tobytes())
        self.prog['view'].write(self.view_mat.astype('f4').tobytes())
        self.prog['proj'].write(self.proj_mat.astype('f4').tobytes())

        self.texture.use()
        self.vao.render()

    def on_resize(self, width, height):
        self.ctx.viewport = (0, 0, width, height)
        self.proj_mat = Matrix44.perspective_projection(
            45.0, width / height, 0.1, 100.0
        )


if __name__ == "__main__":
    window = GlobeWindow()
    pyglet.app.run()

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random

# ==========================================
# KONFIGURASI
# ==========================================
W, H = 800, 600
HORIZON = 220  # Y posisi horizon

# ==========================================
# FUNGSI UTILITAS
# ==========================================
def draw_circle(x, y, radius, segments=120):
    glBegin(GL_POLYGON)
    for i in range(segments):
        theta = 2.0 * math.pi * i / segments
        glVertex2f(x + radius * math.cos(theta), y + radius * math.sin(theta))
    glEnd()

def draw_rect(x, y, w, h):
    """Gambar persegi panjang dari titik kiri bawah"""
    glBegin(GL_QUADS)
    glVertex2f(x,     y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x,     y + h)
    glEnd()

def draw_parallelogram(x1, y1, x2, y2, x3, y3, x4, y4):
    glBegin(GL_QUADS)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glVertex2f(x4, y4)
    glEnd()

# ==========================================
# GAMBAR LATAR LANGIT GRADASI
# ==========================================
def draw_sky():
    # Gradasi dari bawah (oranye gelap) ke atas (ungu gelap)
    sky_colors = [
        (0,   (0.35, 0.05, 0.35)),
        (80,  (0.2,  0.03, 0.3)),
        (160, (0.12, 0.01, 0.25)),
        (240, (0.07, 0.0,  0.18)),
        (340, (0.05, 0.0,  0.15)),
        (440, (0.04, 0.0,  0.12)),
        (600, (0.03, 0.0,  0.10)),
    ]
    for i in range(len(sky_colors) - 1):
        y0, c0 = sky_colors[i]
        y1, c1 = sky_colors[i + 1]
        glBegin(GL_QUADS)
        glColor3f(*c0); glVertex2f(0, y0); glVertex2f(W, y0)
        glColor3f(*c1); glVertex2f(W, y1); glVertex2f(0, y1)
        glEnd()

# ==========================================
# GAMBAR GRID LANTAI RETROWAVE
# ==========================================
def draw_grid():
    VP_X = W / 2      # Vanishing point X
    VP_Y = HORIZON    # Vanishing point Y
    FLOOR_Y = 0       # Batas bawah layar

    # Warna dasar lantai (ungu sangat gelap)
    glColor3f(0.08, 0.0, 0.15)
    draw_rect(0, 0, W, HORIZON)

    glLineWidth(1.5)

    # --- Garis vertikal (konvergen ke vanishing point) ---
    num_v = 20
    spread = 1000  # Seberapa lebar di bagian bawah
    for i in range(num_v + 1):
        t = i / num_v
        bx = (VP_X - spread / 2) + t * spread
        # Fade warna makin jauh makin terang (efek depth)
        brightness = 0.3 + 0.5 * abs(t - 0.5) * 2
        glBegin(GL_LINES)
        glColor4f(0.9, 0.1, 0.9, brightness)
        glVertex2f(VP_X, VP_Y)
        glColor4f(0.6, 0.0, 0.6, 0.4)
        glVertex2f(bx, FLOOR_Y)
        glEnd()

    # --- Garis horizontal (perspektif eksponensial) ---
    num_h = 12
    for i in range(num_h):
        t = (i / num_h) ** 1.8  # Eksponensial: rapat di atas, renggang di bawah
        y = HORIZON - t * HORIZON
        # Hitung lebar garis di level ini
        progress = 1.0 - (y / HORIZON)
        left_x  = VP_X - (spread / 2) * progress
        right_x = VP_X + (spread / 2) * progress
        alpha = 0.3 + 0.6 * progress
        glBegin(GL_LINES)
        glColor4f(0.9, 0.1, 0.9, alpha)
        glVertex2f(left_x, y)
        glVertex2f(right_x, y)
        glEnd()

    # Garis horizon terang
    glLineWidth(2.5)
    glBegin(GL_LINES)
    glColor3f(1.0, 0.3, 1.0)
    glVertex2f(0, HORIZON)
    glVertex2f(W, HORIZON)
    glEnd()

# ==========================================
# GAMBAR MATAHARI DENGAN HALO
# ==========================================
def draw_sun(pulse):
    cx, cy = W / 2, HORIZON + 30
    r = 130 + pulse * 5

    # Halo luar (transparan)
    for layer in range(4):
        extra = (4 - layer) * 18
        alpha = 0.07 + layer * 0.05
        glColor4f(1.0, 0.2, 0.0, alpha)
        draw_circle(cx, cy, r + extra)

    # Badan matahari (gradasi manual: kuning di tengah, merah di luar)
    # Lapisan luar: merah-oranye
    glColor3f(0.95, 0.15, 0.0)
    draw_circle(cx, cy, r)
    # Lapisan tengah: oranye
    glColor3f(1.0, 0.35, 0.0)
    draw_circle(cx, cy, r * 0.75)
    # Lapisan dalam: kuning-oranye terang
    glColor3f(1.0, 0.6, 0.1)
    draw_circle(cx, cy, r * 0.45)
    # Inti: kuning cerah
    glColor3f(1.0, 0.85, 0.3)
    draw_circle(cx, cy, r * 0.2)

    # Tutup bagian bawah matahari dengan warna lantai agar terkesan tenggelam
    glColor3f(0.08, 0.0, 0.15)
    draw_rect(0, 0, W, HORIZON)

# ==========================================
# BINTANG (dengan ukuran bervariasi)
# ==========================================
random.seed(42)
STARS = [(random.randint(20, W-20), random.randint(HORIZON+10, H-10),
          random.uniform(1.5, 4.0), random.uniform(0, math.pi * 2))
         for _ in range(60)]

def draw_stars(t):
    for (sx, sy, size, phase) in STARS:
        twinkle = 0.6 + 0.4 * math.sin(t * 2.0 + phase)
        brightness = twinkle
        glPointSize(size)  # Harus di luar glBegin/glEnd
        glColor3f(brightness, brightness, brightness * 0.9)
        glBegin(GL_POINTS)
        glVertex2f(sx, sy)
        glEnd()

# ==========================================
# HURUF — Helper
# ==========================================
def letter_N(ox, oy, w, h, thick):
    """Huruf N di posisi (ox,oy), lebar w, tinggi h, ketebalan thick"""
    # Tiang kiri
    draw_rect(ox, oy, thick, h)
    # Tiang kanan
    draw_rect(ox + w - thick, oy, thick, h)
    # Diagonal
    draw_parallelogram(
        ox,          oy + h,
        ox + thick,  oy + h,
        ox + w,      oy,
        ox + w - thick, oy
    )

def letter_E(ox, oy, w, h, thick):
    """Huruf E"""
    # Tulang punggung
    draw_rect(ox, oy, thick, h)
    # Garis atas
    draw_rect(ox, oy + h - thick, w, thick)
    # Garis tengah
    draw_rect(ox, oy + (h - thick) // 2, w * 0.75, thick)
    # Garis bawah
    draw_rect(ox, oy, w, thick)

def letter_V(ox, oy, w, h, thick):
    """Huruf V"""
    mid_x = ox + w / 2
    # Lengan kiri (miring kanan-bawah)
    draw_parallelogram(
        ox,              oy + h,
        ox + thick,      oy + h,
        mid_x + thick/2, oy,
        mid_x - thick/2, oy
    )
    # Lengan kanan (miring kiri-bawah)
    draw_parallelogram(
        ox + w - thick,  oy + h,
        ox + w,          oy + h,
        mid_x + thick/2, oy,
        mid_x - thick/2, oy
    )

def letter_I(ox, oy, w, h, thick):
    """Huruf I — dengan serif atas/bawah agar proporsional"""
    mid = ox + w / 2
    # Batang utama
    draw_rect(mid - thick/2, oy, thick, h)
    # Serif atas
    draw_rect(ox, oy + h - thick, w, thick)
    # Serif bawah
    draw_rect(ox, oy, w, thick)

# ==========================================
# GAMBAR NAMA NEVIN
# ==========================================
def draw_nevin(t):
    # Animasi: naik-turun smooth
    move_y = math.sin(t * 1.2) * 18

    # Warna neon cycling
    r = 0.2 + 0.3 * abs(math.sin(t * 0.7))
    g = 0.85 + 0.15 * abs(math.cos(t * 0.5))
    b = 0.2 + 0.5 * abs(math.sin(t * 0.9 + 1.0))

    # Layout huruf: total 5 huruf dalam 800px
    # Lebar per huruf ~90px, gap ~18px
    H_LET = 160   # tinggi huruf
    W_LET = 88    # lebar huruf
    THICK = 22    # ketebalan stroke
    GAP   = 16    # jarak antar huruf
    total = 5 * W_LET + 4 * GAP
    start_x = (W - total) / 2
    base_y  = HORIZON + (H - HORIZON - H_LET) / 2 + move_y

    glColor3f(r, g, b)
    positions = [start_x + i * (W_LET + GAP) for i in range(5)]

    letter_N(positions[0], base_y, W_LET, H_LET, THICK)
    letter_E(positions[1], base_y, W_LET, H_LET, THICK)
    letter_V(positions[2], base_y, W_LET, H_LET, THICK)
    letter_I(positions[3], base_y, W_LET, H_LET, THICK)
    letter_N(positions[4], base_y, W_LET, H_LET, THICK)

# ==========================================
# MAIN
# ==========================================
def main():
    pygame.init()
    display = (W, H)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Tugas GrafKom 9 - Nevin Aldora Kayana")

    gluOrtho2D(0, W, 0, H)

    # Aktifkan blending untuk efek transparan/glow
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    t = 0.0
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); quit()

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Urutan render (belakang → depan)
        draw_sky()
        draw_sun(math.sin(t))
        draw_grid()
        draw_stars(t)
        draw_nevin(t)

        pygame.display.flip()
        t += 0.025
        clock.tick(60)   # 60 FPS lebih smooth

if __name__ == "__main__":
    main()
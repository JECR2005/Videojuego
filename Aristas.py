import pygame
import math
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Juego de Conectar Vértices")
font = pygame.font.SysFont("consolas", 24)

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 128, 255)
GRAY = (180, 180, 180)
GREEN = (0, 200, 0)

# ==========================
# NIVELES (vértices + aristas)
# ==========================
levels = [
    ([(400, 200), (300, 400), (500, 400)],
     [(0,1),(1,2),(2,0)]),
    ([(300, 200), (500, 200), (500, 400), (300, 400)],
     [(0,1),(1,2),(2,3),(3,0)]),
    ([(400,150),(550,300),(400,450),(250,300)],
     [(0,1),(1,2),(2,3),(3,0)]),
    ([(400,150),(470,330),(250,230),(550,230),(330,330)],
     [(0,1),(1,2),(2,3),(3,4),(4,0)]),
    ([(400,150),(520,230),(470,380),(330,380),(280,230)],
     [(0,1),(1,2),(2,3),(3,4),(4,0)]),
    ([(300,400),(500,400),(500,250),(300,250),(400,150)],
     [(0,1),(1,2),(2,3),(3,0),(2,4),(3,4)]),
    ([(300,250),(400,200),(500,250),(400,300),
      (350,350),(450,300),(550,350),(450,400)],
     [(0,1),(1,2),(2,3),(3,0),(0,4),(3,5),(2,6),(1,5),(4,5),(5,6),(6,7),(4,7)]),
    ([(350,200),(450,200),(400,150),
      (350,350),(450,350),(400,300)],
     [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(0,3),(1,4),(2,5)]),
    ([(400,150),(520,220),(520,360),(400,430),(280,360),(280,220)],
     [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]),
    ([(300,400),(500,400),(500,250),(300,250),(400,150)],
     [(0,1),(1,2),(2,3),(3,0),(0,4),(1,4),(2,4),(3,4)])
]

# ==========================
# FUNCIONES AUXILIARES
# ==========================
def distance(p1, p2):
    return math.hypot(p1[0]-p2[0], p1[1]-p2[1])

def find_nearest_vertex(pos, vertices, radius=15):
    for i, v in enumerate(vertices):
        if distance(pos, v) < radius:
            return i
    return None

def draw_level(vertices, edges_list, drawn_edges_set):
    for (i, j) in edges_list:
        ekey = frozenset({i, j})
        color = GREEN if ekey in drawn_edges_set else GRAY
        pygame.draw.line(screen, color, vertices[i], vertices[j], 3)
    for i, v in enumerate(vertices):
        pygame.draw.circle(screen, BLUE, v, 10)

# ==========================
# LOOP PRINCIPAL
# ==========================
level = 0
drawing = False
start_vertex = None
drawn_edges = set()

clock = pygame.time.Clock()
def ejecutar_aristas():
    level = 0
    drawing = False
    start_vertex = None
    drawn_edges = set()
    clock = pygame.time.Clock()

    running = True
    while running:
        screen.fill(WHITE)
        vertices, edges = levels[level]
        valid_edges = set(frozenset({i, j}) for (i, j) in edges)
        total_edges = len(valid_edges)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # Salir al menú con ESC
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                idx = find_nearest_vertex(event.pos, vertices)
                if idx is not None:
                    start_vertex = idx
                    drawing = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if len(drawn_edges) > 0:
                    drawn_edges.clear()
                drawing = False
                start_vertex = None

        # Movimiento mientras mantiene el click
        mouse_pressed = pygame.mouse.get_pressed()[0]
        if drawing and mouse_pressed and start_vertex is not None:
            mouse_pos = pygame.mouse.get_pos()
            idx = find_nearest_vertex(mouse_pos, vertices)
            if idx is not None and idx != start_vertex:
                edge_key = frozenset({start_vertex, idx})
                if edge_key in valid_edges:
                    if edge_key not in drawn_edges:
                        drawn_edges.add(edge_key)
                        start_vertex = idx
                        if len(drawn_edges) == total_edges:
                            screen.fill(WHITE)
                            draw_level(vertices, edges, drawn_edges)
                            text1 = font.render(f"Nivel: {level+1}/10", True, BLACK)
                            text2 = font.render(f"Aristas: {len(drawn_edges)}/{total_edges}", True, BLACK)
                            screen.blit(text1, (20, 20))
                            screen.blit(text2, (20, 50))
                            pygame.display.flip()
                            pygame.time.delay(700)
                            drawn_edges.clear()
                            drawing = False
                            start_vertex = None
                            level += 1
                            if level >= len(levels):
                                screen.fill(WHITE)
                                win_text = font.render("¡Has completado todos los niveles!", True, BLUE)
                                screen.blit(win_text, (200, 280))
                                pygame.display.flip()
                                pygame.time.wait(2000)
                                running = False
                    else:
                        drawn_edges.clear()
                        drawing = False
                        start_vertex = None
                else:
                    drawn_edges.clear()
                    drawing = False
                    start_vertex = None

        # Dibujar
        draw_level(vertices, edges, drawn_edges)
        text1 = font.render(f"Nivel: {level+1}/10", True, BLACK)
        text2 = font.render(f"Aristas: {len(drawn_edges)}/{total_edges}", True, BLACK)
        screen.blit(text1, (20, 20))
        screen.blit(text2, (20, 50))

        pygame.display.flip()
        clock.tick(60)

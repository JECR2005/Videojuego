import pygame
import sys
from Aristas import ejecutar_aristas
from flappy_pobre import jugar_flappy_pobre
from esquiva_rectangulos import jugar_esquiva_rectangulos

# Inicializar Pygame
pygame.init()
pygame.mixer.init()

# 🔊 Reproducir música automáticamente al iniciar
pygame.mixer.music.load("menumusic.mp3")
pygame.mixer.music.set_volume(0.6)
pygame.mixer.music.play(-1)  # (-1) = en bucle

# Configuración de ventana
ANCHO, ALTO = 1000, 800
ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Juegos Culeros - Menú Principal")

# Cargar fondo
fondo = pygame.image.load("menu.jpg").convert()
fondo = pygame.transform.scale(fondo, (ANCHO, ALTO))

# Colores
BLANCO = (255, 255, 255)
GRIS = (100, 100, 100)
AZUL = (0, 100, 255)

# Fuente
fuente_titulo = pygame.font.Font(None, 90)
fuente_boton = pygame.font.Font(None, 50)

# ------------------------------
# Clase para botones mejorada
# ------------------------------
class Boton:
    def __init__(self, texto, x, y, ancho, alto, color_normal, color_hover, accion=None):
        self.texto = texto
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.color_normal = color_normal
        self.color_hover = color_hover
        self.accion = accion
        self.hover = False

    def dibujar(self, superficie):
        color = self.color_hover if self.hover else self.color_normal
        pygame.draw.rect(superficie, color, self.rect, border_radius=10)
        texto = fuente_boton.render(self.texto, True, BLANCO)
        superficie.blit(
            texto,
            (
                self.rect.centerx - texto.get_width() // 2,
                self.rect.centery - texto.get_height() // 2,
            ),
        )

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(evento.pos) and self.accion:
                pygame.mixer.music.stop()  # 🔇 Detener música al entrar a un juego
                pygame.time.delay(150)
                self.accion()

# ------------------------------
# Función genérica para juegos sin conexión
# ------------------------------
def juego_placeholder(nombre):
    jugando = True
    while jugando:
        ventana.fill((20, 20, 20))
        texto = fuente_titulo.render(nombre, True, BLANCO)
        ventana.blit(
            texto,
            (ANCHO // 2 - texto.get_width() // 2, ALTO // 2 - texto.get_height() // 2),
        )
        texto2 = fuente_boton.render("Presiona ESC para volver", True, GRIS)
        ventana.blit(
            texto2,
            (ANCHO // 2 - texto2.get_width() // 2, ALTO // 2 + 60),
        )
        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                jugando = False

# ------------------------------
# Crear botones distribuidos
# ------------------------------
ancho_boton = 250
alto_boton = 70
espaciado_x = 300
espaciado_y = 120

centro_x = ANCHO // 2
inicio_y = 300

botones = [
    # Fila superior (2 botones)
    Boton("Aristas", centro_x - espaciado_x // 2 - ancho_boton, inicio_y, ancho_boton, alto_boton, GRIS, AZUL, ejecutar_aristas),
    Boton("Flappy Pobre", centro_x + espaciado_x//1.2 - ancho_boton//2, inicio_y, ancho_boton, alto_boton, GRIS, AZUL, jugar_flappy_pobre),

    # Fila intermedia (2 botones)
    Boton("Esquiva Rectángulos", centro_x - espaciado_x // 2 - ancho_boton,
          inicio_y + espaciado_y + alto_boton, ancho_boton, alto_boton,
          GRIS, AZUL, jugar_esquiva_rectangulos),

    Boton("Juego 4", centro_x + espaciado_x // 2,
          inicio_y + espaciado_y + alto_boton, ancho_boton, alto_boton,
          GRIS, AZUL, lambda: juego_placeholder("Juego 4")),

    # Botón inferior centrado
    Boton("Juego 5", centro_x - ancho_boton // 2,
          inicio_y + 2 * (espaciado_y + alto_boton),
          ancho_boton, alto_boton, GRIS, AZUL,
          lambda: juego_placeholder("Juego 5")),
]

# ------------------------------
# Bucle principal del menú
# ------------------------------
def menu_principal():
    while True:
        ventana.blit(fondo, (0, 0))

        # Título centrado
        titulo = fuente_titulo.render("Juegos Culeros", True, BLANCO)
        ventana.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 120))

        # Dibujar botones
        for boton in botones:
            boton.dibujar(ventana)

        # Eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            for boton in botones:
                boton.manejar_evento(evento)

        pygame.display.flip()

# ------------------------------
# Ejecutar menú principal
# ------------------------------
menu_principal()

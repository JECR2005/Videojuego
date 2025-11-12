import pygame
import random
import sys

def jugar_flappy_pobre():
    # Inicializar pygame
    pygame.init()
    pygame.mixer.init()

    # 🔊 Reproducir música del juego
    pygame.mixer.music.load("Flappymusic.mp3")
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play(-1)  # (-1) = bucle continuo

    # Configuración de pantalla
    ANCHO, ALTO = 1000, 800
    ventana = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Flappy Pobre")

    # Colores
    AZUL = (135, 206, 235)
    VERDE = (0, 200, 0)
    MARRON = (160, 82, 45)
    AMARILLO = (255, 255, 0)
    BLANCO = (255, 255, 255)
    ROJO = (255, 0, 0)

    # Fuente
    fuente = pygame.font.Font(None, 48)
    grande = pygame.font.Font(None, 100)

    # Parámetros del juego
    gravedad = 0.5
    salto = -10
    vel_tuberia = 4.5
    espacio_tuberia = 250
    distancia_tuberias = 350
    ancho_tuberia = 100

    # Configuración del pájaro
    bird = pygame.Rect(200, ALTO // 2, 48, 34)
    vel_y = 0

    # Lista de obstáculos
    obstaculos = []

    # Puntuación y estado del juego
    puntuacion = 0
    juego_activo = False
    esperando_inicio = True
    tiempo = 0
    reloj = pygame.time.Clock()

    def crear_obstaculo():
        """Crea una pareja de tuberías y una moneda entre ellas."""
        altura_centro = random.randint(espacio_tuberia + 100, ALTO - 200)
        top_rect = pygame.Rect(ANCHO, 0, ancho_tuberia, altura_centro - espacio_tuberia // 2)
        bottom_rect = pygame.Rect(ANCHO, altura_centro + espacio_tuberia // 2, ancho_tuberia, ALTO - (altura_centro + espacio_tuberia // 2))
        coin_x = ANCHO + ancho_tuberia // 2 - 15
        coin_y = altura_centro
        coin_rect = pygame.Rect(coin_x, coin_y - 15, 30, 30)
        obstaculos.append({'top': top_rect, 'bottom': bottom_rect, 'coin': coin_rect})

    def dibujar_tuberias():
        for obs in obstaculos:
            pygame.draw.rect(ventana, VERDE, obs['top'])
            pygame.draw.rect(ventana, VERDE, obs['bottom'])
            pygame.draw.rect(ventana, MARRON, obs['top'], 4)
            pygame.draw.rect(ventana, MARRON, obs['bottom'], 4)

    def dibujar_objetos():
        for obs in obstaculos:
            coin = obs['coin']
            if coin:
                pygame.draw.circle(ventana, AMARILLO, coin.center, 15)

    def reiniciar_juego():
        nonlocal bird, vel_y, obstaculos, puntuacion, juego_activo, tiempo, vel_tuberia, esperando_inicio
        bird.y = ALTO // 2
        vel_y = 0
        obstaculos.clear()
        puntuacion = 0
        tiempo = 0
        vel_tuberia = 4.5
        crear_obstaculo()
        juego_activo = False
        esperando_inicio = True

    # Crear primer obstáculo
    crear_obstaculo()

    # Bucle principal del juego
    corriendo = True
    while corriendo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if esperando_inicio:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    esperando_inicio = False
                    juego_activo = True
            elif juego_activo:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    vel_y = salto
            else:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    reiniciar_juego()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop()  # 🔇 Detener música al volver al menú
                    corriendo = False  # ← Te permite salir al menú

        if juego_activo:
            # Física del pájaro
            vel_y += gravedad
            bird.y += vel_y

            # Mover tuberías y monedas
            for obs in obstaculos:
                obs['top'].x -= vel_tuberia
                obs['bottom'].x -= vel_tuberia
                if obs['coin']:
                    obs['coin'].x -= vel_tuberia

            # Agregar nueva tubería
            if obstaculos and obstaculos[-1]['top'].x < ANCHO - distancia_tuberias:
                crear_obstaculo()

            # Eliminar obstáculos fuera de pantalla
            obstaculos = [obs for obs in obstaculos if obs['top'].x + ancho_tuberia > 0]

            # Colisiones con tuberías
            for obs in obstaculos:
                if bird.colliderect(obs['top']) or bird.colliderect(obs['bottom']):
                    juego_activo = False
                    break

            # Recolectar monedas
            for obs in obstaculos:
                coin = obs['coin']
                if coin and bird.colliderect(coin):
                    obs['coin'] = None
                    puntuacion += 1

            # Monedas fuera de pantalla
            for obs in obstaculos:
                coin = obs['coin']
                if coin and coin.x + coin.width < 0:
                    obs['coin'] = None

            # Verificar límites del pájaro
            if bird.y > ALTO or bird.y + bird.height < 0:
                juego_activo = False

            # Aumentar dificultad
            tiempo += 1
            if tiempo % 1200 == 0:
                vel_tuberia += 0.2

        # Dibujar escena
        ventana.fill(AZUL)
        pygame.draw.rect(ventana, VERDE, (0, ALTO - 50, ANCHO, 50))
        pygame.draw.ellipse(ventana, ROJO, bird)
        dibujar_tuberias()
        dibujar_objetos()

        if esperando_inicio:
            titulo = grande.render("Flappy Pobre", True, BLANCO)
            mensaje = fuente.render("Presiona ESPACIO para empezar", True, BLANCO)
            ventana.blit(titulo, (ANCHO // 2 - 250, ALTO // 2 - 120))
            ventana.blit(mensaje, (ANCHO // 2 - 220, ALTO // 2 + 20))
        elif juego_activo:
            texto = fuente.render(f"Puntos: {puntuacion}", True, BLANCO)
            ventana.blit(texto, (30, 30))
        else:
            texto_final = grande.render("GAME OVER", True, ROJO)
            ventana.blit(texto_final, (ANCHO // 2 - 220, ALTO // 2 - 100))
            texto_punt = fuente.render(f"Puntuación: {puntuacion}", True, BLANCO)
            ventana.blit(texto_punt, (ANCHO // 2 - 100, ALTO // 2))
            texto_reinicio = fuente.render("Presiona ESPACIO para reiniciar", True, BLANCO)
            ventana.blit(texto_reinicio, (ANCHO // 2 - 260, ALTO // 2 + 60))
            texto_salir = fuente.render("Presiona ESC para volver al menú", True, BLANCO)
            ventana.blit(texto_salir, (ANCHO // 2 - 260, ALTO // 2 + 120))

        pygame.display.flip()
        reloj.tick(60)

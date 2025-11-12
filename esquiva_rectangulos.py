import pygame
import random
import sys
import os

def jugar_esquiva_rectangulos():
    # Inicializar Pygame y mixer
    pygame.init()
    pygame.mixer.init()

    # --- Configuración del Juego ---
    ANCHO = 800
    ALTO = 600
    VENTANA = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Esquiva los Rectángulos")

    # Colores
    BLANCO = (255, 255, 255)
    AZUL = (0, 0, 255)
    ROJO = (255, 0, 0)
    NEGRO = (0, 0, 0)
    AMARILLO = (255, 255, 0)
    MORADO = (128, 0, 128)
    VERDE = (0, 200, 0)

    # Estados del juego
    ESTADO_JUGANDO = 1
    ESTADO_GAME_OVER = 0
    game_state = ESTADO_JUGANDO

    # Línea divisoria
    LIMITE_X = ANCHO // 3
    GROSOR_LINEA = 5

    # Fuentes
    fuente_contador = pygame.font.Font(None, 36)
    fuente_game_over = pygame.font.Font(None, 60)

    # --- Habilidad Destello ---
    COOLDOWN_DESTELLO = 10000  # milisegundos
    DISTANCIA_DESTELLO = 70
    tecla_destello = pygame.K_SPACE

    tiempo_recarga_destello = 0
    destello_listo = True  # ⚡ ahora empieza cargado

    # --- Audio ---
    SONIDO_DESTELLO = None
    if os.path.exists("flash.mp3"):
        SONIDO_DESTELLO = pygame.mixer.Sound("flash.mp3")

    ruta_musica = "Musica.mp3"
    musica_activa = False

    # Reproducir música automáticamente
    if os.path.exists(ruta_musica):
        pygame.mixer.music.load(ruta_musica)
        pygame.mixer.music.play(-1)
        musica_activa = True

    # --- Jugador y Power-Up ---
    jugador_tamano = 30
    jugador_velocidad_base = 5
    jugador_velocidad_actual = jugador_velocidad_base
    jugador_x = 0
    jugador_y = 0
    direccion_x = 0
    direccion_y = 0

    powerups = []
    VELOCIDAD_AUMENTO = 0.20
    DURACION_AUMENTO = 10000
    powerup_activo = False
    tiempo_fin_powerup = 0
    ultimo_powerup_tiempo = 0
    intervalo_powerup_base = 15000

    # --- Enemigos ---
    enemigos = []
    ultimo_enemigo_tiempo = 0
    intervalo_creacion_base = 2000

    # --- Tiempo ---
    tiempo_inicio = 0
    tiempo_final_game_over = 0

    def inicializar_juego():
        """Reinicia todas las variables del juego."""
        nonlocal jugador_x, jugador_y, jugador_velocidad_actual, powerup_activo, tiempo_fin_powerup
        nonlocal enemigos, powerups, tiempo_inicio, ultimo_enemigo_tiempo, ultimo_powerup_tiempo
        nonlocal game_state, tiempo_recarga_destello, destello_listo, direccion_x, direccion_y

        game_state = ESTADO_JUGANDO
        tiempo_inicio = pygame.time.get_ticks()

        jugador_x = LIMITE_X // 2 - jugador_tamano // 2
        jugador_y = ALTO // 2 - jugador_tamano // 2
        jugador_velocidad_actual = jugador_velocidad_base
        direccion_x = 0
        direccion_y = 0

        # ⚡ Destello empieza cargado
        destello_listo = True
        tiempo_recarga_destello = 0

        powerup_activo = False
        tiempo_fin_powerup = 0
        powerups = []
        ultimo_powerup_tiempo = tiempo_inicio

        enemigos = []
        ultimo_enemigo_tiempo = tiempo_inicio

    inicializar_juego()

    def dibujar_contador(tiempo_actual):
        """Dibuja el contador de tiempo (MM:SS)."""
        tiempo_ms = tiempo_actual - tiempo_inicio
        segundos_totales = tiempo_ms // 1000
        minutos = segundos_totales // 60
        segundos = segundos_totales % 60
        texto = fuente_contador.render(f"Tiempo: {minutos:02d}:{segundos:02d}", True, NEGRO)
        VENTANA.blit(texto, (10, 10))

    def dibujar_barra_destello(tiempo_actual):
        """Barra de carga del destello."""
        barra_ancho = 200
        barra_alto = 20
        barra_x = 10
        barra_y = ALTO - barra_alto - 10
        pygame.draw.rect(VENTANA, NEGRO, (barra_x, barra_y, barra_ancho, barra_alto), 2)

        if destello_listo:
            relleno_ancho = barra_ancho - 2
            color = VERDE
        else:
            tiempo_transcurrido = tiempo_actual - (tiempo_recarga_destello - COOLDOWN_DESTELLO)
            progreso = min(max(tiempo_transcurrido / COOLDOWN_DESTELLO, 0.0), 1.0)
            relleno_ancho = int((barra_ancho - 2) * progreso)
            color = ROJO

        pygame.draw.rect(VENTANA, color, (barra_x + 1, barra_y + 1, relleno_ancho, barra_alto - 2))
        texto = fuente_contador.render("Destello", True, NEGRO)
        VENTANA.blit(texto, (barra_x + barra_ancho + 10, barra_y))

    def dibujar_game_over(tiempo_final):
        """Pantalla de Game Over."""
        tiempo_ms = tiempo_final - tiempo_inicio
        segundos_totales = tiempo_ms // 1000
        minutos = segundos_totales // 60
        segundos = segundos_totales % 60
        tiempo_formateado = f"{minutos:02d}:{segundos:02d}"

        superficie_oscura = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        superficie_oscura.fill((0, 0, 0, 150))
        VENTANA.blit(superficie_oscura, (0, 0))

        texto_go = fuente_game_over.render("¡GAME OVER!", True, BLANCO)
        VENTANA.blit(texto_go, (ANCHO // 2 - texto_go.get_width() // 2, ALTO // 2 - 80))

        texto_tiempo = fuente_contador.render(f"Sobreviviste: {tiempo_formateado}", True, BLANCO)
        VENTANA.blit(texto_tiempo, (ANCHO // 2 - texto_tiempo.get_width() // 2, ALTO // 2))

        texto_reiniciar = fuente_contador.render("Presione R para reiniciar o ESC para salir", True, AMARILLO)
        VENTANA.blit(texto_reiniciar, (ANCHO // 2 - texto_reiniciar.get_width() // 2, ALTO // 2 + 60))

    def crear_enemigo():
        ancho = random.randint(20, 50)
        alto = random.randint(20, 50)
        x = ANCHO
        y = random.randint(0, ALTO - alto)
        velocidad = random.uniform(3, 6)
        return pygame.Rect(x, y, ancho, alto), velocidad

    def crear_powerup():
        powerup_tamano = 20
        x = random.randint(0, LIMITE_X - powerup_tamano)
        y = random.randint(0, ALTO - powerup_tamano)
        return pygame.Rect(x, y, powerup_tamano, powerup_tamano)

    def actualizar_enemigos(tiempo_actual):
        nonlocal ultimo_enemigo_tiempo
        tiempo_transcurrido = (tiempo_actual - tiempo_inicio) / 1000
        velocidad_extra = min(tiempo_transcurrido * 0.5, 10)
        intervalo_creacion = max(intervalo_creacion_base - tiempo_transcurrido * 50, 200)

        for i in range(len(enemigos) - 1, -1, -1):
            rect, velocidad_base = enemigos[i]
            rect.x -= (velocidad_base + velocidad_extra)
            if rect.right < 0:
                enemigos.pop(i)

        if tiempo_actual - ultimo_enemigo_tiempo > intervalo_creacion:
            enemigos.append(crear_enemigo())
            ultimo_enemigo_tiempo = tiempo_actual

    # --- Bucle principal ---
    reloj = pygame.time.Clock()
    juego_activo = True

    while juego_activo:
        tiempo_actual = pygame.time.get_ticks()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                juego_activo = False
                return  # <- volver al menú

            # Reiniciar tras Game Over
            if game_state == ESTADO_GAME_OVER and evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    inicializar_juego()
                elif evento.key == pygame.K_ESCAPE:
                    return  # <- volver al menú

            # Salir al menú en cualquier momento
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return

            # Música ON/OFF
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
                if musica_activa:
                    pygame.mixer.music.stop()
                    musica_activa = False
                else:
                    if os.path.exists(ruta_musica):
                        pygame.mixer.music.load(ruta_musica)
                        pygame.mixer.music.play(-1)
                        musica_activa = True

            # Destello
            if game_state == ESTADO_JUGANDO and evento.type == pygame.KEYDOWN:
                if evento.key == tecla_destello and destello_listo:
                    if SONIDO_DESTELLO:
                        SONIDO_DESTELLO.play()

                    nueva_x = jugador_x + direccion_x * DISTANCIA_DESTELLO
                    nueva_y = jugador_y + direccion_y * DISTANCIA_DESTELLO
                    jugador_x = max(0, min(nueva_x, LIMITE_X - jugador_tamano))
                    jugador_y = max(0, min(nueva_y, ALTO - jugador_tamano))

                    # Inicia recarga
                    destello_listo = False
                    tiempo_recarga_destello = tiempo_actual + COOLDOWN_DESTELLO

        # --- Lógica principal ---
        if game_state == ESTADO_JUGANDO:
            # Recarga del destello
            if not destello_listo and tiempo_actual > tiempo_recarga_destello:
                destello_listo = True

            # Power-ups
            if tiempo_actual - ultimo_powerup_tiempo > intervalo_powerup_base:
                if random.random() < 0.3:
                    powerups.append(crear_powerup())
                ultimo_powerup_tiempo = tiempo_actual

            if powerup_activo:
                jugador_velocidad_actual = jugador_velocidad_base * (1 + VELOCIDAD_AUMENTO)
                if tiempo_actual > tiempo_fin_powerup:
                    powerup_activo = False
            else:
                jugador_velocidad_actual = jugador_velocidad_base

            # Movimiento
            teclas = pygame.key.get_pressed()
            moviendo = False
            if teclas[pygame.K_w]:
                jugador_y -= jugador_velocidad_actual
                direccion_y = -1
                moviendo = True
            if teclas[pygame.K_s]:
                jugador_y += jugador_velocidad_actual
                direccion_y = 1
                moviendo = True
            if teclas[pygame.K_a]:
                jugador_x -= jugador_velocidad_actual
                direccion_x = -1
                moviendo = True
            if teclas[pygame.K_d]:
                jugador_x += jugador_velocidad_actual
                direccion_x = 1
                moviendo = True

            if not moviendo:
                direccion_x = direccion_y = 0

            jugador_x = max(0, min(jugador_x, LIMITE_X - jugador_tamano))
            jugador_y = max(0, min(jugador_y, ALTO - jugador_tamano))

            jugador_rect = pygame.Rect(jugador_x, jugador_y, jugador_tamano, jugador_tamano)

            actualizar_enemigos(tiempo_actual)

            # Colisiones
            for rect_enemigo, _ in enemigos:
                if jugador_rect.colliderect(rect_enemigo):
                    game_state = ESTADO_GAME_OVER
                    tiempo_final_game_over = tiempo_actual
                    break

            for i in range(len(powerups) - 1, -1, -1):
                rect_powerup = powerups[i]
                if jugador_rect.colliderect(rect_powerup):
                    powerups.pop(i)
                    powerup_activo = True
                    tiempo_fin_powerup = tiempo_actual + DURACION_AUMENTO

        # --- Dibujo ---
        VENTANA.fill(BLANCO)
        pygame.draw.line(VENTANA, AMARILLO, (LIMITE_X, 0), (LIMITE_X, ALTO), GROSOR_LINEA)

        for rect_powerup in powerups:
            pygame.draw.rect(VENTANA, MORADO, rect_powerup)
        for rect_enemigo, _ in enemigos:
            pygame.draw.rect(VENTANA, ROJO, rect_enemigo)

        jugador_rect = pygame.Rect(jugador_x, jugador_y, jugador_tamano, jugador_tamano)
        pygame.draw.rect(VENTANA, AZUL, jugador_rect)

        tiempo_mostrar = tiempo_actual if game_state == ESTADO_JUGANDO else tiempo_final_game_over
        dibujar_contador(tiempo_mostrar)
        dibujar_barra_destello(tiempo_actual)

        if game_state == ESTADO_GAME_OVER:
            dibujar_game_over(tiempo_final_game_over)

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()

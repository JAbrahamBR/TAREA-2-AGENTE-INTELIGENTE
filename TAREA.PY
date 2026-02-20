import pygame
import random
import math
import sys

# Configuración de pantalla
WIDTH, HEIGHT = 900, 750
CANTIDAD_COMIDA = 12
FPS = 60

# Colores estables
BLANCO = (240, 240, 240)
VERDE = (46, 204, 113)
ROJO = (231, 76, 60)
AZUL = (52, 152, 219)
AMARILLO = (241, 196, 15)
NEGRO = (44, 62, 80)

class Agente:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = (HEIGHT - 100) // 2
        self.radio = 15
        self.velocidad = 3.5
        self.energia = 100
        self.puntos = 0
        self.estado = "BUSCANDO"

    def actuar(self, lista_comida, enemigo_x, enemigo_y):
        dist_enemigo = math.hypot(enemigo_x - self.x, enemigo_y - self.y)
        if dist_enemigo < 180:
            self.estado = "HUYENDO"
            self.huir(enemigo_x, enemigo_y)
        else:
            self.estado = "BUSCANDO"
            self.buscar_comida(lista_comida)

    def huir(self, ex, ey):
        angulo = math.atan2(ey - self.y, ex - self.x)
        self.x -= math.cos(angulo) * (self.velocidad * 1.2)
        self.y -= math.sin(angulo) * (self.velocidad * 1.2)
        self.energia -= 0.15

    def buscar_comida(self, lista_comida):
        if not lista_comida: return
        cercana = min(lista_comida, key=lambda c: math.hypot(c[0]-self.x, c[1]-self.y))
        angulo = math.atan2(cercana[1] - self.y, cercana[0] - self.x)
        self.x += math.cos(angulo) * self.velocidad
        self.y += math.sin(angulo) * self.velocidad
        self.energia -= 0.05

    def dibujar(self, pantalla):
        color = AMARILLO if self.estado == "HUYENDO" else AZUL
        if self.energia < 25: color = (100, 100, 100)
        pygame.draw.circle(pantalla, color, (int(self.x), int(self.y)), self.radio)

class Depredador:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT - 150)
        self.velocidad = 2.2

    def mover_al_azar(self):
        self.x += random.uniform(-self.velocidad, self.velocidad)
        self.y += random.uniform(-self.velocidad, self.velocidad)
        self.x = max(20, min(WIDTH-20, self.x))
        self.y = max(20, min(HEIGHT - 120, self.y))

def dibujar_boton(pantalla, texto, x, y, ancho, alto, color_base, fuente):
    mouse = pygame.mouse.get_pos()
    clic = pygame.mouse.get_pressed()
    
    # Lógica de color de botón (Evitando el error de "invalid color")
    color_final = color_base
    if x < mouse[0] < x+ancho and y < mouse[1] < y+alto:
        # Hacemos el color un poquito más oscuro para el hover
        color_final = (max(0, color_base[0]-30), max(0, color_base[1]-30), max(0, color_base[2]-30))
        if clic[0]: # Si se hace clic
            return True
    
    pygame.draw.rect(pantalla, color_final, (x, y, ancho, alto), border_radius=12)
    txt = fuente.render(texto, True, (255, 255, 255))
    pantalla.blit(txt, (x + (ancho//2 - txt.get_width()//2), y + (alto//2 - txt.get_height()//2)))
    return False

def simular():
    pygame.init()
    pantalla = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Agente Inteligente con Interfaz")
    reloj = pygame.time.Clock()
    fuente = pygame.font.SysFont("Segoe UI", 22, bold=True)
    fuente_ui = pygame.font.SysFont("Segoe UI", 18)

    agente = Agente()
    enemigo = Depredador()
    comidas = [[random.randint(50, WIDTH-50), random.randint(50, HEIGHT-150)] for _ in range(CANTIDAD_COMIDA)]
    
    pausado = False
    running = True

    while running:
        pantalla.fill(BLANCO)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if not pausado:
            agente.actuar(comidas, enemigo.x, enemigo.y)
            enemigo.mover_al_azar()

            for c in comidas[:]:
                if math.hypot(agente.x - c[0], agente.y - c[1]) < 22:
                    comidas.remove(c)
                    comidas.append([random.randint(50, WIDTH-50), random.randint(50, HEIGHT-150)])
                    agente.energia = min(100, agente.energia + 20)
                    agente.puntos += 1

            agente.x = max(10, min(WIDTH-10, agente.x))
            agente.y = max(10, min(HEIGHT-110, agente.y))

            if agente.energia <= 0:
                print(f"Simulación terminada. Puntos: {agente.puntos}")
                running = False

        # --- DIBUJAR TODO ---
        pygame.draw.rect(pantalla, (220, 220, 220), (0, HEIGHT-100, WIDTH, 100)) # Panel inferior
        pygame.draw.line(pantalla, NEGRO, (0, HEIGHT-100), (WIDTH, HEIGHT-100), 2)
        
        for c in comidas:
            pygame.draw.circle(pantalla, VERDE, (c[0], c[1]), 8)
        
        pygame.draw.circle(pantalla, ROJO, (int(enemigo.x), int(enemigo.y)), 25)
        agente.dibujar(pantalla)

        # UI de Texto
        txt_info = fuente.render(f"IA: {agente.estado} | Energía: {int(agente.energia)}% | Comida: {agente.puntos}", True, NEGRO)
        pantalla.blit(txt_info, (20, 25))

        # BOTONES
        btn_pausa_txt = "REANUDAR" if pausado else "PAUSAR"
        if dibujar_boton(pantalla, btn_pausa_txt, 300, HEIGHT-70, 140, 45, AZUL, fuente):
            pausado = not pausado
            pygame.time.delay(150) 
            
        if dibujar_boton(pantalla, "CERRAR", 460, HEIGHT-70, 140, 45, ROJO, fuente):
            running = False

        pygame.display.flip()
        reloj.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    simular()
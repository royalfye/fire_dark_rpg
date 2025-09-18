# src/world/level.py
import pygame
import os
from ..settings import SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE

class Level:
    def __init__(self):
        self.tiles = {}
        self.colliders = []
        self.background = None  # Surface com o mapa desenhado

        self._load_tiles()
        self._build_map()

    def _load_tiles(self):
        base_path = "assets/images/tiles"
        def load(name):
            return pygame.image.load(os.path.join(base_path, name))

        # Carrega os três tiles gerados
        self.tiles["."] = load("floor_tile.png")    # piso normal
        self.tiles["b"] = load("burned_tile.png")   # piso queimado
        self.tiles["#"] = load("metal_tile.png")    # parede/obstáculo

    def _build_map(self):
        # Define um mapa 25x18 (800x600 com tiles 32x32)
        # . = piso, b = piso queimado, # = parede
        cols = SCREEN_WIDTH // TILE_SIZE
        rows = SCREEN_HEIGHT // TILE_SIZE

        # Começa tudo como queimado (b)
        layout = [["b" for _ in range(cols)] for _ in range(rows)]

        # Faixa central com piso normal
        for y in range(5, rows - 5):
            for x in range(3, cols - 3):
                layout[y][x] = "."

        # Moldura de metal como paredes
        for x in range(cols):
            layout[0][x] = "#"
            layout[rows - 1][x] = "#"
        for y in range(rows):
            layout[y][0] = "#"
            layout[y][cols - 1] = "#"

        # Alguns obstáculos internos (#)
        for x in range(6, 10):
            layout[7][x] = "#"
        for y in range(9, 13):
            layout[y][12] = "#"
        for x in range(15, 20):
            layout[11][x] = "#"

        self.layout = layout

        # Pré-renderiza o fundo e cria colisores
        self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.colliders = []

        for y in range(rows):
            for x in range(cols):
                tile_id = layout[y][x]
                tile_img = self.tiles.get(tile_id, self.tiles["."])
                px = x * TILE_SIZE
                py = y * TILE_SIZE
                self.background.blit(tile_img, (px, py))
                if tile_id == "#":
                    self.colliders.append(pygame.Rect(px, py, TILE_SIZE, TILE_SIZE))

    def draw(self, surface):
        surface.blit(self.background, (0, 0))

    def check_collision(self, rect):
        """Verifica se o retângulo 'rect' colide com alguma parede do mapa. Retorna True se houver colisão, False caso contrário."""
        for collider in self.colliders:
            if rect.colliderect(collider):
                return True
        return False
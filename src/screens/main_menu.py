# screens/main_menu.py
import pygame
import random
from ..settings import *
from .. import game_states

class MainMenu:
    def __init__(self, screen):
        self.screen = screen

        # Tentar carregar fonte personalizada, senão usar padrão
        try:
            self.font_large = pygame.font.Font("assets/fonts/pixel_font.ttf", 48)
            self.font_medium = pygame.font.Font("assets/fonts/pixel_font.ttf", 24)
        except:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 24)

        self.load_assets()

        self.buttons = {
            "New Game": pygame.Rect(250, 350, 300, 60),
            "Load Game": pygame.Rect(250, 430, 300, 60)
        }

        self.particles = []
        self.embers = []
        self.title_glow = 0
        self.title_direction = 1

    def load_assets(self):
        self.assets = {}
        try:
            self.assets['fire_icon'] = pygame.image.load("assets/images/ui/fire_icon.png")
            self.assets['water_icon'] = pygame.image.load("assets/images/ui/water_icon.png")
            self.assets['firefighter'] = pygame.image.load("assets/images/sprites/firefighter.png")
            self.assets['firefighter'] = pygame.transform.scale(self.assets['firefighter'], (96, 96))
        except pygame.error as e:
            print(f"Aviso: Não foi possível carregar alguns assets: {e}")
            print("Execute 'python tools/generate_assets.py' primeiro!")
            self.assets = {}

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            for text, rect in self.buttons.items():
                if rect.collidepoint(mouse_pos):
                    if text == "New Game":
                        return game_states.GAME
                    elif text == "Load Game":
                        print("Load Game clicked (placeholder)")
        return None

    def update(self):
        self.title_glow += self.title_direction * 2
        if self.title_glow >= 50:
            self.title_direction = -1
        elif self.title_glow <= 0:
            self.title_direction = 1

        if random.random() < 0.3:
            x = random.randint(0, SCREEN_WIDTH)
            size = random.randint(1, 3)
            speed = random.uniform(1, 3)
            self.particles.append([x, 0, size, speed])

        if random.random() < 0.05:
            x = random.randint(0, SCREEN_WIDTH)
            self.embers.append([x, SCREEN_HEIGHT, random.uniform(0.5, 1.5)])

        for p in self.particles:
            p[1] += p[3]
        self.particles = [p for p in self.particles if p[1] < SCREEN_HEIGHT]

        for e in self.embers:
            e[1] -= e[2]
        self.embers = [e for e in self.embers if e[1] > -10]

    def draw(self):
        # Fundo gradiente escuro
        for y in range(SCREEN_HEIGHT):
            color_intensity = int(10 + (y / SCREEN_HEIGHT) * 20)
            color = (color_intensity, color_intensity//2, color_intensity//3)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))

        # Cinzas
        for p in self.particles:
            gray_intensity = random.randint(40, 80)
            color = (gray_intensity, gray_intensity, gray_intensity)
            pygame.draw.circle(self.screen, color, (int(p[0]), int(p[1])), p[2])

        # Brasas
        for e in self.embers:
            colors = [(255, 100, 0), (255, 150, 50), (200, 80, 20)]
            color = random.choice(colors)
            pygame.draw.circle(self.screen, color, (int(e[0]), int(e[1])), 2)

        # Sprite bombeiro
        if 'firefighter' in self.assets:
            firefighter_rect = self.assets['firefighter'].get_rect()
            firefighter_rect.centerx = SCREEN_WIDTH // 2
            firefighter_rect.y = 150
            self.screen.blit(self.assets['firefighter'], firefighter_rect)

        # Título
        title_color = (200 + int(self.title_glow), 30, 30)
        title_surface = self.font_large.render("FIRE DARK RPG", True, title_color)
        title_rect = title_surface.get_rect()
        title_rect.centerx = SCREEN_WIDTH // 2
        title_rect.y = 50
        self.screen.blit(title_surface, title_rect)

        # Subtítulo
        subtitle = self.font_medium.render("Rescue & Survive", True, (150, 150, 150))
        subtitle_rect = subtitle.get_rect()
        subtitle_rect.centerx = SCREEN_WIDTH // 2
        subtitle_rect.y = 100
        self.screen.blit(subtitle, subtitle_rect)

        # Botões
        mouse_pos = pygame.mouse.get_pos()
        for text, rect in self.buttons.items():
            is_hovered = rect.collidepoint(mouse_pos)
            button_color = (80, 20, 20) if is_hovered else (50, 50, 50)
            border_color = (200, 30, 30) if is_hovered else (100, 100, 100)

            pygame.draw.rect(self.screen, button_color, rect)
            pygame.draw.rect(self.screen, border_color, rect, 3)

            icon_x = rect.x + 20
            icon_y = rect.centery - 16
            if text == "New Game" and 'fire_icon' in self.assets:
                self.screen.blit(self.assets['fire_icon'], (icon_x, icon_y))
            elif text == "Load Game" and 'water_icon' in self.assets:
                self.screen.blit(self.assets['water_icon'], (icon_x, icon_y))

            label = self.font_medium.render(text, True, WHITE)
            label_x = rect.x + 70
            label_y = rect.centery - label.get_height() // 2
            self.screen.blit(label, (label_x, label_y))
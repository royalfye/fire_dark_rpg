# src/entities/character.py
import pygame
from ..settings import SCREEN_WIDTH, SCREEN_HEIGHT

class Character:
    def __init__(self, x, y, hp, damage, atk_speed, move_speed):
        self.max_hp = hp
        self.hp = hp
        self.damage = damage
        self.atk_speed = atk_speed          # ms de cooldown ou ataques por segundo
        self.move_speed = move_speed

        self.alive = True
        self.last_attack_time = 0

        # placeholder para sprite/rect (quem herda cuida de definir sprite)
        self.sprite = pygame.Surface((32, 32))
        self.sprite.fill((255, 0, 0))
        self.rect = self.sprite.get_rect(topleft=(x, y))

    def take_damage(self, amount):
        if not self.alive:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def attack(self, target):
        """Tenta atacar outro Character se cooldown permitir"""
        now = pygame.time.get_ticks()
        if now - self.last_attack_time >= self.atk_speed:
            self.last_attack_time = now
            target.take_damage(self.damage)

    def is_alive(self):
        return self.alive

    def draw_hp_bar(self, surface):
        """Desenha barra de vida simples acima da cabeça"""
        if self.max_hp <= 0:
            return
        bar_width = self.rect.width
        bar_height = 5
        fill = int(bar_width * (self.hp / self.max_hp))
        bg_rect = pygame.Rect(self.rect.x, self.rect.y - 8, bar_width, bar_height)
        fg_rect = pygame.Rect(self.rect.x, self.rect.y - 8, fill, bar_height)
        pygame.draw.rect(surface, (60, 0, 0), bg_rect)
        pygame.draw.rect(surface, (200, 50, 50), fg_rect)
# src/screens/game_screen.py
import pygame
from ..settings import *
from ..entities.player import Player
from .. import game_states
from ..world.level import Level
from ..entities.enemy import EnemyManager
import random

class GameScreen:
    def __init__(self, screen):
        self.screen = screen
        self.level = Level()
        self.player = Player(100, 100)
        
        # Gerenciador de inimigos
        self.enemy_manager = EnemyManager()
        
        # Spawnar alguns ratos iniciais
        self.enemy_manager.spawn_rat(200, 150)
        self.enemy_manager.spawn_rat(300, 220)
        self.enemy_manager.spawn_rat(400, 180)
        
        # Clock para delta time
        self.clock = pygame.time.Clock()

    def handle_event(self, event):
        # Player ainda controla ataques (SPACE)
        self.player.handle_event(event)
        
        # Tecla R para spawnar rato (teste)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            spawn_x = self.player.x + random.randint(-100, 100)
            spawn_y = self.player.y + random.randint(-100, 100)
            self.enemy_manager.spawn_rat(spawn_x, spawn_y)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return game_states.MENU
        return None

    def update(self):
        dt = self.clock.tick(60)  # limita FPS e retorna dt em ms
        
        # Atualizar player (assumindo que já aceita enemies como parâmetro)
        enemies_list = self.enemy_manager.enemies
        self.player.update(self.level.colliders, enemies_list)
        
        # Atualizar inimigos
        player_pos = (self.player.x, self.player.y)
        self.enemy_manager.update(dt, player_pos, self.level)
        
        # Verificar ataques do player nos inimigos
        if getattr(self.player, 'is_attacking', False) and getattr(self.player, 'attack_hitbox', None):
            hit_enemies = self.enemy_manager.get_enemies_in_rect(self.player.attack_hitbox)
            for enemy in hit_enemies:
                damage = getattr(self.player, 'damage', 25)
                enemy.take_damage(damage)

    def draw(self):
        self.level.draw(self.screen)
        self.player.draw(self.screen)
        self.enemy_manager.draw(self.screen)
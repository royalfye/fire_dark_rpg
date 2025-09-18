# Código corrigido com detecção de colisão para os ratos

# entities/enemy.py
import pygame
import random
import math

class Enemy:
    """Classe base para todos os inimigos"""
    def __init__(self, x, y, hp=50, damage=10, speed=1.0):
        self.x = x
        self.y = y
        self.max_hp = hp
        self.hp = hp
        self.damage = damage
        self.speed = speed
        self.direction = "down"
        self.alive = True
        
        # Animação
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 200  # ms entre frames
        
        # Movimento
        self.move_timer = 0
        self.move_interval = random.randint(1000, 3000)  # muda direção a cada 1-3s
        
    def update(self, dt, player_pos=None, level=None):
        """Atualiza o inimigo"""
        if not self.alive:
            return
            
        # Atualizar animação
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 3
        
        # Atualizar movimento
        self.move_timer += dt
        if self.move_timer >= self.move_interval:
            self.move_timer = 0
            self.move_interval = random.randint(1000, 3000)
            self._change_direction()
        
        # Mover com verificação de colisão
        self._move_with_collision(dt, level)
        
    def _change_direction(self):
        """Muda direção aleatoriamente"""
        directions = ["up", "down", "left", "right"]
        self.direction = random.choice(directions)
        
    def _move(self, dt):
        """Move o inimigo baseado na direção (sem verificação de colisão)"""
        move_distance = self.speed * dt / 16  # Normalizar movimento
        
        if self.direction == "up":
            self.y -= move_distance
        elif self.direction == "down":
            self.y += move_distance
        elif self.direction == "left":
            self.x -= move_distance
        elif self.direction == "right":
            self.x += move_distance
    
    def _move_with_collision(self, dt, level):
        """Move o inimigo com verificação de colisão"""
        if level is None:
            # Se não há level, move sem verificação
            self._move(dt)
            return
            
        move_distance = self.speed * dt / 16
        old_x, old_y = self.x, self.y
        
        # Tentar mover na direção atual
        if self.direction == "up":
            new_y = self.y - move_distance
            test_rect = pygame.Rect(self.x, new_y, 32, 32)
            if not level.check_collision(test_rect):
                self.y = new_y
            else:
                self._change_direction()  # Muda direção se colidir
        elif self.direction == "down":
            new_y = self.y + move_distance
            test_rect = pygame.Rect(self.x, new_y, 32, 32)
            if not level.check_collision(test_rect):
                self.y = new_y
            else:
                self._change_direction()
        elif self.direction == "left":
            new_x = self.x - move_distance
            test_rect = pygame.Rect(new_x, self.y, 32, 32)
            if not level.check_collision(test_rect):
                self.x = new_x
            else:
                self._change_direction()
        elif self.direction == "right":
            new_x = self.x + move_distance
            test_rect = pygame.Rect(new_x, self.y, 32, 32)
            if not level.check_collision(test_rect):
                self.x = new_x
            else:
                self._change_direction()
    
    def take_damage(self, damage):
        """Recebe dano"""
        self.hp -= damage
        if self.hp <= 0:
            self.alive = False
            
    def get_rect(self):
        """Retorna retângulo para colisão"""
        return pygame.Rect(self.x, self.y, 32, 32)
    
    def get_block_rect(self):
        """Retorna retângulo menor para bloqueio de movimento"""
        size = 18
        offset = (32 - size) // 2  # centralizar
        return pygame.Rect(self.x + offset, self.y + offset, size, size)
        
    def draw(self, screen, camera_x=0, camera_y=0):
        """Desenha o inimigo (implementar nas subclasses)"""
        pass


class RatEnemy(Enemy):
    """Inimigo Rato"""
    def __init__(self, x, y):
        super().__init__(x, y, hp=30, damage=5, speed=0.8)
        
        # Carregar spritesheet
        try:
            self.spritesheet = pygame.image.load("assets/images/sprites/rat_sheet.png").convert_alpha()
            self.sprite_width = 32
            self.sprite_height = 32
            self.sprites_loaded = True
        except pygame.error:
            print("Aviso: Sprite do rato não encontrado, usando placeholder")
            self.sprites_loaded = False
            
        # Mapeamento de direções para linhas do spritesheet
        self.direction_map = {
            "down": 0,
            "right": 1, 
            "up": 2,
            "left": 3
        }

    def update(self, dt, player_pos=None, level=None):
        """Atualiza o rato - persegue o player ou patrulha"""
        if not self.alive:
            return

        # Animação (sempre roda)
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 3

        # Comportamento: perseguir player ou patrulhar
        chased = False
        if player_pos is not None:
            px, py = player_pos
            dx = px - self.x
            dy = py - self.y
            dist = math.hypot(dx, dy)

            AGGRO_RADIUS = 200  # só persegue se estiver perto
            ATTACK_RANGE = 35   # distância mínima para parar e atacar
            
            if dist > 5 and dist <= AGGRO_RADIUS:  # dist > 5 evita tremulação
                chased = True
                if dist > ATTACK_RANGE:
                    # Longe o suficiente, continua perseguindo
                    self._chase_player_with_collision(dx, dy, dist, dt, level)
                else:
                    # Muito perto, para de se mover (fica na distância de ataque)
                    # Atualiza apenas a direção do sprite para olhar pro player
                    if abs(dx) > abs(dy):
                        self.direction = "right" if dx > 0 else "left"
                    else:
                        self.direction = "down" if dy > 0 else "up"

        # Se não está perseguindo, faz patrulha aleatória
        if not chased:
            self.move_timer += dt
            if self.move_timer >= self.move_interval:
                self.move_timer = 0
                self.move_interval = random.randint(1000, 3000)
                self._change_direction()
            self._move_with_collision(dt, level)
    
    def _chase_player_with_collision(self, dx, dy, dist, dt, level):
        """Persegue o player com verificação de colisão"""
        # Normalizar direção
        nx = dx / dist
        ny = dy / dist
        move_distance = self.speed * dt / 16
        
        # Calcular nova posição
        new_x = self.x + nx * move_distance
        new_y = self.y + ny * move_distance
        
        # Verificar colisão na nova posição
        if level is not None:
            test_rect = pygame.Rect(new_x, new_y, 32, 32)
            if not level.check_collision(test_rect):
                # Sem colisão, pode mover
                self.x = new_x
                self.y = new_y
            else:
                # Com colisão, tentar mover apenas em um eixo
                # Primeiro tenta mover só no X
                test_rect_x = pygame.Rect(new_x, self.y, 32, 32)
                if not level.check_collision(test_rect_x):
                    self.x = new_x
                else:
                    # Se não pode mover no X, tenta só no Y
                    test_rect_y = pygame.Rect(self.x, new_y, 32, 32)
                    if not level.check_collision(test_rect_y):
                        self.y = new_y
                    # Se não pode mover em nenhum eixo, fica parado
        else:
            # Se não há level, move sem verificação
            self.x = new_x
            self.y = new_y

        # Atualizar direção do sprite
        if abs(dx) > abs(dy):
            self.direction = "right" if dx > 0 else "left"
        else:
            self.direction = "down" if dy > 0 else "up"
        
    def get_current_sprite(self):
        """Retorna o sprite atual baseado na direção e frame de animação"""
        if not self.sprites_loaded:
            return None
            
        row = self.direction_map.get(self.direction, 0)
        col = self.animation_frame
        
        x = col * self.sprite_width
        y = row * self.sprite_height
        
        sprite_rect = pygame.Rect(x, y, self.sprite_width, self.sprite_height)
        sprite = self.spritesheet.subsurface(sprite_rect)
        
        return sprite
        
    def draw(self, screen, camera_x=0, camera_y=0):
        """Desenha o rato na tela"""
        if not self.alive:
            return
            
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if self.sprites_loaded:
            sprite = self.get_current_sprite()
            if sprite:
                screen.blit(sprite, (screen_x, screen_y))
        else:
            # Placeholder se não tiver sprite
            pygame.draw.rect(screen, (100, 100, 100), (screen_x, screen_y, 32, 32))
            pygame.draw.rect(screen, (150, 50, 50), (screen_x + 4, screen_y + 4, 24, 24))
            
        # Barra de HP (opcional)
        if self.hp < self.max_hp:
            bar_width = 30
            bar_height = 4
            bar_x = screen_x + 1
            bar_y = screen_y - 8
            
            # Fundo da barra (vermelho)
            pygame.draw.rect(screen, (200, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            # HP atual (verde)
            hp_width = int((self.hp / self.max_hp) * bar_width)
            pygame.draw.rect(screen, (50, 200, 50), (bar_x, bar_y, hp_width, bar_height))

class EnemyManager:
    """Gerencia todos os inimigos"""
    def __init__(self):
        self.enemies = []
        
    def add_enemy(self, enemy):
        """Adiciona um inimigo"""
        self.enemies.append(enemy)
        
    def spawn_rat(self, x, y):
        """Spawna um rato em uma posição"""
        rat = RatEnemy(x, y)
        self.add_enemy(rat)
        return rat
        
    def update(self, dt, player_pos=None, level=None):
        """Atualiza todos os inimigos"""
        # Remove inimigos mortos
        self.enemies = [enemy for enemy in self.enemies if enemy.alive]
        
        # Atualiza inimigos vivos
        for enemy in self.enemies:
            enemy.update(dt, player_pos, level)
            
    def draw(self, screen, camera_x=0, camera_y=0):
        """Desenha todos os inimigos"""
        for enemy in self.enemies:
            enemy.draw(screen, camera_x, camera_y)
            
    def get_enemies_in_rect(self, rect):
        """Retorna inimigos que colidem com um retângulo"""
        colliding = []
        for enemy in self.enemies:
            if enemy.alive and enemy.get_rect().colliderect(rect):
                colliding.append(enemy)
        return colliding
        
    def clear_all(self):
        """Remove todos os inimigos"""
        self.enemies.clear()
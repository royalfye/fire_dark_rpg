# src/entities/player.py
import pygame
from ..settings import SCREEN_WIDTH, SCREEN_HEIGHT
from .character import Character   # <-- NOVO: usar classe base

DIRECTIONS = ["down", "right", "up", "left"]

class Player(Character):   # <-- NOVO: herda de Character
    def __init__(self, x, y):
        # Inicializa super com os atributos básicos de combate
        super().__init__(x, y, hp=100, damage=20, atk_speed=400, move_speed=3)  # <-- NOVO

        # Spritesheets
        self.move_frames = self._load_sheet(
            "assets/images/sprites/firefighter_sheet.png",
            cols=3, rows=4, frame_w=32, frame_h=32,
            fallback_color=(200, 30, 30)
        )
        self.attack_frames = self._load_sheet(
            "assets/images/sprites/firefighter_attack_sheet.png",
            cols=3, rows=4, frame_w=32, frame_h=32,
            fallback_color=(220, 220, 220)
        )

        # Estado e animação
        self.direction = "down"
        self.anim_index = 0
        self.last_update = 0
        self.anim_delay_ms = 120

        self.attacking = False
        self.attack_index = 0
        self.attack_start_time = 0   # <-- NOVO: controle pelo Character

        self.speed = self.move_speed  # herdado do Character

        # Inicializa sprite/rect
        self.sprite = self.get_current_frame()
        self.rect = self.sprite.get_rect(topleft=(x, y))
    
    # ======================
    # PROPRIEDADES DE POSIÇÃO
    # ======================
    @property
    def x(self):
        return self.rect.x
    
    @property
    def y(self):
        return self.rect.y
    
    @property
    def is_attacking(self):
        return self.attacking
    
    @property
    def attack_hitbox(self):
        if self.attacking and 1 <= self.attack_index < len(self.attack_frames[self.direction]) - 1:
            return self.get_attack_rect()
        return None

    # ======================
    # NOVO: HITBOX DE ATAQUE
    # ======================
    def get_attack_rect(self):
        size = 28
        offset = 20
        if self.direction == "up":
            return pygame.Rect(self.rect.centerx - size//2, self.rect.top - offset, size, offset)
        elif self.direction == "down":
            return pygame.Rect(self.rect.centerx - size//2, self.rect.bottom, size, offset)
        elif self.direction == "left":
            return pygame.Rect(self.rect.left - offset, self.rect.centery - size//2, offset, size)
        elif self.direction == "right":
            return pygame.Rect(self.rect.right, self.rect.centery - size//2, offset, size)

    def _load_sheet(self, path, cols, rows, frame_w, frame_h, fallback_color=(255, 0, 255)):
        frames = {d: [] for d in DIRECTIONS}
        try:
            sheet = pygame.image.load(path).convert_alpha()
            for r, dir_name in enumerate(DIRECTIONS):
                for c in range(cols):
                    rect = pygame.Rect(c * frame_w, r * frame_h, frame_w, frame_h)
                    frame = sheet.subsurface(rect).copy()
                    frames[dir_name].append(frame)
        except Exception:
            surf = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
            surf.fill(fallback_color)
            for dir_name in DIRECTIONS:
                frames[dir_name] = [surf.copy() for _ in range(cols)]
        return frames

    def get_current_frame(self):
        if self.attacking:
            return self.attack_frames[self.direction][self.attack_index]
        return self.move_frames[self.direction][int(self.anim_index)]

    def handle_input(self):
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= self.speed
            self.direction = "up"
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += self.speed
            self.direction = "down"
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed
            self.direction = "left"
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed
            self.direction = "right"
        return dx, dy

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            now = pygame.time.get_ticks()
            if not self.attacking and now - self.attack_start_time > self.atk_speed:   # <-- ALTERADO, usa atk_speed
                self.attacking = True
                self.attack_index = 0
                self.attack_start_time = now

    def animate_attack(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.anim_delay_ms:
            self.last_update = now
            self.attack_index += 1
            if self.attack_index >= len(self.attack_frames[self.direction]):
                self.attacking = False
                self.attack_index = 0

    def animate_move(self, moving):
        now = pygame.time.get_ticks()
        if moving:
            if now - self.last_update > self.anim_delay_ms:
                self.last_update = now
                self.anim_index = (self.anim_index + 1) % 3
        else:
            self.anim_index = 0

    def move_and_collide(self, dx, dy, colliders, enemies):
        # Guardar posição inicial
        start_x, start_y = self.rect.x, self.rect.y

        # Movimento eixo X
        if dx != 0:
            self.rect.x += dx

            # Corrige contra paredes
            for c in colliders:
                if self.rect.colliderect(c):
                    if dx > 0:
                        self.rect.right = c.left
                    else:
                        self.rect.left = c.right

            # Se encostar em inimigo → volta posição inicial do X
            for enemy in enemies:
                if getattr(enemy, "alive", True) and self.rect.colliderect(enemy.get_block_rect()):
                    self.rect.x = start_x
                    break

        # Movimento eixo Y
        if dy != 0:
            self.rect.y += dy

            # Corrige contra paredes
            for c in colliders:
                if self.rect.colliderect(c):
                    if dy > 0:
                        self.rect.bottom = c.top
                    else:
                        self.rect.top = c.bottom

            # Se encostar em inimigo → volta posição inicial do Y
            for enemy in enemies:
                if getattr(enemy, "alive", True) and self.rect.colliderect(enemy.get_block_rect()):
                    self.rect.y = start_y
                    break

        # Nunca sai da tela
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

    # ======================
    # UPDATE ALTERADO
    # ======================
    def update(self, colliders, enemies):   # <-- agora recebe enemies
        if not self.attacking:
            dx, dy = self.handle_input()
            self.move_and_collide(dx, dy, colliders, enemies)
            moving = (dx != 0 or dy != 0)
            self.animate_move(moving)
        else:
            self.animate_attack()

            # CHECA HITBOX NO MEIO DO ATAQUE
            if 1 <= self.attack_index < len(self.attack_frames[self.direction]) - 1:
                atk_rect = self.get_attack_rect()
                for enemy in enemies:
                    if hasattr(enemy, 'alive') and enemy.alive and atk_rect.colliderect(enemy.get_rect()):
                        enemy.take_damage(self.damage)  # usa o método do enemy

        self.sprite = self.get_current_frame()

    def draw(self, surface):
        surface.blit(self.sprite, self.rect)
        self.draw_hp_bar(surface)   # <-- NOVO: barra de vida"
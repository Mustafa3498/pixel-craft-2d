# player.py
import pygame
from settings import *

class Player:
    def __init__(self, x: float, y: float):
        self.width = 24
        self.height = 56
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # Physics
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.is_sprinting = False
        
        # Stats
        self.health = 20
        self.hunger = 20
        
        # New: Inventory Dict {item_id_or_block_id: quantity}
        self.inventory = {
            1: 10, # 10 Grass blocks starting
            2: 5,  # 5 Dirt blocks starting
            7: 5,  # 5 Wood Logs to start crafting!
            10: 0,
            11: 0,
            12: 0
        }
        
        # Hotbar selection (Index in hotbar)
        self.hotbar = [1, 2, 7, 12, 0] # 0 means empty or no block selected
        self.active_slot_idx = 0
        
    def get_selected_item(self):
        return self.hotbar[self.active_slot_idx]

    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.vx = 0
        
        self.is_sprinting = keys[pygame.K_LSHIFT]
        current_speed = PLAYER_SPEED * SPRINT_MULTIPLIER if self.is_sprinting else PLAYER_SPEED
        
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vx = -current_speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vx = current_speed
            
        if (keys[pygame.K_SPACE] or keys[pygame.K_w]) and self.on_ground:
            self.vy = JUMP_FORCE
            self.on_ground = False

    def apply_gravity(self):
        self.vy += GRAVITY
        if self.vy > 12:
            self.vy = 12

    def update(self, world):
        self.handle_input()
        self.apply_gravity()
        
        self.rect.x += int(self.vx)
        self.check_collisions(world, direction='x')
        
        self.rect.y += int(self.vy)
        self.check_collisions(world, direction='y')

    def check_collisions(self, world, direction: str):
        start_x = (self.rect.left) // TILE_SIZE - 1
        end_x = (self.rect.right) // TILE_SIZE + 1
        start_y = (self.rect.top) // TILE_SIZE - 1
        end_y = (self.rect.bottom) // TILE_SIZE + 1
        
        for tile_y in range(int(start_y), int(end_y) + 1):
            for tile_x in range(int(start_x), int(end_x) + 1):
                block_id = world.get_block(tile_x, tile_y)
                if block_id in BLOCK_TYPES and BLOCK_TYPES[block_id]["collidable"]:
                    block_rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    
                    if self.rect.colliderect(block_rect):
                        if direction == 'x':
                            if self.vx > 0:
                                self.rect.right = block_rect.left
                            elif self.vx < 0:
                                self.rect.left = block_rect.right
                        elif direction == 'y':
                            if self.vy > 0:
                                self.rect.bottom = block_rect.top
                                self.vy = 0
                                self.on_ground = True
                            elif self.vy < 0:
                                self.rect.top = block_rect.bottom
                                self.vy = 0

    def draw(self, screen: pygame.Surface, camera_x: int, camera_y: int):
        render_rect = pygame.Rect(self.rect.x - camera_x, self.rect.y - camera_y, self.width, self.height)
        pygame.draw.rect(screen, (220, 180, 150), render_rect) # Base body
        
        # Head direction eye details
        eye_dir = 5 if self.vx >= 0 else -5
        eye_rect = pygame.Rect(render_rect.centerx + eye_dir - 2, render_rect.y + 10, 4, 4)
        pygame.draw.rect(screen, (0, 0, 0), eye_rect)
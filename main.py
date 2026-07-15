# main.py
import pygame
import sys
from settings import *
from player import Player
from world import World

class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init() # Fixed: Font engine explicitly initialized here!
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Mustafa's Advanced Crafting Engine")
        self.clock = pygame.time.Clock()
        
        self.world = World()
        self.player = Player(100, 100)
        
        self.camera_x = 0
        self.camera_y = 0
        
        # Mining States
        self.mining_block_pos = None # Currently mining block coordinate (gx, gy)
        self.mining_progress = 0.0   # Current progress in seconds
        
        # Menu States
        self.show_inventory = False  # Toggle with 'E' key
        
        # Preloaded Fonts to avoid recreating on every single frame (lag fix!)
        self.hud_font = pygame.font.SysFont("Arial", 16, bold=True)
        self.menu_font = pygame.font.SysFont("Arial", 22, bold=True)
        self.item_font = pygame.font.SysFont("Arial", 16)

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            dt = 1.0 / FPS # Frame duration in seconds
            
            # 1. Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key == pygame.K_e:
                        self.show_inventory = not self.show_inventory # Toggle screen
                        self.mining_block_pos = None # Reset mining when menu opens
                    
                    # Hotbar Select (1 to 5)
                    if pygame.K_1 <= event.key <= pygame.K_5:
                        self.player.active_slot_idx = event.key - pygame.K_1

                # Mouse Right-Click (Building Blocks)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 3 and not self.show_inventory: # Right Click
                        mx, my = pygame.mouse.get_pos()
                        gx = int((mx + self.camera_x) // TILE_SIZE)
                        gy = int((my + self.camera_y) // TILE_SIZE)
                        
                        selected_item = self.player.get_selected_item()
                        
                        # Can only build if holding a block (ID <= 8) and have it in inventory
                        if 1 <= selected_item <= 8 and self.player.inventory.get(selected_item, 0) > 0:
                            player_grid_left = self.player.rect.left // TILE_SIZE
                            player_grid_right = self.player.rect.right // TILE_SIZE
                            player_grid_top = self.player.rect.top // TILE_SIZE
                            player_grid_bottom = self.player.rect.bottom // TILE_SIZE
                            
                            is_inside_player = (player_grid_left <= gx <= player_grid_right and 
                                                player_grid_top <= gy <= player_grid_bottom)
                            
                            if not is_inside_player and self.world.get_block(gx, gy) == 0:
                                self.world.set_block(gx, gy, selected_item)
                                self.player.inventory[selected_item] -= 1

            # 2. Mining Progress System (Left-click hold physics)
            if pygame.mouse.get_pressed()[0] and not self.show_inventory: # Left mouse held down
                mx, my = pygame.mouse.get_pos()
                gx = int((mx + self.camera_x) // TILE_SIZE)
                gy = int((my + self.camera_y) // TILE_SIZE)
                
                block_id = self.world.get_block(gx, gy)
                if block_id != 0: # If it's not Air
                    hardness = BLOCK_TYPES[block_id]["hardness"]
                    
                    # Tool modifier check
                    equipped_item = self.player.get_selected_item()
                    mining_speed = 1.0
                    if equipped_item == 12: # Wood Pickaxe
                        mining_speed = ITEM_TYPES[12]["mining_multiplier"]
                    
                    if self.mining_block_pos == (gx, gy):
                        # Add progress based on frame time
                        self.mining_progress += dt * mining_speed
                        if self.mining_progress >= hardness:
                            # Block fully broken! Add to inventory and replace with Air
                            self.world.set_block(gx, gy, 0)
                            self.player.inventory[block_id] = self.player.inventory.get(block_id, 0) + 1
                            self.mining_block_pos = None
                            self.mining_progress = 0.0
                    else:
                        # Started mining a new block
                        self.mining_block_pos = (gx, gy)
                        self.mining_progress = 0.0
            else:
                # Stopped mining
                self.mining_block_pos = None
                self.mining_progress = 0.0

            # 3. Update Player Mechanics
            if not self.show_inventory:
                self.player.update(self.world)
            
            # Smooth Camera follows Player
            self.camera_x += (self.player.rect.x - self.camera_x - SCREEN_WIDTH // 2) * 0.1
            self.camera_y += (self.player.rect.y - self.camera_y - SCREEN_HEIGHT // 2) * 0.1

            # 4. Drawing Phase
            self.screen.fill(SKY_DAY)
            
            # Draw game world
            self.world.draw(self.screen, self.camera_x, self.camera_y)
            self.player.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw mining animation outline if mining
            self.draw_mining_animation()
            
            # Draw HUD
            self.draw_hud()
            
            # Draw Inventory & Crafting UI Overlay
            if self.show_inventory:
                self.draw_inventory_ui()
                
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def draw_mining_animation(self):
        if self.mining_block_pos:
            gx, gy = self.mining_block_pos
            rx = (gx * TILE_SIZE) - self.camera_x
            ry = (gy * TILE_SIZE) - self.camera_y
            block_id = self.world.get_block(gx, gy)
            
            if block_id != 0:
                hardness = BLOCK_TYPES[block_id]["hardness"]
                ratio = min(self.mining_progress / hardness, 1.0)
                
                # Draw dynamic red breaking frame over block
                border_width = int(ratio * TILE_SIZE / 2)
                if border_width > 0:
                    pygame.draw.rect(self.screen, (255, 0, 0), (rx, ry, TILE_SIZE, TILE_SIZE), border_width)

    def draw_hud(self):
        # Dynamic tool speed instructions
        selected_item = self.player.get_selected_item()
        held_name = ""
        if selected_item in BLOCK_TYPES:
            held_name = BLOCK_TYPES[selected_item]["name"]
        elif selected_item in ITEM_TYPES:
            held_name = ITEM_TYPES[selected_item]["name"]
        else:
            held_name = "Nothing"
            
        text_surface = self.hud_font.render(f"Holding: {held_name}  |  Press [E] to Open Inventory/Crafting", True, (255, 255, 255))
        self.screen.blit(text_surface, (20, 20))
        
        # Hotbar Draw (5 slots)
        hotbar_y = SCREEN_HEIGHT - 60
        for i in range(5):
            rx = 20 + i * 45
            border_color = (255, 215, 0) if i == self.player.active_slot_idx else (100, 100, 100)
            pygame.draw.rect(self.screen, border_color, (rx, hotbar_y, 40, 40), 3)
            
            item_id = self.player.hotbar[i]
            if item_id != 0:
                color = BLOCK_TYPES[item_id]["color"] if item_id in BLOCK_TYPES else ITEM_TYPES[item_id]["color"]
                pygame.draw.rect(self.screen, color, (rx + 5, hotbar_y + 5, 30, 30))
                
                # Show stock text
                stock = self.player.inventory.get(item_id, 0)
                if stock > 0:
                    stock_text = self.hud_font.render(str(stock), True, (255, 255, 255))
                    self.screen.blit(stock_text, (rx + 22, hotbar_y + 22))

    def draw_inventory_ui(self):
        # Draw dark semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((20, 20, 20))
        self.screen.blit(overlay, (0, 0))
        
        # Draw Menu Box
        menu_rect = pygame.Rect(SCREEN_WIDTH // 4, SCREEN_HEIGHT // 6, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 1.5)
        pygame.draw.rect(self.screen, (50, 50, 50), menu_rect)
        pygame.draw.rect(self.screen, (150, 150, 150), menu_rect, 4)
        
        title = self.menu_font.render("=== INVENTORY & CRAFTING ===", True, (255, 215, 0))
        self.screen.blit(title, (menu_rect.x + 30, menu_rect.y + 20))
        
        # List player resources
        y_offset = menu_rect.y + 70
        self.screen.blit(self.menu_font.render("Your Items:", True, (255, 255, 255)), (menu_rect.x + 30, y_offset))
        y_offset += 30
        
        for item_id, qty in self.player.inventory.items():
            name = BLOCK_TYPES[item_id]["name"] if item_id in BLOCK_TYPES else ITEM_TYPES[item_id]["name"]
            txt = self.item_font.render(f"- {name}: {qty}", True, (200, 200, 200))
            self.screen.blit(txt, (menu_rect.x + 40, y_offset))
            y_offset += 25
            
        # Draw Crafting Recipes Buttons (Simple click recipes)
        craft_x = menu_rect.x + 250
        craft_y = menu_rect.y + 70
        self.screen.blit(self.menu_font.render("Crafting Recipes:", True, (255, 255, 255)), (craft_x, craft_y))
        
        recipes = [
            {"name": "Plank (Cost: 1 Wood Log)", "recipe": "plank", "button_rect": pygame.Rect(craft_x, craft_y + 40, 240, 35)},
            {"name": "Sticks x4 (Cost: 2 Planks)", "recipe": "stick", "button_rect": pygame.Rect(craft_x, craft_y + 90, 240, 35)},
            {"name": "Wood Pickaxe (Cost: 3 Planks + 2 Sticks)", "recipe": "pickaxe", "button_rect": pygame.Rect(craft_x, craft_y + 140, 240, 35)}
        ]
        
        for r in recipes:
            # Draw Button
            pygame.draw.rect(self.screen, (80, 80, 80), r["button_rect"])
            pygame.draw.rect(self.screen, (255, 215, 0), r["button_rect"], 2)
            btn_txt = self.item_font.render(r["name"], True, (255, 255, 255))
            self.screen.blit(btn_txt, (r["button_rect"].x + 5, r["button_rect"].y + 8))
            
            # Mouse click check for Crafting
            if pygame.mouse.get_pressed()[0]:
                mx, my = pygame.mouse.get_pos()
                if r["button_rect"].collidepoint(mx, my):
                    self.execute_crafting(r["recipe"])
                    pygame.time.wait(200) # Quick delay so it doesn't click 100 times!

    def execute_crafting(self, recipe_name):
        inv = self.player.inventory
        
        if recipe_name == "plank":
            # 1 Log (ID 7) -> 4 Planks (ID 10)
            if inv.get(7, 0) >= 1:
                inv[7] -= 1
                inv[10] = inv.get(10, 0) + 4
                
        elif recipe_name == "stick":
            # 2 Planks (ID 10) -> 4 Sticks (ID 11)
            if inv.get(10, 0) >= 2:
                inv[10] -= 2
                inv[11] = inv.get(11, 0) + 4
                
        elif recipe_name == "pickaxe":
            # 3 Planks (ID 10) + 2 Sticks (ID 11) -> 1 Wooden Pickaxe (ID 12)
            if inv.get(10, 0) >= 3 and inv.get(11, 0) >= 2:
                inv[10] -= 3
                inv[11] -= 2
                inv[12] = inv.get(12, 0) + 1
                
                # Check if Wood Pickaxe is already in Hotbar, otherwise equip it to slot 4 (Index 3)
                if 12 not in self.player.hotbar:
                    self.player.hotbar[3] = 12

if __name__ == "__main__":
    game = Game()
    game.run()
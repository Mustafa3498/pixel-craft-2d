# world.py
import math
import random
from settings import *

class World:
    def __init__(self):
        self.chunks = {}  # Format: {chunk_x: [[block_id for y] for x]}
        self.seed = random.randint(0, 100000)

    def generate_chunk(self, chunk_x: int):
        chunk_data = []
        for local_x in range(CHUNK_SIZE):
            global_x = (chunk_x * CHUNK_SIZE) + local_x
            column = []
            
            # Use combined Sine-waves to simulate Perlin Noise terrain
            noise_val = (
                math.sin(global_x * 0.05 + self.seed) * 8 +
                math.sin(global_x * 0.15 + self.seed * 0.5) * 4 +
                math.sin(global_x * 0.01 + self.seed * 1.5) * 15
            )
            
            surface_y = int(24 + noise_val) # Height baseline
            
            for global_y in range(40): # Max world depth
                block_id = 0 # Air default
                
                if global_y > surface_y + 4:
                    # Deep Stone layer with Ore spawning
                    rand_val = random.random()
                    if rand_val < 0.015:
                        block_id = 6 # Diamond
                    elif rand_val < 0.05:
                        block_id = 5 # Iron
                    elif rand_val < 0.10:
                        block_id = 4 # Coal
                    else:
                        block_id = 3 # Stone
                elif global_y > surface_y:
                    block_id = 2 # Dirt
                elif global_y == surface_y:
                    block_id = 1 # Grass
                
                column.append(block_id)
            
            # Procedural Tree Generation (Boundary checks added!)
            if 0 <= surface_y < len(column) and column[surface_y] == 1:
                if 1 < local_x < CHUNK_SIZE - 2:
                    if random.random() < 0.15: # 15% Tree probability
                        self.plant_tree(column, surface_y)
                    
            chunk_data.append(column)
            
        self.chunks[chunk_x] = chunk_data

    def plant_tree(self, column, surface_y: int):
        # We replace dirt/air blocks on top of grass to build trunk/leaves
        # Only if height limitations allow
        try:
            if surface_y - 4 >= 0:
                column[surface_y - 1] = 7 # Log
                column[surface_y - 2] = 7 # Log
                column[surface_y - 3] = 7 # Log
                column[surface_y - 4] = 8 # Leaves
        except IndexError:
            pass

    def get_block(self, x: int, y: int) -> int:
        chunk_x = x // CHUNK_SIZE
        local_x = x % CHUNK_SIZE
        
        if chunk_x not in self.chunks:
            self.generate_chunk(chunk_x)
            
        if 0 <= y < len(self.chunks[chunk_x][local_x]):
            return self.chunks[chunk_x][local_x][y]
        return 0 # Default to Air if out of range

    def set_block(self, x: int, y: int, block_id: int):
        chunk_x = x // CHUNK_SIZE
        local_x = x % CHUNK_SIZE
        
        if chunk_x not in self.chunks:
            self.generate_chunk(chunk_x)
            
        if 0 <= y < len(self.chunks[chunk_x][local_x]):
            self.chunks[chunk_x][local_x][y] = block_id

    def draw(self, screen: pygame.Surface, camera_x: int, camera_y: int):
        # Frustum Culling: Render only visible chunks
        start_chunk = int(camera_x // (CHUNK_SIZE * TILE_SIZE)) - 1
        end_chunk = int((camera_x + SCREEN_WIDTH) // (CHUNK_SIZE * TILE_SIZE)) + 1
        
        for cx in range(start_chunk, end_chunk + 1):
            if cx not in self.chunks:
                self.generate_chunk(cx)
                
            for lx in range(CHUNK_SIZE):
                gx = (cx * CHUNK_SIZE) + lx
                for gy in range(40):
                    block_id = self.chunks[cx][lx][gy]
                    if block_id != 0: # Don't render Air
                        rx = (gx * TILE_SIZE) - camera_x
                        ry = (gy * TILE_SIZE) - camera_y
                        
                        # Only draw if on screen
                        if -TILE_SIZE < rx < SCREEN_WIDTH and -TILE_SIZE < ry < SCREEN_HEIGHT:
                            color = BLOCK_TYPES[block_id]["color"]
                            pygame.draw.rect(screen, color, (rx, ry, TILE_SIZE, TILE_SIZE))
                            if SHOW_GRID:
                                pygame.draw.rect(screen, (50, 50, 50), (rx, ry, TILE_SIZE, TILE_SIZE), 1)
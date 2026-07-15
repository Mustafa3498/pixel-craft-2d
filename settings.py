# settings.py
import pygame

# Screen Settings
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# Tile and Grid Settings
TILE_SIZE = 32  
CHUNK_SIZE = 16 
SHOW_GRID = True

# Physics & Gravity
GRAVITY = 0.5
PLAYER_SPEED = 4
SPRINT_MULTIPLIER = 1.5
JUMP_FORCE = -10

# Block IDs, Colors, and Hardness (Time in seconds to break with bare hands)
BLOCK_TYPES = {
    0: {"name": "Air", "color": (135, 206, 235), "collidable": False, "hardness": 0},
    1: {"name": "Grass", "color": (34, 139, 34), "collidable": True, "hardness": 0.5},
    2: {"name": "Dirt", "color": (139, 69, 19), "collidable": True, "hardness": 0.8},
    3: {"name": "Stone", "color": (128, 128, 128), "collidable": True, "hardness": 2.5}, # Kafi hard hai!
    4: {"name": "Coal_Ore", "color": (40, 40, 40), "collidable": True, "hardness": 3.0},
    5: {"name": "Iron_Ore", "color": (210, 180, 140), "collidable": True, "hardness": 3.5},
    6: {"name": "Diamond_Ore", "color": (0, 191, 255), "collidable": True, "hardness": 5.0},
    7: {"name": "Wood_Log", "color": (101, 67, 33), "collidable": False, "hardness": 1.2},
    8: {"name": "Leaves", "color": (0, 100, 0), "collidable": False, "hardness": 0.2},
}

# Items & Tools
ITEM_TYPES = {
    10: {"name": "Wood Plank", "color": (222, 184, 135)},
    11: {"name": "Stick", "color": (160, 82, 45)},
    12: {"name": "Wood Pickaxe", "color": (180, 110, 50), "mining_multiplier": 3.0} # 3x faster stone mining!
}

SKY_DAY = (135, 206, 235)
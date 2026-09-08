import pygame
import random
import sys
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
FPS = 60
GROUND_HEIGHT = 50

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
GREEN = (34, 139, 34)

class GameState(Enum):
    RUNNING = 1
    GAME_OVER = 2
    START = 3

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(GREEN)
        # Draw simple dinosaur shape
        pygame.draw.circle(self.image, BLACK, (30, 15), 8)  # Head
        pygame.draw.rect(self.image, BLACK, (5, 30, 30, 20))  # Body
        pygame.draw.rect(self.image, BLACK, (8, 48, 8, 12))  # Back leg
        pygame.draw.rect(self.image, BLACK, (22, 48, 8, 12))  # Front leg
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vel_y = 0
        self.is_jumping = False
        self.jump_power = -15
        self.gravity = 0.6

    def jump(self):
        if not self.is_jumping:
            self.vel_y = self.jump_power
            self.is_jumping = True

    def update(self):
        self.vel_y += self.gravity
        self.rect.y += self.vel_y
        
        # Ground collision
        if self.rect.y >= SCREEN_HEIGHT - GROUND_HEIGHT - self.rect.height:
            self.rect.y = SCREEN_HEIGHT - GROUND_HEIGHT - self.rect.height
            self.is_jumping = False
            self.vel_y = 0

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y, obstacle_type=1):
        super().__init__()
        self.obstacle_type = obstacle_type
        
        if obstacle_type == 1:  # Cactus
            self.image = pygame.Surface((20, 50))
            self.image.fill(GREEN)
            pygame.draw.rect(self.image, BLACK, (0, 0, 20, 50))
            pygame.draw.polygon(self.image, BLACK, [(5, 20), (0, 25), (5, 30)])  # Left spike
            pygame.draw.polygon(self.image, BLACK, [(15, 15), (20, 20), (15, 25)])  # Right spike
        else:  # Bird
            self.image = pygame.Surface((30, 20))
            self.image.fill(WHITE)
            pygame.draw.circle(self.image, BLACK, (8, 10), 5)  # Head
            pygame.draw.polygon(self.image, BLACK, [(10, 8), (15, 5), (15, 11)])  # Wing
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = -7

    def update(self):
        self.rect.x += self.speed
        
        # Remove if off screen
        if self.rect.x < -50:
            self.kill()

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Dinosaur Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        self.reset_game()
        self.state = GameState.START

    def reset_game(self):
        self.player = Player(50, SCREEN_HEIGHT - GROUND_HEIGHT - 60)
        self.obstacles = pygame.sprite.Group()
        self.score = 0
        self.spawn_timer = 0
        self.spawn_rate = 120  # Frames between obstacles

    def spawn_obstacle(self):
        obstacle_type = random.choice([1, 1, 1, 2])  # More cacti than birds
        y_pos = SCREEN_HEIGHT - GROUND_HEIGHT - (50 if obstacle_type == 1 else 20)
        obstacle = Obstacle(SCREEN_WIDTH, y_pos, obstacle_type)
        self.obstacles.add(obstacle)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.state == GameState.START:
                        self.state = GameState.RUNNING
                        self.reset_game()
                    elif self.state == GameState.RUNNING:
                        self.player.jump()
                    elif self.state == GameState.GAME_OVER:
                        self.state = GameState.START
        return True

    def update(self):
        if self.state == GameState.RUNNING:
            self.player.update()
            self.obstacles.update()
            
            # Spawn obstacles
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_rate:
                self.spawn_obstacle()
                self.spawn_timer = 0
                # Increase difficulty
                self.spawn_rate = max(80, self.spawn_rate - 1)
            
            # Check collisions
            if pygame.sprite.spritecollide(self.player, self.obstacles, False):
                self.state = GameState.GAME_OVER
            
            # Increase score
            self.score += 1

    def draw(self):
        self.screen.fill(WHITE)
        
        # Draw ground
        pygame.draw.line(self.screen, BLACK, (0, SCREEN_HEIGHT - GROUND_HEIGHT), 
                        (SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_HEIGHT), 2)
        
        if self.state == GameState.START:
            # Start screen
            title = self.big_font.render("DINO RUN", True, BLACK)
            instruction = self.font.render("Press SPACE to Start", True, BLACK)
            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
            self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 250))
        
        elif self.state == GameState.GAME_OVER:
            # Game Over screen
            self.player.draw(self.screen)
            self.obstacles.draw(self.screen)
            
            game_over_text = self.big_font.render("GAME OVER", True, BLACK)
            score_text = self.font.render(f"Score: {self.score // 10}", True, BLACK)
            restart_text = self.font.render("Press SPACE to Restart", True, BLACK)
            
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 80))
            self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 180))
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 280))
        
        else:  # RUNNING
            self.player.draw(self.screen)
            self.obstacles.draw(self.screen)
            
            # Draw score
            score_text = self.font.render(f"Score: {self.score // 10}", True, BLACK)
            self.screen.blit(score_text, (10, 10))
        
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
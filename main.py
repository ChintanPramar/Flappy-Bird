import pygame
from sys import exit
from random import choice


def draw_text(text, color, size, x, y):
    font = pygame.font.Font('./Font/04B_19.TTF', size)
    text_surf = font.render(text, False, color)
    screen.blit(text_surf, (x, y))


def move_base():
    base_rect.right -= 5
    base_rect.y = 520

    if base_rect.right <= 0:
        base_rect.right = WIDTH

    screen.blit(base, base_rect)
    screen.blit(base, base_rect.topright)


def draw_bird(bird_c):
    global frame_index

    if bird_c == 'blue':
        frames = [bird_blue_frame0, bird_blue_frame1, bird_blue_frame2]

    elif bird_c == 'red':
        frames = [bird_red_frame0, bird_red_frame1, bird_red_frame2]

    elif bird_c == 'yellow':
        frames = [bird_yellow_frame0, bird_yellow_frame1, bird_yellow_frame2]

    animation = frames[int(frame_index)]

    frame_index += 0.1
    if frame_index >= len(frames):
        frame_index = 0

    screen.blit(pygame.transform.rotate(animation.convert_alpha(), gravity*-2), bird_rect)

    return animation


def apply_gravity():
    global gravity, bird_rect
    
    gravity += 0.4
    bird_rect.y += gravity


def give_pipe():
    global rand_y_pos
    # pipe postions
    rand_y_pos = choice([230, 280, 340, 380, 420, 460])

    # creating pipe rect and adding postions
    pipe_bottom = pipe_surf_g.get_rect(midtop= (380, rand_y_pos))
    pipe_top = pipe_surf_g.get_rect(midbottom= (380, rand_y_pos-160))
    
    # returning tuple
    return pipe_bottom, pipe_top


def draw_pipe(pipe_list):
    # Checking list is empty
    if pipe_list:
        for pipe_rect in pipe_list:
            pipe_rect.x -= 4
            
            if pipe_rect.top <= 0:
                if bg == background_day:
                    pipe_flip = pygame.transform.flip(pipe_surf_g, False, True)
                
                else:
                    pipe_flip = pygame.transform.flip(pipe_surf_r, False, True)
                
                screen.blit(pipe_flip, pipe_rect)
            
            else:
                if bg == background_day:
                    screen.blit(pipe_surf_g, pipe_rect)
                
                else:
                    screen.blit(pipe_surf_r, pipe_rect)
        
        return pipe_list
    
    else:
        return []


def check_collisions():
    global game_over, gravity, pipe_list, score
    
    # Remove pipe if out of screen and score
    for pipe_rect in pipe_list:
        if pipe_rect.x <= -100:
            pipe_list.remove(pipe_rect)
        if bird_rect.right == pipe_rect.left:
            score += 0.5
            pygame.mixer.Sound('./Sounds/sfx_point.wav').play()

    # Game Over
    if bird_rect.bottom >= 520:
        gravity = 0
        game_over = True
        bird_rect.bottom = 520
        pygame.mixer.Sound('./Sounds/sfx_die.wav').play()
        
    # Collisions with pipe
    if bird_rect.collidelist(pipe_list) != -1:
        gravity = 0
        game_over = True
        pygame.mixer.Sound('./Sounds/sfx_hit.wav').play()
    

pygame.init()
pygame.display.set_caption('Flappy Bird')
pygame.display.set_icon(pygame.image.load('./Assets/other/icon.ico'))

WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# variables
score = 0
high_score = 0

# rgb colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (128, 128, 128)

# * images var *

# //background
background_day = pygame.transform.scale(pygame.image.load(
    './Assets/background/background-day.png').convert_alpha(), (400, 600))
background_night = pygame.transform.scale(pygame.image.load(
    './Assets/background/background-night.png').convert_alpha(), (400, 600))
bg = choice([background_day, background_night])

# //base
base = pygame.transform.scale(pygame.image.load(
    './Assets/background/base.png').convert_alpha(), (400, 90))
base_rect = base.get_rect(topleft=(0, 520))

# //message
message = pygame.transform.scale(pygame.image.load(
    './Assets/other/message.png').convert_alpha(), (260, 380))
message_rect = message.get_rect(midtop=(WIDTH//2, 40))

# //bird
bird_size = (44, 34)
frame_index = 0
gravity = 0

bird_blue_frame0 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/bluebird-downflap.png').convert_alpha(), bird_size)
bird_blue_frame1 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/bluebird-midflap.png').convert_alpha(), bird_size)
bird_blue_frame2 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/bluebird-upflap.png').convert_alpha(), bird_size)

bird_red_frame0 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/redbird-downflap.png').convert_alpha(), bird_size)
bird_red_frame1 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/redbird-midflap.png').convert_alpha(), bird_size)
bird_red_frame2 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/redbird-upflap.png').convert_alpha(), bird_size)

bird_yellow_frame0 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/yellowbird-downflap.png').convert_alpha(), bird_size)
bird_yellow_frame1 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/yellowbird-midflap.png').convert_alpha(), bird_size)
bird_yellow_frame2 = pygame.transform.scale(pygame.image.load(
    './Assets/bird/yellowbird-upflap.png').convert_alpha(), bird_size)

bird_rect = bird_blue_frame0.get_rect(topleft=(70, 200))

# //game over
game_over_surf = pygame.transform.scale(pygame.image.load(
    './Assets/other/gameover.png').convert_alpha(), (250, 70))
game_over_rect = game_over_surf.get_rect(center=(WIDTH//2, 150))

# //pipe
pipe_surf_g = pygame.transform.scale(pygame.image.load('./Assets/pipe/pipe-green.png').convert_alpha(), (60, 400))
pipe_surf_r = pygame.transform.scale(pygame.image.load('./Assets/pipe/pipe-red.png').convert_alpha(), (60, 400))
pipe_list = []
pipe_timer = pygame.USEREVENT + 1
pygame.time.set_timer(pipe_timer, 1200)

def welcome():
    global game_start

    game_start = False

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                game_start= True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game_start = True

        if not game_start:
            screen.blit(bg, (0, 0))
            screen.blit(base, base_rect)
            screen.blit(message, message_rect)
            
            draw_text("PRESS 'SPACE' OR CLICK TO START", GREY, 19, 60, 560)
        
        else:
            main()
        
        pygame.display.update()


def main():
    global game_over, gravity, bird, pipe_list, score, high_score

    game_over = False
    bird_color = choice(['blue', 'red', 'yellow'])

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            
            # Check key event
            if event.type == pygame.KEYDOWN:
                if not game_over:
                    if event.key == pygame.K_SPACE:
                        # fly
                        if bird_rect.top >= -100:
                            gravity = -7.4
                            pygame.mixer.Sound('./Sounds/sfx_wing.wav').play()
                else:
                    if event.key == pygame.K_RETURN:
                        game_over = False
            
            # Adding new pipes
            if event.type == pipe_timer and not game_over:
                pipe_list.extend(give_pipe())
        
        if not game_over:
            screen.blit(bg, (0, 0))
            
            apply_gravity()
            check_collisions()
            
            pipe_list = draw_pipe(pipe_list)
            draw_bird(bird_color)
            move_base()
            
            draw_text(f"SCORE : {int(score)}", BLACK, 35, 123, 63)
            draw_text(f"SCORE : {int(score)}", WHITE, 35, 120, 60)
        
        else:
            pipe_list = []
            bird_rect.topleft = (70, 200)
            
            if score >= high_score:
                high_score = score
            score = 0
            
            screen.blit(game_over_surf, game_over_rect)
            
            draw_text(f"HIGH SCORE : {int(high_score)}", BLACK, 35, 84, 234)
            draw_text(f"HIGH SCORE : {int(high_score)}", WHITE, 35, 80, 230)
            draw_text(f"PRESS 'ENTER' TO PLAY RESTART", GREY, 22, 25, 560)
            
        pygame.display.update()


welcome()

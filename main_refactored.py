import pygame
from sys import exit
from random import choice

# Constants
WIDTH, HEIGHT = 400, 600
BASE_Y = 520
GRAVITY = 0.4
FLAP_STRENGTH = -7.4
PIPE_SPEED = 4
BASE_SPEED = 5
PIPE_GAP = 160
PIPE_INTERVAL = 1200
BIRD_SIZE = (44, 34)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (128, 128, 128)

pygame.init()
pygame.display.set_caption('Flappy Bird')
pygame.display.set_icon(pygame.image.load('./Assets/other/icon.ico'))
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Load assets
font_path = './Font/04B_19.TTF'
backgrounds = [
    pygame.transform.scale(pygame.image.load('./Assets/background/background-day.png').convert_alpha(), (WIDTH, HEIGHT)),
    pygame.transform.scale(pygame.image.load('./Assets/background/background-night.png').convert_alpha(), (WIDTH, HEIGHT))
]
base_img = pygame.transform.scale(pygame.image.load('./Assets/background/base.png').convert_alpha(), (WIDTH, 90))
message_img = pygame.transform.scale(pygame.image.load('./Assets/other/message.png').convert_alpha(), (260, 380))
gameover_img = pygame.transform.scale(pygame.image.load('./Assets/other/gameover.png').convert_alpha(), (250, 70))

bird_frames = {
    'blue': [
        pygame.transform.scale(pygame.image.load('./Assets/bird/bluebird-downflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/bluebird-midflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/bluebird-upflap.png').convert_alpha(), BIRD_SIZE)
    ],
    'red': [
        pygame.transform.scale(pygame.image.load('./Assets/bird/redbird-downflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/redbird-midflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/redbird-upflap.png').convert_alpha(), BIRD_SIZE)
    ],
    'yellow': [
        pygame.transform.scale(pygame.image.load('./Assets/bird/yellowbird-downflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/yellowbird-midflap.png').convert_alpha(), BIRD_SIZE),
        pygame.transform.scale(pygame.image.load('./Assets/bird/yellowbird-upflap.png').convert_alpha(), BIRD_SIZE)
    ]
}

pipe_imgs = {
    'green': pygame.transform.scale(pygame.image.load('./Assets/pipe/pipe-green.png').convert_alpha(), (60, 400)),
    'red': pygame.transform.scale(pygame.image.load('./Assets/pipe/pipe-red.png').convert_alpha(), (60, 400))
}

# Load sounds
sfx_point = pygame.mixer.Sound('./Sounds/sfx_point.wav')
sfx_die = pygame.mixer.Sound('./Sounds/sfx_die.wav')
sfx_hit = pygame.mixer.Sound('./Sounds/sfx_hit.wav')
sfx_swooshing = pygame.mixer.Sound('./Sounds/sfx_swooshing.wav')
sfx_wing = pygame.mixer.Sound('./Sounds/sfx_wing.wav')

# Utility functions
def draw_text(text, color, size, x, y):
    font = pygame.font.Font(font_path, size)
    text_surf = font.render(text, False, color)
    screen.blit(text_surf, (x, y))


def move_base(base_rect):
    base_rect.x -= BASE_SPEED
    if base_rect.x <= -WIDTH:
        base_rect.x = 0
    screen.blit(base_img, base_rect)
    screen.blit(base_img, (base_rect.x + WIDTH, base_rect.y))


def draw_bird(bird_frames, frame_index, bird_rect, gravity):
    animation = bird_frames[int(frame_index)]
    screen.blit(pygame.transform.rotate(animation.convert_alpha(), gravity * -2), bird_rect)
    return animation


def apply_gravity(gravity, bird_rect):
    gravity += GRAVITY
    bird_rect.y += gravity
    return gravity


def give_pipe(pipe_img):
    rand_y_pos = choice([230, 280, 340, 380, 420, 460])
    pipe_bottom = pipe_img.get_rect(midtop=(380, rand_y_pos))
    pipe_top = pipe_img.get_rect(midbottom=(380, rand_y_pos - PIPE_GAP))
    return pipe_bottom, pipe_top


def draw_pipe(pipe_list, bg, pipe_imgs):
    new_pipe_list = []
    for pipe_rect in pipe_list:
        pipe_rect.x -= PIPE_SPEED
        if pipe_rect.right > 0:
            if pipe_rect.top <= 0:
                pipe_img = pipe_imgs['green'] if bg == backgrounds[0] else pipe_imgs['red']
                pipe_flip = pygame.transform.flip(pipe_img, False, True)
                screen.blit(pipe_flip, pipe_rect)
            else:
                pipe_img = pipe_imgs['green'] if bg == backgrounds[0] else pipe_imgs['red']
                screen.blit(pipe_img, pipe_rect)
            new_pipe_list.append(pipe_rect)
    return new_pipe_list


def check_collisions(bird_rect, pipe_list):
    for pipe_rect in pipe_list:
        if bird_rect.colliderect(pipe_rect):
            sfx_hit.play()
            return True
    if bird_rect.bottom >= BASE_Y:
        sfx_die.play()
        return True
    return False


def update_score(bird_rect, pipe_list, score):
    for pipe_rect in pipe_list:
        if pipe_rect.left == bird_rect.right:
            score += 0.5
            sfx_point.play()
    return score


def welcome():
    base_rect = base_img.get_rect(topleft=(0, BASE_Y))
    bg = choice(backgrounds)
    game_start = False
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN or (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE):
                game_start = True
        screen.blit(bg, (0, 0))
        move_base(base_rect)
        screen.blit(message_img, message_img.get_rect(midtop=(WIDTH // 2, 40)))
        draw_text("PRESS 'SPACE' OR CLICK TO START", GREY, 19, 60, 560)
        pygame.display.update()
        if game_start:
            main(bg)
            break


def main(bg):
    base_rect = base_img.get_rect(topleft=(0, BASE_Y))
    bird_color = choice(['blue', 'red', 'yellow'])
    frames = bird_frames[bird_color]
    frame_index = 0
    gravity = 0
    bird_rect = frames[0].get_rect(topleft=(70, 200))
    pipe_list = []
    score = 0
    high_score = 0
    pipe_timer = pygame.USEREVENT + 1
    pygame.time.set_timer(pipe_timer, PIPE_INTERVAL)
    game_over = False
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if not game_over and event.key == pygame.K_SPACE:
                    if bird_rect.top >= -100:
                        gravity = FLAP_STRENGTH
                        sfx_wing.play()
                elif game_over and event.key == pygame.K_RETURN:
                    return  # Restart game
            if event.type == pipe_timer and not game_over:
                pipe_img = pipe_imgs['green'] if bg == backgrounds[0] else pipe_imgs['red']
                pipe_list.extend(give_pipe(pipe_img))
        if not game_over:
            screen.blit(bg, (0, 0))
            gravity = apply_gravity(gravity, bird_rect)
            frame_index += 0.1
            if frame_index >= len(frames):
                frame_index = 0
            pipe_list = draw_pipe(pipe_list, bg, pipe_imgs)
            draw_bird(frames, frame_index, bird_rect, gravity)
            move_base(base_rect)
            score = update_score(bird_rect, pipe_list, score)
            draw_text(f"SCORE : {int(score)}", BLACK, 35, 123, 63)
            draw_text(f"SCORE : {int(score)}", WHITE, 35, 120, 60)
            if check_collisions(bird_rect, pipe_list):
                game_over = True
        else:
            pipe_list = []
            bird_rect.topleft = (70, 200)
            high_score = max(high_score, score)
            score = 0
            screen.blit(gameover_img, gameover_img.get_rect(center=(WIDTH // 2, 150)))
            draw_text(f"HIGH SCORE : {int(high_score)}", BLACK, 35, 84, 234)
            draw_text(f"HIGH SCORE : {int(high_score)}", WHITE, 35, 80, 230)
            draw_text(f"PRESS 'ENTER' TO PLAY RESTART", GREY, 22, 25, 560)
        pygame.display.update()

if __name__ == "__main__":
    welcome()

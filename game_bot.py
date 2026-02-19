import pygame, random, time

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 300
PAD_W, PAD_H = 10, 100
PAD_SPEED = 8
BALL_SPEED = 5
BALL_ACCEL = 1.1
BALL_SIZE = 40
BALL_RADIUS = BALL_SIZE // 2

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping-Pong Bot")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Comic Sans MS", 50, "bold")
btn_font = pygame.font.SysFont("Comic Sans MS", 30, "bold")

hit_sound = pygame.mixer.Sound("hit.wav")
hit_sound.set_volume(1.0)
pygame.mixer.music.load("music1.mp3")  
pygame.mixer.music.play(-1)

ball_img = pygame.image.load("ball.png")
ball_img = pygame.transform.scale(ball_img, (BALL_SIZE, BALL_SIZE))

class Button:
    def __init__(self, rect, text, color=(0,200,0), text_color=(0,0,0)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.text_color = text_color

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=10)
        txt_surf = btn_font.render(self.text, True, self.text_color)
        surface.blit(txt_surf, (self.rect.x + (self.rect.width - txt_surf.get_width())//2,
                                self.rect.y + (self.rect.height - txt_surf.get_height())//2))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

buttons = [
    Button((WIDTH//2-100, 100, 200, 50), "Легко"),
    Button((WIDTH//2-100, 170, 200, 50), "Середньо"),
    Button((WIDTH//2-100, 240, 200, 50), "Складно")
]

difficulty = None
choosing = True
while choosing:
    screen.fill((0,128,255))
    title = font.render("Оберіть складність", True, (255,255,0))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
    for b in buttons:
        b.draw(screen)
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            if buttons[0].is_clicked(pos):
                difficulty = "easy"
                choosing = False
            elif buttons[1].is_clicked(pos):
                difficulty = "medium"
                choosing = False
            elif buttons[2].is_clicked(pos):
                difficulty = "hard"
                choosing = False

pygame.mixer.music.stop()
pygame.mixer.music.load("music.mp3")
pygame.mixer.music.play(-1)

left_y = HEIGHT//2 - PAD_H//2
right_y = HEIGHT//2 - PAD_H//2
ball_x = WIDTH//2
ball_y = HEIGHT//2
ball_dx = BALL_SPEED
ball_dy = random.choice([-BALL_SPEED, BALL_SPEED])
score_left = 0
score_right = 0
left_move = 0
game_over = False
game_over_time = None

running = True
while running:
    screen.fill((0,128,255))

    for y in range(0, HEIGHT, 20):
        pygame.draw.rect(screen, (255,255,255), (WIDTH//2-2, y, 4, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w: left_move = -PAD_SPEED
            if event.key == pygame.K_s: left_move = PAD_SPEED
        elif event.type == pygame.KEYUP:
            if event.key in [pygame.K_w, pygame.K_s]:
                left_move = 0

    left_y += left_move
    left_y = max(0, min(HEIGHT-PAD_H, left_y))

    if not game_over:
        bot_center = right_y + PAD_H/2

        if difficulty == "easy":
            reaction_chance = 0.5
        elif difficulty == "medium":
            reaction_chance = 0.85
        else:
            reaction_chance = 0.98

        if random.random() < reaction_chance:
            if bot_center < ball_y - 10:
                right_y += PAD_SPEED
            elif bot_center > ball_y + 10:
                right_y -= PAD_SPEED
        right_y = max(0, min(HEIGHT-PAD_H, right_y))

        ball_x += ball_dx
        ball_y += ball_dy

        if ball_y - BALL_RADIUS < 0 or ball_y + BALL_RADIUS > HEIGHT:
            ball_dy = -ball_dy

        if ball_x - BALL_RADIUS <= PAD_W and left_y < ball_y < left_y + PAD_H:
            ball_dx = -ball_dx * BALL_ACCEL
            hit_sound.play()
        if ball_x + BALL_RADIUS >= WIDTH - PAD_W and right_y < ball_y < right_y + PAD_H:
            ball_dx = -ball_dx * BALL_ACCEL
            hit_sound.play()

        if ball_x < 0:
            score_right += 1
            ball_x, ball_y = WIDTH//2, HEIGHT//2
            ball_dx = BALL_SPEED
            ball_dy = random.choice([-BALL_SPEED, BALL_SPEED])
        if ball_x > WIDTH:
            score_left += 1
            ball_x, ball_y = WIDTH//2, HEIGHT//2
            ball_dx = -BALL_SPEED
            ball_dy = random.choice([-BALL_SPEED, BALL_SPEED])

    pygame.draw.rect(screen,(255,255,0),(0,left_y,PAD_W,PAD_H))
    pygame.draw.rect(screen,(255,255,0),(WIDTH-PAD_W,right_y,PAD_W,PAD_H))
    screen.blit(ball_img,(int(ball_x-BALL_RADIUS), int(ball_y-BALL_RADIUS)))
    score_text = font.render(f"{score_left} : {score_right}", True, (0,0,0))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 10))

    if (score_left >= 10 or score_right >= 10) and not game_over:
        game_over = True
        game_over_time = time.time()
        winner_text = "Гравець" if score_left >= 10 else "Бот"

    if game_over:
        screen.fill((0,0,0))
        text = font.render(f"{winner_text} виграв! ({score_left}:{score_right})", True, (255,255,0))
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
        if time.time() - game_over_time >= 5:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

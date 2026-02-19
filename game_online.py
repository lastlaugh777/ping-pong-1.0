import pygame, socket, threading, sys, random, time

pygame.init()
pygame.mixer.init()

music_wait = "music1.mp3"
music_game = "music.mp3"
pygame.mixer.music.load(music_wait)
pygame.mixer.music.play(-1)

hit_sound = pygame.mixer.Sound("hit.wav")
hit_sound.set_volume(1.0)

WIDTH, HEIGHT = 900, 300
PAD_W, PAD_H = 10, 100
PAD_SPEED = 8
BALL_SIZE = 40
BALL_RADIUS = BALL_SIZE//2

IP = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9090
sock = socket.socket()
sock.connect((IP, PORT))
role = sock.recv(1024).decode().strip()  

left_y = HEIGHT//2 - PAD_H//2
right_y = HEIGHT//2 - PAD_H//2
ball_x = WIDTH//2
ball_y = HEIGHT//2
ball_dx = random.choice([6, -6])
ball_dy = random.choice([6, -6])
score_left = 0
score_right = 0
countdown = -2
player_count = 0
move = 0
game_started = False
game_over = False
game_over_time = None  

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping-Pong Online")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Comic Sans MS", 50, "bold")

ball_img = pygame.image.load("ball.png")
ball_img = pygame.transform.scale(ball_img,(BALL_SIZE,BALL_SIZE))

lock = threading.Lock()

def recv_data():
    global left_y, right_y, ball_x, ball_y, score_left, score_right, countdown, player_count, game_over, ball_dx, ball_dy, game_over_time
    buffer = ""
    while True:
        try:
            data = sock.recv(1024).decode()
            if not data: break
            buffer += data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                parts = line.split(",")
                if len(parts) < 8: continue
                with lock:
                    if not game_over:
                        left_y = float(parts[0])
                        right_y = float(parts[1])
                        ball_x = float(parts[2])
                        ball_y = float(parts[3])
                        score_left = int(parts[4])
                        score_right = int(parts[5])
                        countdown = int(parts[6])
                        player_count = int(parts[7])

                        if (ball_x - BALL_RADIUS <= PAD_W and left_y < ball_y < left_y + PAD_H) or \
                           (ball_x + BALL_RADIUS >= WIDTH - PAD_W and right_y < ball_y < right_y + PAD_H):
                            ball_dx *= 1.05
                            ball_dy *= 1.05

                        if score_left >= 10 or score_right >= 10:
                            game_over = True
                            game_over_time = time.time()
        except:
            break

threading.Thread(target=recv_data, daemon=True).start()

running = True
while running:
    screen.fill((0,128,255))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w: move = -PAD_SPEED
            if event.key == pygame.K_s: move = PAD_SPEED
        elif event.type == pygame.KEYUP:
            if event.key in [pygame.K_w, pygame.K_s]: move = 0

    try:
        y = (left_y if role=="L" else right_y) + move
        y = max(0, min(HEIGHT-PAD_H, y))
        sock.sendall(f"{y}\n".encode())
    except:
        pass

    with lock:
        ly, ry = left_y, right_y
        bx, by = ball_x, ball_y
        sl, sr = score_left, score_right
        cd = countdown
        pc = player_count
        over = game_over
        over_time = game_over_time

    if cd != -1 and not over:
        pygame.draw.rect(screen, (100,100,100), (0,0,WIDTH,HEIGHT))
        text = font.render(f"Очікуємо гравців ({pc}/2)" if pc<2 else f"Гра почнеться через {cd}", True, (255,255,0))
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
    elif over:
        pygame.draw.rect(screen, (0,0,0), (0,0,WIDTH,HEIGHT))
        winner = "Лівий" if sl >= 10 else "Правий"
        text = font.render(f"{winner} виграв! ({sl}:{sr})", True, (255,255,0))
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))

        if time.time() - over_time >= 5:
            running = False  
    else:
        if not game_started:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(music_game)
            pygame.mixer.music.play(-1)
            game_started = True

        for y_line in range(0, HEIGHT, 20):
            pygame.draw.rect(screen,(255,255,255),(WIDTH//2-2, y_line, 4, 10))

        pygame.draw.rect(screen,(255,255,0),(0,ly,PAD_W,PAD_H))
        pygame.draw.rect(screen,(255,255,0),(WIDTH-PAD_W,ry,PAD_W,PAD_H))

        if (bx - BALL_RADIUS <= PAD_W and ly < by < ly + PAD_H) or \
           (bx + BALL_RADIUS >= WIDTH - PAD_W and ry < by < ry + PAD_H):
            hit_sound.play()
        screen.blit(ball_img,(int(bx-BALL_RADIUS), int(by-BALL_RADIUS)))

        score_text = font.render(f"{sl} : {sr}", True, (0,0,0))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 10))

    pygame.display.flip()
    pygame.time.Clock().tick(60)

pygame.quit()
sock.close()

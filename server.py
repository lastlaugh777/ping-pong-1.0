import socket, threading, time

HOST = "127.0.0.1"
PORT = 9090

WIDTH, HEIGHT = 900, 300
PAD_H = 100

left_y = HEIGHT//2 - PAD_H//2
right_y = HEIGHT//2 - PAD_H//2
ball_x, ball_y = WIDTH//2, HEIGHT//2
ball_dx, ball_dy = 5, 5
score_l, score_r = 0, 0

clients = []
roles = ["L","R"]
lock = threading.Lock()
start_time = None

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(2)

print("Сервер запущений...")

def send_line(conn, msg):
    conn.sendall((msg+"\n").encode())

def broadcast():
    with lock:
        pc=len(clients)
        countdown=-2

        if start_time:
            cd=int(start_time-time.time())+1
            countdown=cd if cd>0 else -1

        data=f"{left_y},{right_y},{ball_x},{ball_y},{score_l},{score_r},{countdown},{pc}\n"

        for c in clients[:]:
            try:
                c.sendall(data.encode())
            except:
                clients.remove(c)

def handle_client(conn, role):
    global left_y,right_y,start_time

    send_line(conn,role)

    buffer=""
    while True:
        try:
            data=conn.recv(1024).decode()
            if not data: break
            buffer+=data

            while "\n" in buffer:
                line,buffer=buffer.split("\n",1)
                y=float(line)

                with lock:
                    if role=="L":
                        left_y=y
                    else:
                        right_y=y
        except:
            break

    with lock:
        if conn in clients:
            clients.remove(conn)
        start_time=None

    conn.close()

def game_loop():
    global ball_x,ball_y,ball_dx,ball_dy,score_l,score_r,start_time

    while True:
        time.sleep(0.03)

        with lock:
            pc=len(clients)

            if pc==2 and start_time is None:
                start_time=time.time()+5

            countdown=-2
            if start_time:
                cd=int(start_time-time.time())+1
                countdown=cd if cd>0 else -1

            if countdown==-1 and pc==2:
                ball_x+=ball_dx
                ball_y+=ball_dy

                if ball_y<=0 or ball_y>=HEIGHT:
                    ball_dy*=-1

                if ball_x<=10:
                    if left_y<ball_y<left_y+PAD_H:
                        ball_dx*=-1
                    else:
                        score_r+=1
                        ball_x,ball_y=WIDTH//2,HEIGHT//2

                if ball_x>=WIDTH-10:
                    if right_y<ball_y<right_y+PAD_H:
                        ball_dx*=-1
                    else:
                        score_l+=1
                        ball_x,ball_y=WIDTH//2,HEIGHT//2

        broadcast()

threading.Thread(target=game_loop,daemon=True).start()

while True:
    conn,addr=s.accept()

    with lock:
        if len(clients)>=2:
            conn.close()
            continue

        role=roles[len(clients)]
        clients.append(conn)

    print("Підключився",role)
    send_line(conn,role)
    threading.Thread(target=handle_client,args=(conn,role),daemon=True).start()

import tkinter as tk
import subprocess
import sys
import random

root = tk.Tk()
root.title("Ping-Pong Menu")
root.geometry("550x500")
root.configure(bg="#111111")

canvas = tk.Canvas(root,width=550,height=500, bg="#111111",highlightthickness=0)
canvas.place(x=0,y=0)

dots=[[random.randint(0,550),random.randint(0,500),
       random.choice([-1,1]),random.choice([-1,1])] for _ in range(30)]

def move():
    canvas.delete("dot")
    for d in dots:
        d[0]+=d[2]*2
        d[1]+=d[3]*2
        if d[0]<0 or d[0]>550: d[2]*=-1
        if d[1]<0 or d[1]>500: d[3]*=-1
        canvas.create_oval(d[0]-3,d[1]-3,d[0]+3,d[1]+3,
                           fill="#00ccff",outline="",tags="dot")
    root.after(50,move)

move()

title=tk.Label(root,text="🏓 Ping-Pong",
               font=("Comic Sans MS",36,"bold"),
               bg="#111111")
title.place(relx=0.5,rely=0.12,anchor="center")

colors=["#00ffff","#ff00ff","#ffff00","#ff5555","#55ff55"]

def pulse():
    c=colors.pop(0)
    title.config(fg=c)
    colors.append(c)
    root.after(300,pulse)

pulse()

def start_online():
    ip=ip_entry.get() or "127.0.0.1"
    port=port_entry.get() or "9090"
    subprocess.Popen([sys.executable,"game_online.py",ip,port])

def start_bot():
    subprocess.Popen([sys.executable,"game_bot.py"])
def btn(text,cmd,y):
    b=tk.Button(root,text=text,font=("Arial",18),
                width=22,bg="#222",fg="white",command=cmd)
    b.place(relx=0.5,rely=y,anchor="center")
    b.bind("<Enter>",lambda e:b.config(bg="#00ccff"))
    b.bind("<Leave>",lambda e:b.config(bg="#222"))
    return b

btn("Грати з ботом",start_bot,0.32)
btn("Грати онлайн",start_online,0.62)
btn("Вихід",root.destroy,0.80)

frame=tk.Frame(root,bg="#111111")
frame.place(relx=0.5,rely=0.47,anchor="center")

tk.Label(frame,text="IP:",fg="white", bg="#111111").grid(row=0,column=0,padx=10)
ip_entry=tk.Entry(frame,width=15,justify="center")
ip_entry.insert(0,"127.0.0.1")
ip_entry.grid(row=0,column=1)

tk.Label(frame,text="PORT:",fg="white", bg="#111111").grid(row=1,column=0,padx=10)
port_entry=tk.Entry(frame,width=15,justify="center")
port_entry.insert(0,"9090")
port_entry.grid(row=1,column=1)

root.mainloop()

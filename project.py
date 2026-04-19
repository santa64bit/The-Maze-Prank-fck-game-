import tkinter as tk
import winsound
import time

class MazeGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("THE MAZE PRANK")
        self.play_bg()

        # ===== ขนาด =====
        self.scale = 2
        self.cell = 25 * self.scale

        # ===== ตัวแปร =====
        self.death_count = 0
        self.is_game_over = False

        # ===== โหลดรูป jumpscare =====
        try:
            self.scare_img = tk.PhotoImage(file="jumpscare.gif")
        except:
            self.scare_img = None

        # ===== MAP =====
        self.grid = [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1],
        [1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1],
        [1,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1],
        [1,0,1,0,1,1,1,1,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1],
        [1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1],
        [1,0,1,1,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1],
        [1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,1],
        [1,1,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,0,1],
        [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1],
        [1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1],
        [1,0,1,0,0,0,1,0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,1],
        [1,0,1,1,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1],
        [1,0,0,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,0,0,1,0,1,0,1],
        [1,1,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1],
        [1,0,0,0,0,0,1,0,1,0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,1],
        [1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,1,1,0,1,1,1,1,1,0,1],
        [1,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        ]

        self.rows = len(self.grid)
        self.cols = len(self.grid[0])

        self.W = self.cols * self.cell
        self.H = self.rows * self.cell

        self.canvas = tk.Canvas(self.root, width=self.W, height=self.H, bg="black")
        self.canvas.pack()

        self.player_size = 15 * self.scale
        self.speed = 5 * self.scale

        self.keys = {"Up":False,"Down":False,"Left":False,"Right":False}

        self.start_time = time.time()

        self.root.geometry(f"{self.W}x{self.H}")

        self.root.bind("<KeyPress>", self.key_down)
        self.root.bind("<KeyRelease>", self.key_up)

        self.draw_maze()
        self.game_loop()

        self.root.mainloop()

    # ===== reset =====
    def reset_game(self):
        self.canvas.delete("all")
        self.is_game_over = False
        self.keys = {"Up":False,"Down":False,"Left":False,"Right":False}
        self.start_time = time.time()
        self.draw_maze()
        self.stop_sound()
        self.play_bg()

    # ===== วาด =====
    def draw_maze(self):
        self.wall_ids = []

        for y in range(self.rows):
            for x in range(self.cols):
                if self.grid[y][x] == 1:
                    self.wall_ids.append(
                        self.canvas.create_rectangle(
                            x*self.cell, y*self.cell,
                            (x+1)*self.cell, (y+1)*self.cell,
                            fill="white"
                        )
                    )

        # goal
        gx = (self.cols-2)*self.cell
        gy = (self.rows-2)*self.cell

        self.goal = self.canvas.create_rectangle(
            gx, gy, gx+self.cell, gy+self.cell,
            fill="red"
        )

        # player (start ใหม่)
        self.player = self.canvas.create_rectangle(
            self.cell, self.cell,
            self.cell+self.player_size,
            self.cell+self.player_size,
            fill="green"
        )

        # UI
        self.timer_text = self.canvas.create_text(10,10,anchor="nw",fill="blue")
        self.death_text = self.canvas.create_text(10,30,anchor="nw",fill="red")

    # ===== timer =====
    def update_timer(self):
        t = time.time() - self.start_time
        self.canvas.itemconfig(self.timer_text, text=f"Time: {t:.2f}")
        self.canvas.itemconfig(self.death_text, text=f"Deaths: {self.death_count}")

    # ===== control =====
    def key_down(self,e):
        if e.keysym in self.keys:
            self.keys[e.keysym] = True

    def key_up(self,e):
        if e.keysym in self.keys:
            self.keys[e.keysym] = False

    # ===== collision =====
    def check_collision(self,x1,y1,x2,y2):
        for wall in self.wall_ids:
            wx1,wy1,wx2,wy2 = self.canvas.coords(wall)
            if x2>wx1 and x1<wx2 and y2>wy1 and y1<wy2:
                return True
        return False

    # ===== ชนกำแพง  รีสตาร์ท =====
    def hit_wall(self):
        self.death_count += 1
        self.play_scare()   # 🔊 เสียงตกใจ
        self.reset_game()

    # ===== จบเกม + jumpscare =====
    def win(self):
        self.is_game_over = True
        self.canvas.delete("all")

        final_time = time.time() - self.start_time

        # ข้อความสรุป
        self.canvas.create_text(
            self.W//2, self.H//2-100,
            text=f"TIME: {final_time:.2f}\nDEATHS: {self.death_count}",
            fill="yellow",
            font=("Arial",25)
        )
        self.stop_sound()   # หยุดเพลงพื้นหลัง
        self.play_scare()   # 🔊 jumpscare sound

        # jumpscare zoom
        if self.scare_img:
            self.zoom_scale = 1

            def animate():
                if self.zoom_scale > 4:
                    self.show_buttons()
                    return

                img = self.scare_img.zoom(self.zoom_scale, self.zoom_scale)
                self.canvas.delete("all")

                self.canvas.create_image(self.W//2,self.H//2,image=img)
                self.canvas.create_text(
                    self.W//2, 50,
                    text=f"TIME: {final_time:.2f} | DEATHS: {self.death_count}",
                    fill="red"
                )

                self.current_img = img
                self.zoom_scale += 1
                self.root.after(100, animate)

            animate()
        else:
            self.canvas.create_text(self.W//2,self.H//2,text="YOU WIN 👻")
            self.show_buttons()

    # ===== ปุ่ม =====
    def show_buttons(self):
        retry_btn = tk.Button(self.root, text="Retry", command=self.reset_game)
        exit_btn = tk.Button(self.root, text="Exit", command=self.root.destroy)

        self.canvas.create_window(self.W//2, self.H//2+100, window=retry_btn)
        self.canvas.create_window(self.W//2, self.H//2+150, window=exit_btn)

    # ===== move =====
    def move_player(self,dx,dy):
        x1,y1,x2,y2 = self.canvas.coords(self.player)
        nx1,ny1,nx2,ny2 = x1+dx,y1+dy,x2+dx,y2+dy

        if self.check_collision(nx1,ny1,nx2,ny2):
            self.hit_wall()
            return

        gx1,gy1,gx2,gy2 = self.canvas.coords(self.goal)
        if nx2>gx1 and nx1<gx2 and ny2>gy1 and ny1<gy2:
            self.win()
            return

        self.canvas.move(self.player,dx,dy)

    # ===== loop =====
    def game_loop(self):
        if not self.is_game_over:
            dx=dy=0
            if self.keys["Up"]: dy-=self.speed
            if self.keys["Down"]: dy+=self.speed
            if self.keys["Left"]: dx-=self.speed
            if self.keys["Right"]: dx+=self.speed

            if dx!=0 or dy!=0:
                self.move_player(dx,dy)

            self.update_timer()

        self.root.after(16,self.game_loop)
    def play_bg(self):
        try:
            winsound.PlaySound("bg.wav", winsound.SND_ASYNC | winsound.SND_LOOP)
        except:
            pass
    
    def play_scare(self):
        try:
            winsound.PlaySound("scare.wav", winsound.SND_ASYNC)
        except:
            pass
    
    def stop_sound(self):
        winsound.PlaySound(None, winsound.SND_PURGE)        


if __name__ == "__main__":
    MazeGame()
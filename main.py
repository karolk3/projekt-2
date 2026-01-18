import tkinter as tk


class Zbiornik:
    def __init__(self, canvas, x, y, name):
        self.c = canvas
        self.x = x
        self.y = y
        self.w = 80
        self.h = 120
        self.name = name
        self.capacity = 100
        self.amount = 0

    def level(self):
        return self.amount / self.capacity

    def add(self, v):
        d = min(v, self.capacity - self.amount)
        self.amount += d
        return d

    def remove(self, v):
        r = min(v, self.amount)
        self.amount -= r
        return r

    def empty(self):
        return self.amount <= 0.1

    def full(self):
        return self.amount >= self.capacity - 0.1

    def draw(self):
        self.c.create_rectangle(self.x, self.y, self.x + self.w, self.y + self.h,
                                outline="white", width=3)
        self.c.create_text(self.x + 40, self.y - 10,
                           text=self.name, fill="white")

        if self.amount > 0:
            h = self.h * self.level()
            self.c.create_rectangle(
                self.x + 3,
                self.y + self.h - h,
                self.x + self.w - 3,
                self.y + self.h,
                fill="#0078ff",
                outline=""
            )


class Rura:
    def __init__(self, canvas, points):
        self.c = canvas
        self.points = points
        self.flow = False

    def draw(self):
        color = "#00b4ff" if self.flow else "gray"
        self.c.create_line(*self.points, width=10, fill=color,
                           capstyle=tk.ROUND, joinstyle=tk.ROUND)


class Pompa:
    def __init__(self, canvas, x, y):
        self.c = canvas
        self.x = x
        self.y = y
        self.angle = 0
        self.speed = 0
        self.running = False

    def update(self, speed, running):
        self.running = running
        self.speed = speed
        if running:
            self.angle += speed * 6

    def draw(self):
        color = "green" if self.running else "red"

        self.c.create_oval(self.x - 20, self.y - 20,
                           self.x + 20, self.y + 20,
                           outline=color, width=4)

        self.c.create_line(self.x, self.y,
                           self.x + 20, self.y,
                           fill=color, width=4)

        self.c.create_text(self.x, self.y - 40,
                           text=f"POMPA {self.speed * 20}%",
                           fill=color)


class SCADA:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SCADA – Etap 2")
        self.root.geometry("1100x650")
        self.root.configure(bg="#444")

        self.c = tk.Canvas(self.root, width=1100, height=500,
                           bg="#444", highlightthickness=0)
        self.c.pack()

        self.z1 = Zbiornik(self.c, 50, 50, "Zbiornik 1")
        self.z2 = Zbiornik(self.c, 300, 200, "Zbiornik 2")
        self.z3 = Zbiornik(self.c, 550, 350, "Zbiornik 3")
        self.z4 = Zbiornik(self.c, 800, 200, "Zbiornik 4")

        self.zb = [self.z1, self.z2, self.z3, self.z4]

        self.rury = [
            Rura(self.c, [90, 170, 90, 200, 340, 200]),
            Rura(self.c, [340, 320, 340, 350, 590, 350]),
            Rura(self.c, [590, 470, 590, 200, 840, 200])
        ]

        self.pompa = Pompa(self.c, 200, 160)

        panel = tk.Frame(self.root, bg="#333")
        panel.pack(fill=tk.X)

        tk.Label(panel, text="Poziom startowy Z1",
                 fg="white", bg="#333").pack(side=tk.LEFT, padx=5)
        self.start_level = tk.Scale(panel, from_=0, to=100,
                                    orient=tk.HORIZONTAL,
                                    bg="#333", fg="white")
        self.start_level.set(100)
        self.start_level.pack(side=tk.LEFT)

        tk.Label(panel, text="Prędkość przepływu",
                 fg="white", bg="#333").pack(side=tk.LEFT, padx=5)
        self.speed = tk.Scale(panel, from_=1, to=5,
                              orient=tk.HORIZONTAL,
                              bg="#333", fg="white")
        self.speed.set(2)
        self.speed.pack(side=tk.LEFT)

        self.start_btn = tk.Button(panel, text="START", command=self.start)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(panel, text="STOP", command=self.stop)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(panel, text="RESET", command=self.reset)
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        self.status = tk.Label(panel, text="STATUS: STOP",
                               fg="yellow", bg="#333")
        self.status.pack(side=tk.RIGHT, padx=10)

        self.running = False

    def start(self):
        self.z1.amount = self.start_level.get()
        self.running = True
        self.status.config(text="STATUS: PRACA")
        self.start_btn.config(state=tk.DISABLED)

    def stop(self):
        self.running = False
        self.status.config(text="STATUS: STOP")

    def reset(self):
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.status.config(text="STATUS: RESET")
        for z in self.zb:
            z.amount = 0

    def step(self):
        v = self.speed.get()

        self.pompa.update(v, self.running)

        if self.running:
            f12 = self.z1.remove(v) if not self.z1.empty() else 0
            f23 = self.z2.remove(v * 0.6) if not self.z2.empty() else 0
            f34 = self.z3.remove(v * 0.4) if not self.z3.empty() else 0

            self.z2.add(f12)
            self.z3.add(f23)
            self.z4.add(f34)

            self.rury[0].flow = f12 > 0
            self.rury[1].flow = f23 > 0
            self.rury[2].flow = f34 > 0
        else:
            for r in self.rury:
                r.flow = False

        self.draw()
        self.root.after(40, self.step)

    def draw(self):
        self.c.delete("all")

        for r in self.rury:
            r.draw()

        self.pompa.draw()

        for z in self.zb:
            z.draw()

        if self.z4.full():
            self.c.create_text(550, 20,
                               text="ALARM: ZBIORNIK 4 PEŁNY!",
                               fill="red", font=("Arial", 16))


if __name__ == "__main__":
    app = SCADA()
    app.step()
    app.root.mainloop()

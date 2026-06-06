import tkinter as tk
from tkinter import ttk
import random
import math

class Organism:
    def __init__(self, x, y, width_limit, height_limit, center_x, center_y, safe_radius, is_predator=False, parent=None):
        self.x = x
        self.y = y
        self.width_limit = width_limit
        self.height_limit = height_limit
        self.center_x = center_x
        self.center_y = center_y
        self.safe_radius = safe_radius
        self.is_predator = is_predator
        
        if is_predator:
            self.color = "red"
            self.size_x = 30
            self.size_y = 30
            self.speed = 2.5
            self.generation = 0
        else:
            self.color = "black"
            if parent:
                self.generation = parent.generation + 1
                # 최소 크기 15 제한 반영
                self.size_x = max(15, parent.size_x + random.uniform(-4, 4))
                self.size_y = max(15, parent.size_y + random.uniform(-4, 4))
                self.speed = max(0.05, parent.speed + random.uniform(-0.6, 0.6))
                self.activity = max(0.1, parent.activity + random.uniform(-0.1, 0.1))
            else:
                self.generation = 0
                # 초기 최소 크기 15 제한 반영
                self.size_x = random.uniform(15, 45)
                self.size_y = random.uniform(15, 45)
                self.speed = random.uniform(0.05, 3.0) 
                self.activity = random.uniform(0.2, 0.8)
            
            # 피식자 분할 속도 업 반영
            self.reproduce_timer = random.randint(450, 750)

        self.angle = random.uniform(0, 2 * math.pi)

    def move(self, speed_multiplier):
        current_speed = self.speed * speed_multiplier
        
        if not self.is_predator and random.random() < (self.activity * 0.05):
            self.angle += random.uniform(-0.5, 0.5)
        elif self.is_predator and random.random() < 0.05:
            self.angle += random.uniform(-0.5, 0.5)

        dx = math.cos(self.angle) * current_speed
        dy = math.sin(self.angle) * current_speed

        new_x = self.x + dx
        new_y = self.y + dy

        # 벽 충돌 처리
        if new_x < 0 or new_x > self.width_limit:
            self.angle = math.pi - self.angle
            new_x = max(0, min(self.width_limit, new_x))
        if new_y < 0 or new_y > self.height_limit:
            self.angle = -self.angle
            new_y = max(0, min(self.height_limit, new_y))

        # [버그 수정] 포식자가 안전 구역(원) 내부로 들어가지 못하게 튕겨내는 로직
        if self.is_predator:
            dist_to_center = math.hypot(new_x - self.center_x, new_y - self.center_y)
            # 포식자의 반지름을 고려하여 살짝 여유를 두고 충돌 체크
            collision_radius = self.safe_radius + (self.size_x / 2)
            
            if dist_to_center < collision_radius:
                # 원 중심에서 포식자를 바라보는 각도 구하기
                push_angle = math.atan2(new_y - self.center_y, new_x - self.center_x)
                
                # 진행 방향을 반대(바깥쪽)로 바꾸고 약간의 랜덤성 부여
                self.angle = push_angle + random.uniform(-0.5, 0.5)
                
                # 포식자의 위치를 원 바깥 경계선으로 강제 고정 (★여기에 self.center_y가 누락되어 있었습니다)
                new_x = self.center_x + math.cos(push_angle) * collision_radius
                new_y = self.center_y + math.sin(push_angle) * collision_radius

        self.x = new_x
        self.y = new_y

        if not self.is_predator:
            self.reproduce_timer -= speed_multiplier

class SimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("자연선택 시뮬레이터 (포식자 접근 금지 완벽 수정)")
        
        self.root.attributes('-fullscreen', True)
        
        self.width = self.root.winfo_screenwidth()
        self.height = self.root.winfo_screenheight()
        
        self.center_x = self.width // 2
        self.center_y = self.height // 2
        self.safe_radius = 80 

        self.speed_multiplier = 1.0
        self.create_toolbar()

        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.preys = []
        self.predators = []

        self.root.bind("<Escape>", lambda event: self.root.destroy())

        self.init_simulation()
        self.animate()

    def create_toolbar(self):
        toolbar = ttk.Frame(self.root, padding="5")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(toolbar, text=" 실행 배율: ").pack(side=tk.LEFT)
        self.speed_combo = ttk.Combobox(toolbar, values=["1x", "2x", "4x", "10x"], width=5, state="readonly")
        self.speed_combo.set("1x")
        self.speed_combo.pack(side=tk.LEFT)
        self.speed_combo.bind("<<ComboboxSelected>>", self.on_speed_change)

        ttk.Label(toolbar, text=" (나가기: Esc 키) ", font=("Arial", 9, "italic")).pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="다시 시작", command=self.init_simulation).pack(side=tk.RIGHT, padx=5)

        self.stats_label_left = ttk.Label(toolbar, text="", font=("Arial", 10, "bold"))
        self.stats_label_left.pack(side=tk.LEFT, padx=20)
        
        self.stats_label_right = ttk.Label(toolbar, text="", font=("Arial", 10, "bold"))
        self.stats_label_right.pack(side=tk.RIGHT, padx=20)

    def on_speed_change(self, event):
        val = self.speed_combo.get()
        self.speed_multiplier = float(val.replace("x", ""))

    def init_simulation(self):
        self.preys.clear()
        self.predators.clear()

        for _ in range(30):
            rx = random.uniform(0, self.width)
            ry = random.uniform(0, self.height)
            self.preys.append(Organism(rx, ry, self.width, self.height, self.center_x, self.center_y, self.safe_radius, is_predator=False))

        for _ in range(30):
            rx = random.uniform(0, self.width)
            ry = random.uniform(0, self.height)
            while math.hypot(rx - self.center_x, ry - self.center_y) < self.safe_radius + 40:
                rx = random.uniform(0, self.width)
                ry = random.uniform(0, self.height)
            self.predators.append(Organism(rx, ry, self.width, self.height, self.center_x, self.center_y, self.safe_radius, is_predator=True))

    def animate(self):
        self.canvas.delete("all")

        # 1. 안전 구역 그리기
        self.canvas.create_oval(
            self.center_x - self.safe_radius, self.center_y - self.safe_radius,
            self.center_x + self.safe_radius, self.center_y + self.safe_radius,
            fill="#80FF80", outline=""
        )

        # 2. 피식자 업데이트 및 그리기
        next_preys = []
        for prey in self.preys:
            prey.move(self.speed_multiplier)
            
            if prey.reproduce_timer <= 0:
                prey.reproduce_timer = random.randint(100, 250)
                child = Organism(prey.x, prey.y, self.width, self.height, self.center_x, self.center_y, self.safe_radius, is_predator=False, parent=prey)
                next_preys.append(child)
            
            next_preys.append(prey)
            
            self.canvas.create_rectangle(
                prey.x - prey.size_x/2, prey.y - prey.size_y/2,
                prey.x + prey.size_x/2, prey.y + prey.size_y/2,
                fill=prey.color, outline=""
            )
        self.preys = next_preys

        # 3. 포식자 업데이트 및 그리기
        for pred in self.predators:
            pred.move(self.speed_multiplier)
            self.canvas.create_rectangle(
                pred.x - pred.size_x/2, pred.y - pred.size_y/2,
                pred.x + pred.size_x/2, pred.y + pred.size_y/2,
                fill=pred.color, outline=""
            )

        # 4. 충돌 체크
        alive_preys = []
        for prey in self.preys:
            eaten = False
            for pred in self.predators:
                if math.hypot(prey.x - pred.x, prey.y - pred.y) < (prey.size_x/2 + pred.size_x/2):
                    eaten = True
                    break
            if not eaten:
                alive_preys.append(prey)
        self.preys = alive_preys

        # 5. 통계 UI 업데이트
        self.update_stats()

        self.canvas.update_idletasks()
        self.root.after(16, self.animate)

    def update_stats(self):
        if not self.preys:
            return

        total_gen = sum(p.generation for p in self.preys)
        total_speed = sum(p.speed for p in self.preys)
        total_sx = sum(p.size_x for p in self.preys)
        total_sy = sum(p.size_y for p in self.preys)
        total_act = sum(p.activity for p in self.preys)
        count = len(self.preys)

        avg_gen = total_gen / count
        avg_speed = total_speed / count
        avg_sx = total_sx / count
        avg_sy = total_sy / count
        avg_act = total_act / count

        left_text = f"평균 세대: {avg_gen:.2f}  |  평균 속력: {avg_speed:.4f}  |  평균 활동성: {avg_act:.2f}"
        right_text = f"평균 크기(X/Y): {avg_sx:.2f} / {avg_sy:.2f}  |  피식자 수: {count}마리"
        
        self.stats_label_left.config(text=left_text)
        self.stats_label_right.config(text=right_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorApp(root)
    root.mainloop()
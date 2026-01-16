import tkinter as tk
from tkinter import messagebox
import random
import os
import math

class KidsQuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fun Quiz Park")
        self.root.geometry("800x600")
        
        # Cartoon color palette
        self.bg_color = "#FFF9C4"  # light yellow background
        self.fg_color = "#3E2723"  # dark brown text
        self.btn_correct_color = "#8BC34A"  # green
        self.btn_wrong_color = "#FF7043"    # orange-red
        self.btn_control_color = "#29B6F6"  # light blue
        self.btn_lottery_color = "#AB47BC"  # purple draw button
        
        self.root.configure(bg=self.bg_color)
        
        # Font settings
        self.title_font = ("Comic Sans MS", 24, "bold")
        self.question_font = ("SimHei", 32, "bold") 
        self.button_font = ("SimHei", 16, "bold")
        self.result_font = ("SimHei", 20)
        self.lottery_font = ("SimHei", 24, "bold")

        self.questions = []
        self.current_index = 0
        self.correct_count = 0
        self.incorrect_count = 0
        self.special_indices = set()
        self.animation_after_ids = []
        
        # Load questions
        self.load_questions()
        
        # Build UI
        self.create_widgets()
        
        if not self.questions:
            self.show_missing_questions()
        else:
            self.start_game()

    def load_questions(self):
        filename = "questions.txt"
        self.questions = []
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    self.questions = [line.strip() for line in lines if line.strip()]
            except Exception as e:
                self.questions = []

    def create_widgets(self):
        self.header_frame = tk.Frame(self.root, bg=self.bg_color)
        self.header_frame.pack(pady=20, fill="x")
        
        self.title_label = tk.Label(self.header_frame, text="✨ Fun Quiz Time ✨", 
                                    font=self.title_font, bg=self.bg_color, fg="#FF9800")
        self.title_label.pack()

        # Content area: question/draw/results
        self.content_frame = tk.Frame(self.root, bg=self.bg_color)
        self.content_frame.pack(expand=True, fill="both", padx=40)
        
        self.question_label = tk.Label(self.content_frame, text="Are you ready?", 
                                       font=self.question_font, bg=self.bg_color, fg=self.fg_color,
                                       wraplength=700, justify="center")
        
        self.lottery_label = tk.Label(self.content_frame, text="Click the button below to draw", 
                                      font=self.lottery_font, bg=self.bg_color, fg="#673AB7",
                                      wraplength=700, justify="center")
        
        self.result_label = tk.Label(self.content_frame, text="", 
                                     font=self.result_font, bg=self.bg_color, fg=self.fg_color,
                                     justify="left", anchor="center", wraplength=700)

        self.prize_screen_label = tk.Label(self.content_frame, text="",
                                           font=self.question_font, bg=self.bg_color,
                                           fg="#FF4081", wraplength=700, justify="center")

        # Animation canvas
        self.animation_canvas = tk.Canvas(self.content_frame, bg=self.bg_color, highlightthickness=0)

        # Bottom button area
        self.button_frame = tk.Frame(self.root, bg=self.bg_color)
        self.button_frame.pack(pady=40, fill="x")
        
        # Answer buttons
        self.btn_correct = tk.Button(self.button_frame, text="✅ Correct", 
                                     font=self.button_font, bg=self.btn_correct_color, fg="white",
                                     width=15, height=2, borderwidth=0,
                                     command=self.handle_correct)
        
        self.btn_wrong = tk.Button(self.button_frame, text="❌ Wrong", 
                                   font=self.button_font, bg=self.btn_wrong_color, fg="white",
                                   width=15, height=2, borderwidth=0,
                                   command=self.handle_wrong)

        # Draw button
        self.btn_lottery = tk.Button(self.button_frame, text="🎲 Draw", 
                                     font=self.button_font, bg=self.btn_lottery_color, fg="white",
                                     width=15, height=2, borderwidth=0,
                                     command=self.handle_lottery)

        # Control buttons
        self.btn_restart = tk.Button(self.button_frame, text="🔄 Restart", 
                                     font=self.button_font, bg=self.btn_control_color, fg="white",
                                    width=15, height=2, borderwidth=0,
                                    command=self.restart_game)
        
        self.btn_exit = tk.Button(self.button_frame, text="🚪 Exit", 
                                  font=self.button_font, bg="#9E9E9E", fg="white",
                                  width=15, height=2, borderwidth=0,
                                  command=self.root.quit)

        self.btn_prize_continue = tk.Button(self.button_frame, text="🎁 Continue", 
                                            font=self.button_font, bg=self.btn_control_color, fg="white",
                                            width=15, height=2, borderwidth=0,
                                            command=self.handle_prize_continue)

    def start_game(self):
        random.shuffle(self.questions)
        self.current_index = 0
        self.correct_count = 0
        self.incorrect_count = 0
        total = len(self.questions)
        count = 5 if total >= 5 else total
        if count > 0:
            self.special_indices = set(random.sample(range(total), count))
        else:
            self.special_indices = set()
        
        self.show_lottery_phase()

    def hide_all_content(self):
        """Hide all widgets in the content area"""
        self.question_label.pack_forget()
        self.lottery_label.pack_forget()
        self.result_label.pack_forget()
        self.prize_screen_label.pack_forget()
        self.animation_canvas.place_forget()

    def hide_all_buttons(self):
        """Hide all bottom buttons"""
        self.btn_correct.pack_forget()
        self.btn_wrong.pack_forget()
        self.btn_lottery.pack_forget()
        self.btn_restart.pack_forget()
        self.btn_exit.pack_forget()
        self.btn_prize_continue.pack_forget()

    def _cancel_animations(self):
        for aid in self.animation_after_ids:
            try:
                self.root.after_cancel(aid)
            except Exception:
                pass
        self.animation_after_ids = []

    def show_lottery_phase(self):
        """Show draw phase"""
        self._cancel_animations() # cancel all pending tasks before a new phase
        self.hide_all_content()
        self.hide_all_buttons()
        
        if self.current_index < len(self.questions):
            self.btn_lottery.config(state="normal") # enable button
            self.lottery_label.config(text=f"Question {self.current_index + 1}\n\nReady to draw?")
            self.lottery_label.pack(expand=True)
            self.btn_lottery.pack(expand=True)
        else:
            self.show_results()

    def handle_lottery(self):
        """Handle draw logic"""
        self.btn_lottery.config(state="disabled") # disable button to prevent repeated clicks
        
        is_special = self.current_index in self.special_indices
        
        if is_special:
            self.lottery_label.config(text="✨ Jackpot question! ✨\nGet a surprise if correct!")
        else:
            self.lottery_label.config(text="This is a regular question.\nAnswer carefully!")
            
        # record this timer so it can be canceled if needed
        aid = self.root.after(1500, self.show_question)
        self.animation_after_ids.append(aid)
            
        # enter the question after 1.5 seconds
        self.root.after(1500, self.show_question)

    def show_question(self):
        """Show question screen"""
        self.hide_all_content()
        self.hide_all_buttons()
        
        # ensure answer buttons are enabled
        self.btn_correct.config(state="normal")
        self.btn_wrong.config(state="normal")
        
        q_text = self.questions[self.current_index]
        self.question_label.config(text=q_text)
        self.question_label.pack(expand=True)
        
        self.btn_correct.pack(side="left", expand=True, padx=20)
        self.btn_wrong.pack(side="right", expand=True, padx=20)

    def handle_correct(self):
        self.btn_correct.config(state="disabled") # disable
        self.btn_wrong.config(state="disabled")   # disable
        
        self.correct_count += 1
        is_special = self.current_index in self.special_indices
        
        self.hide_all_content()
        self.hide_all_buttons()
        if is_special:
            self.show_prize_screen()
            self.show_confetti()
        else:
            self.show_smiley(on_complete=self.next_question_phase)

    def handle_wrong(self):
        self.btn_correct.config(state="disabled") # disable
        self.btn_wrong.config(state="disabled")   # disable
        
        self.incorrect_count += 1
        self.hide_all_content()
        self.hide_all_buttons()
        self.show_sad_face(on_complete=self.next_question_phase)

    def next_question_phase(self):
        self.current_index += 1
        self.show_lottery_phase()

    def show_results(self):
        self.hide_all_content()
        self.hide_all_buttons()
        
        self.result_label.pack(expand=True)
        total = self.correct_count + self.incorrect_count
        result_text = (f"🎉 Quiz Finished! 🎉\n\n"
                       f"Total: {total}\n"
                       f"✅ Correct: {self.correct_count}\n"
                       f"❌ Wrong: {self.incorrect_count}")
        
        self.result_label.config(text=result_text)
        
        self.btn_restart.pack(side="left", expand=True, padx=20)
        self.btn_exit.pack(side="right", expand=True, padx=20)

    def restart_game(self):
        self.load_questions()
        if self.questions:
            self.start_game()
        else:
            self.show_missing_questions()

    def show_prize_screen(self):
        self.hide_all_content()
        self.hide_all_buttons()
        
        self.prize_screen_label.config(text="🎁 Congratulations! You won!\nAwesome, keep it up!")
        self.prize_screen_label.pack(expand=True)
        self.btn_prize_continue.pack(expand=True, padx=20)

    def handle_prize_continue(self):
        self.next_question_phase()

    # --- Animation related functions ---

    def _setup_canvas(self):
        self._cancel_animations()
        self.animation_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.animation_canvas.delete("all")
        self.animation_canvas.update_idletasks()
        return self.animation_canvas.winfo_width(), self.animation_canvas.winfo_height()

    def show_missing_questions(self):
        self.hide_all_content()
        self.hide_all_buttons()
        self.result_label.config(text="⚠️ questions.txt not found.\nPlease add the file in the app folder\nand click Reload.", wraplength=700, justify="center")
        self.result_label.pack(expand=True)
        self.btn_restart.config(text="🔄 Reload")
        self.btn_restart.pack(side="left", expand=True, padx=20)
        self.btn_exit.pack(side="right", expand=True, padx=20)

    def show_confetti(self):
        """Confetti falling animation"""
        width, height = self._setup_canvas()
        if width <= 1: width, height = 800, 600
        
        colors = ["#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FF00FF", "#00FFFF", "#FF4081"]
        confetti_list = []
        
        # 1. Create confetti particles
        for _ in range(300):
            x = random.randint(0, width)
            y = random.randint(-height, 0) # start from a random position above the screen
            color = random.choice(colors)
            # create rectangle or small square
            w = random.randint(5, 12)
            h = random.randint(5, 10)
            item = self.animation_canvas.create_rectangle(x, y, x+w, y+h, fill=color, outline="")
            
            confetti_list.append({
                "id": item,
                "speed": random.uniform(5.0, 8.0), # falling speed
                "drift": random.uniform(-1.5, 1.5) # horizontal sway
            })

        # 2. Define per-frame update
        def update_animation():
            still_moving = False
            for p in confetti_list:
                # get current coordinates
                coords = self.animation_canvas.coords(p["id"])
                if coords:
                    # move while not below the bottom of the screen
                    if coords[1] < height:
                        self.animation_canvas.move(p["id"], p["drift"], p["speed"])
                        still_moving = True
            
            if still_moving:
                # refresh every 20ms (~50 fps)
                aid = self.root.after(20, update_animation)
                self.animation_after_ids.append(aid)

        # Start animation
        update_animation()

        # 3. Close animation canvas after 3 seconds (give confetti enough time to fall)
        aid_close = self.root.after(3000, lambda: self.animation_canvas.place_forget())
        self.animation_after_ids.append(aid_close)

    def show_smiley(self, on_complete=None):
        """Smiley animation"""
        width, height = self._setup_canvas()
        if width <= 1: width, height = 800, 600
        cx, cy = width/2, height/2
        
        # yellow round face
        self.animation_canvas.create_oval(cx-100, cy-100, cx+100, cy+100, fill="#FFEB3B", outline="#FBC02D", width=5)
        # eyes
        self.animation_canvas.create_oval(cx-40, cy-30, cx-20, cy-10, fill="black")
        self.animation_canvas.create_oval(cx+20, cy-30, cx+40, cy-10, fill="black")
        # smile mouth (arc)
        self.animation_canvas.create_arc(cx-50, cy-20, cx+50, cy+60, start=0, extent=-180, style="arc", width=5)
        
        aid = self.root.after(2500, lambda: [self.animation_canvas.place_forget(), on_complete() if on_complete else None])
        self.animation_after_ids.append(aid)

    def show_sad_face(self, on_complete=None):
        """Sad face animation"""
        width, height = self._setup_canvas()
        if width <= 1: width, height = 800, 600
        cx, cy = width/2, height/2
        
        # blue round face
        self.animation_canvas.create_oval(cx-100, cy-100, cx+100, cy+100, fill="#B3E5FC", outline="#0288D1", width=5)
        # eyes (X-shaped)
        self.animation_canvas.create_line(cx-40, cy-30, cx-20, cy-10, width=3, fill="#01579B")
        self.animation_canvas.create_line(cx-40, cy-10, cx-20, cy-30, width=3, fill="#01579B")
        self.animation_canvas.create_line(cx+20, cy-30, cx+40, cy-10, width=3, fill="#01579B")
        self.animation_canvas.create_line(cx+20, cy-10, cx+40, cy-30, width=3, fill="#01579B")
        # sad mouth (inverted arc)
        self.animation_canvas.create_arc(cx-50, cy+30, cx+50, cy+80, start=0, extent=180, style="arc", width=5, outline="#01579B")
        
        aid = self.root.after(2500, lambda: [self.animation_canvas.place_forget(), on_complete() if on_complete else None])
        self.animation_after_ids.append(aid)

if __name__ == "__main__":
    root = tk.Tk()
    app = KidsQuizApp(root)
    root.mainloop()

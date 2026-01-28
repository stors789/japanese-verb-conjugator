import json
import random
import datetime
import calendar
import customtkinter as ctk
from collections import defaultdict

# 设置全局外观
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# ===========================
# 0. 历史记录管理器
# ===========================
class HistoryManager:
    def __init__(self, filepath='history.json'):
        self.filepath = filepath
        self.data = self.load_data()

    def load_data(self):
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_data(self):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2)

    def record_result(self, is_correct):
        today = datetime.date.today().isoformat()
        if today not in self.data:
            self.data[today] = {"correct": 0, "total": 0, "challenge_done": False, "challenge_rank": None}
        
        self.data[today]["total"] += 1
        if is_correct:
            self.data[today]["correct"] += 1
        self.save_data()

    def mark_challenge_completed(self, rank):
        today = datetime.date.today().isoformat()
        if today not in self.data:
            self.data[today] = {"correct": 0, "total": 0, "challenge_done": False, "challenge_rank": None}
        
        self.data[today]["challenge_done"] = True
        self.data[today]["challenge_rank"] = rank
        self.save_data()

    def get_month_data(self, year, month):
        prefix = f"{year}-{month:02d}"
        return {k: v for k, v in self.data.items() if k.startswith(prefix)}

# ===========================
# 1. 核心逻辑 (加权抽取)
# ===========================
class RomajiConverter:
    def __init__(self):
        self.table = {'あ':'a','い':'i','う':'u','え':'e','お':'o','か':'ka','き':'ki','く':'ku','け':'ke','こ':'ko','さ':'sa','し':'shi','す':'su','せ':'se','そ':'so','た':'ta','ち':'chi','つ':'tsu','て':'te','と':'to','な':'na','に':'ni','ぬ':'nu','ね':'ne','の':'no','は':'ha','ひ':'hi','ふ':'fu','へ':'he','ほ':'ho','ま':'ma','み':'mi','む':'mu','め':'me','も':'mo','や':'ya','ゆ':'yu','よ':'yo','ら':'ra','り':'ri','る':'ru','れ':'re','ろ':'ro','わ':'wa','を':'o','ん':'n','が':'ga','ぎ':'gi','ぐ':'gu','げ':'ge','ご':'go','ざ':'za','じ':'ji','ず':'zu','ぜ':'ze','ぞ':'zo','だ':'da','ぢ':'ji','づ':'zu','で':'de','ど':'do','ば':'ba','び':'bi','ぶ':'bu','べ':'be','ぼ':'bo','ぱ':'pa','ぴ':'pi','ぷ':'pu','ぺ':'pe','ぽ':'po','きゃ':'kya','しゃ':'sha','ちゃ':'cha','にゃ':'nya','びゃ':'bya','みゃ':'mya','りゃ':'rya','ぎゃ':'gya','じゃ':'ja','きゅ':'kyu','しゅ':'shu','ちゅ':'chu','にゅ':'nyu','びゅ':'byu','みゅ':'myu','りゅ':'ryu','ぎゅ':'gyu','じゅ':'ju','きょ':'kyo','しょ':'sho','ちょ':'cho','にょ':'nyo','びょ':'byo','みょ':'myo','りょ':'ryo','ぎょ':'gyo','じょ':'jo'}
    def to_romaji(self, kana_text):
        res = ""
        i = 0
        while i < len(kana_text):
            if kana_text[i] == 'っ':
                if i + 1 < len(kana_text):
                    next_char = kana_text[i+1]
                    if i + 2 < len(kana_text) and kana_text[i+1:i+3] in self.table:
                        next_romaji = self.table[kana_text[i+1:i+3]]; res += next_romaji[0] + next_romaji; i += 3; continue
                    elif next_char in self.table:
                        next_romaji = self.table[next_char]; res += next_romaji[0] + next_romaji; i += 2; continue
                res += 'tsu'; i += 1; continue
            if i + 1 < len(kana_text) and kana_text[i:i+2] in self.table: res += self.table[kana_text[i:i+2]]; i += 2; continue
            char = kana_text[i]; res += self.table.get(char, char); i += 1
        return res

class VerbEngine:
    def __init__(self, json_path):
        self.verbs = self.load_data(json_path)
        self.converter = RomajiConverter()
    def load_data(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f: return json.load(f)
        except: return []

    def get_weighted_verb(self, limit_core=False):
        if limit_core:
            pool = [v for v in self.verbs if v.get('id', 999) <= 50]
        else:
            pool = self.verbs
        if not pool: return None

        v5_list = [v for v in pool if v.get('type') == 'v5']
        v1_list = [v for v in pool if v.get('type') == 'v1']
        other_list = [v for v in pool if v.get('type') not in ['v1', 'v5']]

        choices = []
        weights = []
        if v5_list: choices.append(v5_list); weights.append(0.7)
        if v1_list: choices.append(v1_list); weights.append(0.2)
        if other_list: choices.append(other_list); weights.append(0.1)

        if not choices: return random.choice(pool)
        chosen_group = random.choices(choices, weights=weights, k=1)[0]
        return random.choice(chosen_group)

    def get_conjugation(self, verb, target_form):
        v_type = verb.get('type'); kana = verb.get('kana')
        u_to_i = {'う':'い', 'く':'き', 'ぐ':'ぎ', 'す':'し', 'つ':'ち', 'ぬ':'に', 'ぶ':'び', 'む':'み', 'る':'り'}
        u_to_o = {'う':'お', 'く':'こ', 'ぐ':'ご', 'す':'そ', 'つ':'と', 'ぬ':'の', 'ぶ':'ぼ', 'む':'も', 'る':'ろ'}
        u_to_e = {'う':'え', 'く':'け', 'ぐ':'げ', 'す':'せ', 'つ':'て', 'ぬ':'ね', 'ぶ':'べ', 'む':'め', 'る':'れ'}
        u_to_a = {'う':'わ', 'く':'か', 'ぐ':'が', 'す':'さ', 'つ':'た', 'ぬ':'な', 'ぶ':'ば', 'む':'ま', 'る':'ら'}
        stem = kana[:-2] if v_type in ['vs', 'vk'] else kana[:-1]
        last = kana[-1]
        if target_form == 'masu': return (stem + 'ます') if v_type == 'v1' else ((stem + 'します') if v_type == 'vs' else ((stem + 'きます') if v_type == 'vk' else stem + u_to_i.get(last, last) + 'ます'))
        elif target_form == 'te':
            if v_type == 'v1': return stem + 'て'
            if v_type == 'vs': return stem + 'して'
            if v_type == 'vk': return stem + 'きて'
            if last in ['う','つ','る']: return stem + 'って'
            if last in ['む','ぶ','ぬ']: return stem + 'んで'
            if last == 'く': return 'いって' if kana == 'いく' else stem + 'いて'
            if last == 'ぐ': return stem + 'いで'
            if last == 'す': return stem + 'して'
        elif target_form == 'volitional': return (stem + 'よう') if v_type == 'v1' else (stem + 'しよう' if v_type == 'vs' else (stem + 'こよう' if v_type == 'vk' else stem + u_to_o.get(last) + 'う'))
        elif target_form == 'ba': return (stem + 'れば') if v_type == 'v1' else (stem + 'すれば' if v_type == 'vs' else (stem + 'くれば' if v_type == 'vk' else stem + u_to_e.get(last) + 'ば'))
        elif target_form == 'potential': return (stem + 'られる') if v_type == 'v1' else (stem + 'できる' if v_type == 'vs' else (stem + 'こられる' if v_type == 'vk' else stem + u_to_e.get(last) + 'る'))
        elif target_form == 'passive': return (stem + 'られる') if v_type == 'v1' else (stem + 'される' if v_type == 'vs' else (stem + 'こられる' if v_type == 'vk' else stem + u_to_a.get(last) + 'れる'))
        elif target_form == 'causative': return (stem + 'させる') if v_type == 'v1' else (stem + 'させる' if v_type == 'vs' else (stem + 'こさせる' if v_type == 'vk' else stem + u_to_a.get(last) + 'せる'))
        elif target_form == 'te_iru': return self.get_conjugation(verb, 'te') + 'いる'
        elif target_form == 'ta': return self.get_conjugation(verb, 'te')[:-1] + ('た' if self.get_conjugation(verb, 'te').endswith('て') else 'だ')
        elif target_form == 'nai':
            if v_type == 'v1': return stem + 'ない'
            if v_type == 'vs': return 'しない'
            if v_type == 'vk': return 'こない'
            return stem + u_to_a.get(last, last) + 'ない'
        elif target_form == 'nai_past': return self.get_conjugation(verb, 'nai')[:-1] + 'かった'
        elif target_form == 'mashita': return self.get_conjugation(verb, 'masu')[:-1] + 'した'
        elif target_form == 'potential_nai': return self.get_conjugation(verb, 'potential')[:-1] + 'ない'
        elif target_form == 'causative_passive':
            if v_type == 'v5' and kana[-1] != 'す': return stem + u_to_a.get(last) + 'される'
            return self.get_conjugation(verb, 'causative')[:-1] + 'られる'
        return kana

# ===========================
# 2. 战绩日历窗口 (升级版：支持翻页)
# ===========================
class CalendarWindow(ctk.CTkToplevel):
    def __init__(self, master, history_manager):
        super().__init__(master)
        self.title("📅 战绩日历")
        self.geometry("420x580") # 稍微加高一点
        self.history = history_manager
        self.attributes('-topmost', True)
        
        # 状态变量：当前显示的年月
        now = datetime.datetime.now()
        self.display_year = now.year
        self.display_month = now.month
        
        self.setup_ui()
        self.draw_calendar()

    def setup_ui(self):
        # 头部导航栏 (Frame)
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(pady=15, fill="x", padx=10)

        # 上个月按钮
        self.btn_prev = ctk.CTkButton(nav_frame, text="<", width=30, command=self.prev_month)
        self.btn_prev.pack(side="left", padx=10)

        # 标题 (年月)
        self.lbl_title = ctk.CTkLabel(nav_frame, text="加载中...", font=("Microsoft YaHei UI", 22, "bold"))
        self.lbl_title.pack(side="left", expand=True)

        # 下个月按钮
        self.btn_next = ctk.CTkButton(nav_frame, text=">", width=30, command=self.next_month)
        self.btn_next.pack(side="right", padx=10)
        
        # 日历网格区
        self.cal_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cal_frame.pack(pady=5, padx=10)

        # 分割线
        ctk.CTkFrame(self, height=2, fg_color="#444").pack(fill="x", padx=20, pady=15)

        # 详情区
        self.detail_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#2B2B2B")
        self.detail_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.lbl_detail_date = ctk.CTkLabel(self.detail_frame, text="点击日期查看详情", font=("Microsoft YaHei UI", 14, "bold"), text_color="#AAA")
        self.lbl_detail_date.pack(pady=(15, 5))
        
        self.lbl_detail_content = ctk.CTkLabel(self.detail_frame, text="", font=("Microsoft YaHei UI", 13), justify="left")
        self.lbl_detail_content.pack(pady=5)

    def prev_month(self):
        if self.display_month == 1:
            self.display_month = 12
            self.display_year -= 1
        else:
            self.display_month -= 1
        self.draw_calendar()

    def next_month(self):
        if self.display_month == 12:
            self.display_month = 1
            self.display_year += 1
        else:
            self.display_month += 1
        self.draw_calendar()

    def draw_calendar(self):
        # 1. 更新标题
        self.lbl_title.configure(text=f"{self.display_year}年 {self.display_month}月")
        self.lbl_detail_date.configure(text="点击日期查看详情")
        self.lbl_detail_content.configure(text="")

        # 2. 清空现有日历格子
        for widget in self.cal_frame.winfo_children():
            widget.destroy()

        # 3. 绘制星期头
        days = ["日", "一", "二", "三", "四", "五", "六"]
        for idx, day in enumerate(days):
            ctk.CTkLabel(self.cal_frame, text=day, width=40, font=("Arial", 12, "bold"), text_color="#888").grid(row=0, column=idx, padx=3, pady=5)
            
        # 4. 获取数据
        cal = calendar.monthcalendar(self.display_year, self.display_month)
        month_data = self.history.get_month_data(self.display_year, self.display_month)
        
        rank_colors = {
            "S": "#F1C40F", "A": "#E91E63", "B": "#3498DB", "C": "#FFFFFF"
        }

        # 5. 绘制日期格子
        for r, week in enumerate(cal):
            for c, day in enumerate(week):
                if day == 0: continue
                date_str = f"{self.display_year}-{self.display_month:02d}-{day:02d}"
                day_stat = month_data.get(date_str, None)
                
                btn_color = "#333333"; hover_color = "#444444"; text_content = str(day)
                border_color = None; border_width = 0; text_color = "white"
                
                if day_stat:
                    count = day_stat['total']
                    if count < 10: btn_color = "#1E4F28"
                    elif count < 50: btn_color = "#2E7D32"
                    else: btn_color = "#4CAF50"
                    hover_color = "#66BB6A"
                    
                    if day_stat.get('challenge_done', False):
                        rank = day_stat.get('challenge_rank', '')
                        if rank:
                            text_content += f"\n{rank}"
                            rank_c = rank_colors.get(rank, "#FFF")
                            border_color = rank_c; text_color = rank_c; border_width = 2

                btn = ctk.CTkButton(
                    self.cal_frame, text=text_content, width=45, height=45,
                    fg_color=btn_color, hover_color=hover_color,
                    border_color=border_color, border_width=border_width, text_color=text_color,
                    corner_radius=8, font=("Arial", 11, "bold"),
                    command=lambda d=date_str, s=day_stat: self.show_details(d, s)
                )
                btn.grid(row=r+1, column=c, padx=3, pady=3)

    def show_details(self, date_str, stats):
        self.lbl_detail_date.configure(text=f"📅 {date_str}")
        if not stats:
            self.lbl_detail_content.configure(text="当日无练习记录")
            return
        total = stats['total']; correct = stats['correct']
        rate = int((correct / total * 100) if total > 0 else 0)
        challenge_status = "❌ 未完成"
        if stats.get('challenge_done', False):
            rank = stats.get('challenge_rank', '?')
            challenge_status = f"✅ 已通过 (评级: {rank})"
        info = f"📝 总练习数: {total} 题\n🎯 总正确率: {rate}%\n⚔️ 每日挑战: {challenge_status}"
        self.lbl_detail_content.configure(text=info)

# ===========================
# 3. 主程序
# ===========================
class App:
    def __init__(self, root):
        self.engine = VerbEngine('verbs.json')
        self.history = HistoryManager()
        self.root = root
        self.root.title("日语动词特训 Ultimate Pro")
        self.root.geometry("600x850")
        
        self.state = "waiting_input"
        self.current_verb = None
        self.target_type = 'masu'
        self.score = 0
        self.total = 0
        
        self.is_daily_challenge = False
        self.challenge_limit = 100
        self.challenge_count = 0
        self.challenge_score = 0
        
        self.basic_modes = ['masu', 'te', 'ta', 'nai', 'volitional', 'ba']
        self.advanced_modes = ['te_iru', 'mashita', 'potential', 'potential_nai', 'passive', 'causative', 'causative_passive', 'nai_past']
        self.modes_map = {
            "Masu形 (丁寧)": "masu", "Te形 (连接)": "te", "Ta形 (过去)": "ta", "Nai形 (否定)": "nai",
            "意志形": "volitional", "假定形": "ba", "进行形 (ている)": "te_iru", "过去丁寧 (ました)": "mashita",
            "可能形": "potential", "可能否定": "potential_nai", "被动形": "passive", "使役形": "causative",
            "使役被动": "causative_passive", "过去否定": "nai_past"
        }
        self.mode_names = list(self.modes_map.keys())

        self.setup_ui()
        self.next_question()

    def setup_ui(self):
        font_large = ("Meiryo", 48, "bold")
        
        top_bar = ctk.CTkFrame(self.root, fg_color="transparent")
        top_bar.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkButton(top_bar, text="📅 战绩日历", width=100, fg_color="#555", hover_color="#666", command=self.open_calendar).pack(side="left")
        
        self.btn_challenge = ctk.CTkButton(
            top_bar, text="⚔️ 每日百词斩", width=160,
            fg_color="#8E44AD", hover_color="#9B59B6",
            command=self.toggle_daily_challenge
        )
        self.btn_challenge.pack(side="right")

        ctrl_frame = ctk.CTkFrame(self.root, corner_radius=15)
        ctrl_frame.pack(pady=10, padx=20, fill="x")

        # --- Row 1: 核心词开关 ---
        self.core_only_var = ctk.BooleanVar(value=True) 
        self.switch_core = ctk.CTkSwitch(
            ctrl_frame, 
            text="🔒 仅限核心词 (ID 1-50)", 
            variable=self.core_only_var, 
            command=self.next_question,
            font=("Microsoft YaHei UI", 12, "bold"), 
            progress_color="#27AE60"
        )
        self.switch_core.pack(pady=(10, 5), anchor="center")
        
        # --- Row 2: 反向 & 随机 ---
        switch_frame = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        switch_frame.pack(pady=5)
        self.reverse_var = ctk.BooleanVar(value=False)
        self.switch_reverse = ctk.CTkSwitch(switch_frame, text="反向练习", variable=self.reverse_var, command=self.next_question, font=("Microsoft YaHei UI", 12, "bold"), progress_color="#D32F2F")
        self.switch_reverse.pack(side="left", padx=20)
        self.random_var = ctk.BooleanVar(value=False)
        self.switch_random = ctk.CTkSwitch(switch_frame, text="随机模式", variable=self.random_var, command=self.toggle_random_mode, font=("Microsoft YaHei UI", 12, "bold"), progress_color="#E67E22")
        self.switch_random.pack(side="left", padx=20)

        # 难度滑条
        self.slider_frame = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        self.lbl_difficulty = ctk.CTkLabel(self.slider_frame, text="复合词出现率: 30%", font=("Microsoft YaHei UI", 12))
        self.lbl_difficulty.pack()
        self.slider = ctk.CTkSlider(self.slider_frame, from_=0, to=1, number_of_steps=10, command=lambda v: self.lbl_difficulty.configure(text=f"复合词出现率: {int(v*100)}%"))
        self.slider.set(0.3)
        self.slider.pack(pady=5)

        self.mode_var = ctk.StringVar(value=self.mode_names[0])
        self.dropdown = ctk.CTkOptionMenu(ctrl_frame, variable=self.mode_var, values=self.mode_names, command=self.update_manual_mode, width=200)
        self.dropdown.pack(pady=(5, 15))

        self.lbl_instruction = ctk.CTkLabel(self.root, text="准备开始...", font=("Microsoft YaHei UI", 15), text_color="#3B8ED0")
        self.lbl_instruction.pack(pady=(10, 0))

        self.lbl_kanji = ctk.CTkLabel(self.root, text="...", font=font_large)
        self.lbl_kanji.pack(pady=5)
        self.lbl_info = ctk.CTkLabel(self.root, text="...", font=("Meiryo", 14), text_color="gray")
        self.lbl_info.pack(pady=(0, 15))

        self.entry = ctk.CTkEntry(self.root, font=("Meiryo", 20), width=300, height=50, justify='center', placeholder_text="输入答案...")
        self.entry.pack(pady=10)
        self.entry.bind('<Return>', self.handle_enter_key)
        self.entry.focus_set()

        self.lbl_result = ctk.CTkLabel(self.root, text="", font=("Microsoft YaHei UI", 16, "bold"))
        self.lbl_result.pack(pady=5)
        self.lbl_hint = ctk.CTkLabel(self.root, text="", font=("Arial", 12), text_color="gray")
        self.lbl_hint.pack()

        self.progress_bar = ctk.CTkProgressBar(self.root, width=400, progress_color="#8E44AD")
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10)
        self.progress_bar.pack_forget()

        self.lbl_score = ctk.CTkLabel(self.root, text="正确率: 0 / 0", font=("Microsoft YaHei UI", 12))
        self.lbl_score.pack(side="bottom", pady=20)

        # 遮罩层
        self.overlay_frame = ctk.CTkFrame(self.root, fg_color="#1A1A1A", corner_radius=20)
        self.overlay_label = ctk.CTkLabel(self.overlay_frame, text="", font=("Microsoft YaHei UI", 24, "bold"))
        self.overlay_label.pack(pady=40)
        self.overlay_btn = ctk.CTkButton(self.overlay_frame, text="关闭", command=self.hide_overlay, width=120, height=40)
        self.overlay_btn.pack(pady=20)

    # --- 逻辑 ---

    def open_calendar(self):
        CalendarWindow(self.root, self.history)

    def toggle_daily_challenge(self):
        if not self.is_daily_challenge:
            self.start_daily_challenge()
        else:
            self.abort_daily_challenge()

    def start_daily_challenge(self):
        self.is_daily_challenge = True
        self.challenge_count = 0
        self.challenge_score = 0
        
        self.random_var.set(True)
        self.slider.set(0.7)
        self.toggle_random_mode()
        
        self.switch_random.configure(state="disabled")
        self.slider.configure(state="disabled")
        self.switch_reverse.configure(state="disabled")
        self.dropdown.configure(state="disabled")
        self.switch_core.configure(state="disabled")
        
        self.btn_challenge.configure(text="🏳️ 放弃挑战", fg_color="#C0392B", hover_color="#E74C3C")
        
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)
        
        self.next_question()

    def abort_daily_challenge(self):
        self.is_daily_challenge = False
        self.reset_ui_state()
        self.lbl_result.configure(text="🚫 挑战已放弃", text_color="orange")

    def end_daily_challenge(self):
        self.is_daily_challenge = False
        self.reset_ui_state()
        
        rate = int((self.challenge_score / self.challenge_limit) * 100)
        rank = None
        color = "#F1C40F"
        
        if rate == 100: rank = "S"; color = "#F1C40F"
        elif 85 <= rate < 100: rank = "A"; color = "#E91E63"
        elif 70 <= rate < 85: rank = "B"; color = "#3498DB"
        elif 60 <= rate < 70: rank = "C"; color = "#2ECC71"
        
        msg = f"挑战结束\n\n得分: {self.challenge_score}/{self.challenge_limit}\n正确率: {rate}%"
        if rank:
            self.history.mark_challenge_completed(rank)
            msg = f"🎉 挑战成功！\n\n评级: {rank}\n" + msg
            self.show_overlay(msg, text_color=color)
        else:
            msg = f"❌ 挑战失败\n\n(需达到60%通过)\n" + msg
            self.show_overlay(msg, text_color="#E74C3C")

    def reset_ui_state(self):
        self.switch_random.configure(state="normal")
        self.slider.configure(state="normal")
        self.switch_reverse.configure(state="normal")
        self.switch_core.configure(state="normal")
        self.btn_challenge.configure(text="⚔️ 每日百词斩", fg_color="#8E44AD", hover_color="#9B59B6")
        self.progress_bar.pack_forget()

    def show_overlay(self, text, text_color="white"):
        self.overlay_label.configure(text=text, text_color=text_color)
        self.overlay_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.85, relheight=0.45)
        self.entry.configure(state="disabled")

    def hide_overlay(self):
        self.overlay_frame.place_forget()
        self.entry.configure(state="normal")
        self.entry.focus_set()
        self.next_question()

    def toggle_random_mode(self):
        if self.random_var.get():
            self.dropdown.configure(state="disabled", fg_color="gray")
            self.slider_frame.pack(pady=5, after=self.dropdown)
            self.dropdown.pack_forget()
            self.slider_frame.pack(pady=5)
            self.dropdown.pack(pady=(0, 15))
        else:
            self.dropdown.configure(state="normal", fg_color=["#3B8ED0", "#1F6AA5"])
            self.slider_frame.pack_forget()
        if not self.is_daily_challenge: self.next_question()

    def update_manual_mode(self, choice):
        if not self.random_var.get():
            self.target_type = self.modes_map[choice]
            self.next_question()

    def next_question(self):
        if self.is_daily_challenge and self.challenge_count >= self.challenge_limit:
            self.end_daily_challenge()
            return

        self.state = "waiting_input"
        self.entry.delete(0, "end")
        self.lbl_result.configure(text="")
        self.lbl_hint.configure(text="")
        self.entry.configure(border_color=["#979DA2", "#565B5E"])
        
        if not self.engine.verbs: return
        
        limit = self.core_only_var.get()
        self.current_verb = self.engine.get_weighted_verb(limit_core=limit)
        
        if not self.current_verb:
             self.lbl_kanji.configure(text="词库不足"); return

        if self.random_var.get():
            difficulty = self.slider.get()
            self.target_type = random.choice(self.advanced_modes) if random.random() < difficulty else random.choice(self.basic_modes)
        else:
            self.target_type = self.modes_map[self.mode_var.get()]
        
        mode_label = next(k for k, v in self.modes_map.items() if v == self.target_type)
        prefix = f"[进度 {self.challenge_count+1}/100] " if self.is_daily_challenge else ""

        if self.reverse_var.get():
            question = self.engine.get_conjugation(self.current_verb, self.target_type)
            self.lbl_kanji.configure(text=question)
            self.lbl_instruction.configure(text=f"{prefix}这是【{mode_label}】，请输入 -> 辞书形")
            self.lbl_info.configure(text=f"意思: {self.current_verb.get('meaning')}")
        else:
            question = self.current_verb.get('kanji') or self.current_verb.get('kana')
            self.lbl_kanji.configure(text=question)
            self.lbl_instruction.configure(text=f"{prefix}请输入 -> 【{mode_label}】")
            self.lbl_info.configure(text=f"{self.current_verb.get('kana')}  |  {self.current_verb.get('meaning')}")

    def handle_enter_key(self, event):
        if self.state == "waiting_input": self.check_answer()
        elif self.state == "waiting_next": self.next_question()

    def check_answer(self):
        user_input = self.entry.get().strip()
        if not user_input: return

        if self.reverse_var.get(): correct_kana = self.current_verb.get('kana')
        else: correct_kana = self.engine.get_conjugation(self.current_verb, self.target_type)
        
        correct_romaji = self.engine.converter.to_romaji(correct_kana)
        is_correct = (user_input == correct_kana or user_input.lower() == correct_romaji)

        self.history.record_result(is_correct)
        
        if is_correct:
            self.score += 1
            if self.is_daily_challenge: self.challenge_score += 1
            self.lbl_result.configure(text=f"✅ 正确! ({correct_kana})", text_color="#2CC985")
            self.entry.configure(border_color="#2CC985")
        else:
            self.lbl_result.configure(text=f"❌ 错误。答案: {correct_kana}", text_color="#FF4D4D")
            self.entry.configure(border_color="#FF4D4D")

        self.total += 1
        
        if self.is_daily_challenge:
            self.challenge_count += 1
            self.progress_bar.set(self.challenge_count / self.challenge_limit)
            self.lbl_score.configure(text=f"挑战进度: {self.challenge_count}/{self.challenge_limit} | 命中: {self.challenge_score}")
        else:
            self.lbl_score.configure(text=f"正确率: {self.score} / {self.total}")
            
        self.state = "waiting_next"
        self.lbl_hint.configure(text="[按回车键继续...]")

if __name__ == "__main__":
    app = ctk.CTk()
    gui = App(app)
    app.mainloop()
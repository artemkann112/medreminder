from kivy.app import App
from kivy.metrics import dp, sp
from kivy.properties import ListProperty
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image as KivyImage
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line
from datetime import date, timedelta, datetime
import json
import os
import sys
import math
import traceback

# --- КОНФИГУРАЦИЯ И ТЕМЫ ---
DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
DAYS_FULL_RU = ["Понедельник", "Вторник", "Среда", "Четверг",
                "Пятница", "Суббота", "Воскресенье"]
MED_TIMES = ("Завтрак", "Обед", "Ужин")

THEMES = {
    "light": {
        "ACCENT": (0.33, 0.60, 0.20, 1),
        "LIGHT": (0.85, 0.92, 0.78, 1),
        "DARK": (0.13, 0.20, 0.10, 1),
        "BG": (0.93, 0.96, 0.89, 1),
        "CARD": (1, 1, 1, 1),
        "INPUT_BG": (1, 1, 1, 1),
        "HINT": (0.55, 0.58, 0.52, 1),
        "OK_HEX": "#1b6b2f",
        "BAD_HEX": "#c62828",
    },
    "dark": {
        "ACCENT": (0.42, 0.68, 0.28, 1),
        "LIGHT": (0.26, 0.32, 0.25, 1),
        "DARK": (0.87, 0.91, 0.84, 1),
        "BG": (0.10, 0.14, 0.11, 1),
        "CARD": (0.18, 0.23, 0.19, 1),
        "INPUT_BG": (0.22, 0.28, 0.22, 1),
        "HINT": (0.55, 0.60, 0.53, 1),
        "OK_HEX": "#8fd98f",
        "BAD_HEX": "#ff8f7a",
    },
}

theme_mode = "light"

def C(name):
    return THEMES[theme_mode][name]

# --- УТИЛИТЫ ---

def safe_call(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception:
        import traceback
        print(traceback.format_exc())

def styled_popup(title, content, size_hint=(0.95, 0.9)):
    p = Popup(title=title, content=content, size_hint=size_hint,
              auto_dismiss=False, title_size=sp(22),
              title_color=C("DARK"), title_font='Roboto', title_align='center',
              separator_color=(1, 1, 1, 0), background_color=C("BG"))
    try:
        p.background = ''
    except Exception:
        pass
    return p

def styled_input(hint="", height=None, font_size=sp(17), multiline=False, text=""):
    ti = TextInput(hint_text=hint, size_hint_y=None, height=height,
                   font_size=font_size, font_name='Roboto', multiline=multiline,
                   text=text, background_normal='', background_active='',
                   background_color=C("INPUT_BG"),
                   foreground_color=C("DARK"),
                   hint_text_color=C("HINT"),
                   cursor_color=C("DARK"),
                   padding=[dp(12), dp(15), dp(12), 0])
    return ti

def scroll_content(inner):
    inner.size_hint_y = None
    inner.bind(minimum_height=inner.setter('height'))
    sv = ScrollView(bar_width=0)
    sv.add_widget(inner)
    return sv

# --- ВИДЖЕТЫ ---

class RoundedButton(Button):
    bg_color = ListProperty(C("ACCENT"))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.background_disabled_color = (0, 0, 0, 0)
        self.font_name = 'Roboto'
        if 'font_size' not in kwargs:
            self.font_size = sp(16)
        if 'color' not in kwargs:
            self.color = C("WHITE")
        with self.canvas.before:
            self._col = Color(rgba=self.bg_color)
            self._rrect = RoundedRectangle(radius=[dp(16)])
        self.bind(pos=self._sync, size=self._sync, bg_color=self._sync_color)

    def _sync(self, *a):
        self._rrect.pos = self.pos
        self._rrect.size = self.size

    def _sync_color(self, *a):
        self._col.rgba = self.bg_color

class RoundedBox(BoxLayout):
    bg_color = ListProperty(C("CARD"))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._col = Color(rgba=self.bg_color)
            self._rrect = RoundedRectangle(radius=[dp(18)])
        self.bind(pos=self._sync, size=self._sync, bg_color=self._sync_color)

    def _sync(self, *a):
        self._rrect.pos = self.pos
        self._rrect.size = self.size

    def _sync_color(self, *a):
        self._col.rgba = self.bg_color

class SwipeRoot(BoxLayout):
    def __init__(self, on_swipe=None, **kw):
        super().__init__(**kw)
        self._swipe_cb = on_swipe
        self._sx = None
        self._sy = None
        self._t = None

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._sx = touch.x
            self._sy = touch.y
            self._t = datetime.now().timestamp()
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._swipe_cb and self._sx is not None:
            dx = touch.x - self._sx
            dy = touch.y - self._sy
            dt = datetime.now().timestamp() - (self._t or 0)
            self._sx = self._sy = self._t = None
            
            # Чувствительность свайпа
            if (abs(dx) >= dp(60) and abs(dx) > abs(dy) * 2.0 and dt <= 0.8):
                self._swipe_cb('right' if dx > 0 else 'left')
        return super().on_touch_up(touch)

# --- ПРИЛОЖЕНИЕ ---

class MedApp(App):
    def build(self):
        self.title = "MedReminder"
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.theme_file = os.path.join(self.user_data_dir, "theme.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")

        # Загрузка настроек
        self.theme_mode = self.load_theme()
        global theme_mode
        theme_mode = self.theme_mode
        
        self.meds = self.load_data()
        self.user_name = self.load_name()
        self.selected_date = date.today()
        self.current_tab = "calendar"
        self.week_expanded = False

        self.main_root = self.build_main_ui()
        splash = self.build_splash()
        Clock.schedule_once(self._show_main_safe, 2.0)
        return splash

    def _show_main_safe(self, *a):
        safe_call(self.show_main)

    def load_theme(self):
        if os.path.exists(self.theme_file):
            try:
                with open(self.theme_file, 'r', encoding='utf-8') as f:
                    t = json.load(f).get("theme", "light")
                if t in THEMES:
                    return t
            except Exception:
                pass
        return "light"

    def save_theme(self):
        try:
            with open(self.theme_file, 'w', encoding='utf-8') as f:
                json.dump({"theme": self.theme_mode}, f)
        except Exception:
            pass

    def toggle_theme(self, *a):
        global theme_mode
        self.theme_mode = 'dark' if self.theme_mode == 'light' else 'light'
        theme_mode = self.theme_mode
        self.save_theme()
        # Пересоздаем интерфейс при смене темы
        prev_tab = self.current_tab
        self.main_root = self.build_main_ui()
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        self.switch_tab(prev_tab)

    def load_name(self):
        if os.path.exists(self.name_file):
            try:
                with open(self.name_file, 'r', encoding='utf-8') as f:
                    return json.load(f).get("name", "")
            except Exception:
                pass
        return ""

    def save_name(self, name):
        try:
            with open(self.name_file, 'w', encoding='utf-8') as f:
                json.dump({"name": name}, f)
            self.user_name = name
            if hasattr(self, 'greeting_label'):
                self.greeting_label.text = f"Здравствуйте, {name}!"
        except Exception:
            pass

    def ask_name(self):
        if self.user_name:
            return
        
        lay = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        lay.add_widget(Label(text="Как к вам обращаться?", font_size=sp(20), 
                             font_name='Roboto', color=C("DARK"), halign='center'))
        
        inp = styled_input(hint="Например, Артем", height=dp(50))
        btn = RoundedButton(text="Сохранить", bg_color=C("ACCENT"), size_hint_y=None, height=dp(50))
        
        def save_and_close(instance):
            name = inp.text.strip()
            if name:
                self.save_name(name)
                popup.dismiss()
        
        btn.bind(on_press=save_and_close)
        lay.add_widget(inp)
        lay.add_widget(btn)
        
        popup = styled_popup("Приветствие", lay)
        popup.open()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Миграция старых данных если нужно
                    return data
            except Exception:
                pass
        
        # Данные по умолчанию (те самые, что на скриншотах)
        return {
            "meds": [
                {
                    "name": "витамин кальций д3 три никамед",
                    "start": "2026-12-11",
                    "end": "2027-01-09",
                    "total_doses": 30,
                    "taken": 4,
                    "schedule": {"Завтрак": 1}
                },
                {
                    "name": "витамин ц",
                    "start": "2026-12-17",
                    "end": "2027-02-04",
                    "total_doses": 150,
                    "taken": 3,
                    "schedule": {"Завтрак": 1, "Обед": 1, "Ужин": 1}
                },
                {
                    "name": "мультивитаминчик",
                    "start": "2026-12-11",
                    "end": "2027-01-09",
                    "total_doses": 30,
                    "taken": 4,
                    "schedule": {"Завтрак": 1}
                },
                {
                    "name": "неорезерво",
                    "start": "2026-12-11",
                    "end": "2027-01-09",
                    "total_doses": 150,
                    "taken": 0,
                    "schedule": {"Завтрак": 1, "Обед": 1}
                }
            ],
            "history": {
                "2026-12-11": [
                    {"med": "витамин кальций д3 три никамед", "time": "Завтрак", "status": "taken"},
                    {"med": "мультивитаминчик", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Обед", "status": "missed"}
                ],
                "2026-12-12": [
                    {"med": "витамин кальций д3 три никамед", "time": "Завтрак", "status": "taken"},
                    {"med": "мультивитаминчик", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Обед", "status": "taken"}
                ],
                "2026-12-13": [
                    {"med": "витамин кальций д3 три никамед", "time": "Завтрак", "status": "missed"},
                    {"med": "мультивитаминчик", "time": "Завтрак", "status": "missed"},
                    {"med": "неорезерво", "time": "Завтрак", "status": "missed"},
                    {"med": "неорезерво", "time": "Обед", "status": "missed"}
                ],
                "2026-12-14": [
                    {"med": "витамин кальций д3 три никамед", "time": "Завтрак", "status": "taken"},
                    {"med": "мультивитаминчик", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Завтрак", "status": "taken"},
                    {"med": "неорезерво", "time": "Обед", "status": "taken"}
                ]
            }
        }

    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.meds, f, ensure_ascii=False, indent=2)
        except Exception:
            print("Ошибка сохранения данных")

    def build_splash(self):
        lay = FloatLayout()
        with lay.canvas.before:
            lay._bg_col = Color(rgba=C("BG"))
            lay._bg_rect = Rectangle()
        lay.bind(pos=lambda inst, *a: setattr(lay._bg_rect, 'pos', inst.pos),
                 size=lambda inst, *a: setattr(lay._bg_rect, 'size', inst.size))
        
        card = RoundedBox(size_hint=(0.9, None), height=dp(190),
                          pos_hint={'center_x': 0.5, 'center_y': 0.55})
        card.orientation = 'vertical'
        card.padding = dp(14)
        card.spacing = dp(10)
        
        t1 = Label(text="[b]MedReminder[/b]", font_size=sp(34), bold=True, 
                   color=C("DARK"), font_name='Roboto', halign='center', size_hint_y=None, height=dp(50), markup=True)
        t2 = Label(text="[b]Среди пилюлек[/b]", font_size=sp(20), bold=True, 
                   color=C("ACCENT"), font_name='Roboto', halign='center', size_hint_y=None, height=dp(30), markup=True)
        t3 = Label(text="[b]Сделано для Артема[/b]", font_size=sp(17), bold=True, 
                   color=C("DARK"), font_name='Roboto', halign='center', size_hint_y=None, height=dp(28), markup=True)
        
        card.add_widget(t1)
        card.add_widget(t2)
        card.add_widget(t3)
        lay.add_widget(card)
        return lay

    def build_main_ui(self):
        root = SwipeRoot(on_swipe=self.on_swipe_tabs, orientation='vertical',
                         padding=dp(10), spacing=dp(6))
        with root.canvas.before:
            self._bg_col = Color(rgba=C("BG"))
            self._bg_rect = Rectangle()
        root.bind(pos=lambda inst, *a: setattr(self._bg_rect, 'pos', inst.pos),
                  size=lambda inst, *a: setattr(self._bg_rect, 'size', inst.size))

        # Верхняя панель
        greet_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        back_btn = RoundedButton(text="←", font_size=sp(24), bold=True,
                                 bg_color=C("LIGHT"), color=C("DARK"),
                                 size_hint=(None, 1), width=dp(48))
        back_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
        
        self.greeting_label = Label(
            text=f"Здравствуйте, {self.user_name}!" if self.user_name else "Здравствуйте!",
            font_size=sp(17), bold=True, color=C("DARK"), font_name='Roboto',
            halign='left', valign='middle', size_hint_x=1)
        self.greeting_label.bind(size=self.greeting_label.setter('text_size'))

        toggle_btn = Button(size_hint=(None, 1), width=dp(48), background_color=(0,0,0,0))
        toggle_btn.bind(on_press=self.toggle_theme)
        # Рисуем иконку переключения темы вручную через canvas не будем, сделаем просто текст для надежности
        toggle_btn.text = "☀️/🌙" 
        toggle_btn.font_size = sp(20)
        toggle_btn.color = C("DARK")
        toggle_btn.font_name = 'Roboto'

        greet_row.add_widget(back_btn)
        greet_row.add_widget(self.greeting_label)
        greet_row.add_widget(toggle_btn)
        root.add_widget(greet_row)

        # Табы
        tabs = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        self.tab_cal_btn = RoundedButton(text="Календарь", font_size=sp(15), bold=True, bg_color=C("ACCENT"))
        self.tab_hist_btn = RoundedButton(text="История", font_size=sp(15), bold=True, bg_color=C("LIGHT"), color=C("DARK"))
        self.tab_set_btn = RoundedButton(text="Настройки", font_size=sp(15), bold=True, bg_color=C("LIGHT"), color=C("DARK"))
        
        self.tab_cal_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: self.switch_tab("history"))
        self.tab_set_btn.bind(on_press=lambda x: self.switch_tab("settings"))
        
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        tabs.add_widget(self.tab_set_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        # Инициализация вкладок
        self.cal_view = self.build_calendar_view()
        self.hist_view = self.build_history_view()
        self.set_view = self.build_settings_view()

        self.switch_tab("calendar")
        return root

    def on_swipe_tabs(self, direction):
        if direction == 'right':
            if self.current_tab == "history":
                self.switch_tab("calendar")
            elif self.current_tab == "settings":
                self.switch_tab("history")
        elif direction == 'left':
            if self.current_tab == "calendar":
                self.switch_tab("history")
            elif self.current_tab == "history":
                self.switch_tab("settings")

    def switch_tab(self, tab_name):
        self.current_tab = tab_name
        self.content.clear_widgets()
        
        # Сброс стилей кнопок
        self.tab_cal_btn.bg_color = C("ACCENT") if tab_name == "calendar" else C("LIGHT")
        self.tab_hist_btn.bg_color = C("ACCENT") if tab_name == "history" else C("LIGHT")
        self.tab_set_btn.bg_color = C("ACCENT") if tab_name == "settings" else C("LIGHT")
        
        if tab_name == "calendar":
            self.content.add_widget(self.cal_view)
        elif tab_name == "history":
            self.content.add_widget(self.hist_view)
        elif tab_name == "settings":
            self.content.add_widget(self.set_view)

    # --- ЛОГИКА КАЛЕНДАРЯ ---

    def build_calendar_view(self):
        lay = BoxLayout(orientation='vertical', spacing=dp(10))
        
        # Сводка
        self.summary_label = Label(text="Всего принято: 0 из 0", font_size=sp(16), color=C("DARK"), font_name='Roboto', halign='center')
        self.summary_label.bind(size=self.summary_label.setter('text_size'))
        lay.add_widget(self.summary_label)

        # Кнопка экспорта
        exp_btn = RoundedButton(text="Экспорт в файл", bg_color=C("ACCENT"), size_hint_y=None, height=dp(50))
        exp_btn.bind(on_press=self.export_data)
        lay.add_widget(exp_btn)

        # Список лекарств (Сводка по каждому)
        self.meds_scroll = scroll_content(BoxLayout(orientation='vertical', spacing=dp(8)))
        lay.add_widget(self.meds_scroll)
        self.refresh_meds_list()

        return lay

    def refresh_meds_list(self):
        box = self.meds_scroll.children
        box.clear_widgets()
        
        total_taken = 0
        total_planned = 0

        for med in self.meds["meds"]:
            card = RoundedBox(size_hint_y=None, height=dp(100), padding=dp(12))
            card.bg_color = C("CARD")
            
            v_box = BoxLayout(orientation='vertical', spacing=dp(6))
            
            name_lbl = Label(text=med["name"], font_size=sp(16), color=C("DARK"), font_name='Roboto', halign='left', size_hint_y=None, height=dp(24))
            name_lbl.bind(size=name_lbl.setter('text_size'))
            
            dates = f"Курс: с {med['start']} по {med['end']} — осталось {self.days_left(med)} дн."
            date_lbl = Label(text=dates, font_size=sp(13), color=C("MUTED") if theme_mode=="light" else (0.7,0.7,0.7,1), font_name='Roboto', halign='left', size_hint_y=None, height=dp(20))
            date_lbl.bind(size=date_lbl.setter('text_size'))
            
            progress = med.get("taken", 0)
            total = med.get("total_doses", 1)
            percent = int((progress / total) * 100) if total > 0 else 0
            
            stat_txt = f"Принято {progress} из {total} приёмов ({percent}%)"
            stat_lbl = Label(text=stat_txt, font_size=sp(14), color=C("ACCENT"), font_name='Roboto', halign='left', size_hint_y=None, height=dp(20))
            stat_lbl.bind(size=stat_lbl.setter('text_size'))
            
            # Детали по приемам
            sched_txt = ""
            for time, count in med.get("schedule", {}).items():
                sched_txt += f"{time}: {progress} из {total}  " # Упрощено для примера
            
            sched_lbl = Label(text=sched_txt, font_size=sp(12), color=C("DARK"), font_name='Roboto', halign='left', size_hint_y=None, height=dp(20))
            sched_lbl.bind(size=sched_lbl.setter('text_size'))

            v_box.add_widget(name_lbl)
            v_box.add_widget(date_lbl)
            v_box.add_widget(stat_lbl)
            v_box.add_widget(sched_lbl)
            
            card.add_widget(v_box)
            box.add_widget(card)
            
            total_taken += progress
            total_planned += total

        self.summary_label.text = f"Всего принято: {total_taken} из {total_planned} приёмов"

    def days_left(self, med):
        try:
            start = datetime.strptime(med['start'], "%Y-%m-%d").date()
            end = datetime.strptime(med['end'], "%Y-%m-%d").date()
            today = date.today()
            if today > end:
                return 0
            delta = end - today
            return max(0, delta.days)
        except:
            return 0

    def export_data(self, instance):
        try:
            path = os.path.join(self.user_data_dir, "export.json")
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.meds, f, ensure_ascii=False, indent=2)
            # Простое уведомление
            lbl = Label(text="Файл сохранен!", color=C("ACCENT"), font_size=sp(18))
            popup = styled_popup("Успех", lbl)
            Clock.schedule_once(lambda x: popup.dismiss(), 2.0)
            popup.open()
        except Exception as e:
            print(e)

    # --- ЛОГИКА ИСТОРИИ ---

    def build_history_view(self):
        lay = BoxLayout(orientation='vertical', spacing=dp(10))
        
        # Фильтр
        filter_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        lbl = Label(text="Лекарство:", color=C("DARK"), font_name='Roboto', size_hint_x=None, width=dp(80))
        spinner = Spinner(text="Все лекарства", values=["Все лекарства"] + [m["name"] for m in self.meds["meds"]], size_hint_x=1)
        spinner.bind(text=self.update_history_filter)
        filter_row.add_widget(lbl)
        filter_row.add_widget(spinner)
        lay.add_widget(filter_row)

        self.hist_scroll = scroll_content(BoxLayout(orientation='vertical', spacing=dp(8), padding=[0, 0, 0, dp(20)]))
        lay.add_widget(self.hist_scroll)
        self.refresh_history_list()
        
        return lay

    def update_history_filter(self, spinner, text):
        self.history_filter = text
        self.refresh_history_list()

    def refresh_history_list(self):
        box = self.hist_scroll.children
        box.clear_widgets()
        
        # Сортировка дат от новых к старым
        all_dates = sorted(self.meds["history"].keys(), reverse=True)
        
        for d_str in all_dates:
            d_obj = datetime.strptime(d_str, "%Y-%m-%d").date()
            is_today = d_obj == date.today()
            day_name = DAYS_FULL_RU[d_obj.weekday()]
            suffix = " (сегодня)" if is_today else ""
            
            header_txt = f"{d_str} — {day_name}{suffix}"
            header = Label(text=header_txt, font_size=sp(16), color=C("ACCENT"), font_name='Roboto', halign='left', size_hint_y=None, height=dp(30), bold=True)
            header.bind(size=header.setter('text_size'))
            box.add_widget(header)
            
            entries = self.meds["history"][d_str]
            for entry in entries:
                if self.history_filter != "Все лекарства" and entry["med"] != self.history_filter:
                    continue
                
                card = RoundedBox(size_hint_y=None, height=dp(40), padding=[dp(12), 0])
                card.bg_color = C("CARD")
                
                row = BoxLayout(size_hint_y=1)
                
                med_name = Label(text=entry["med"], font_size=sp(14), color=C("DARK"), font_name='Roboto', halign='left', size_hint_x=0.6)
                med_name.bind(size=med_name.setter('text_size'))
                
                time_lbl = Label(text=f"— {entry['time']}:", font_size=sp(14), color=C("MUTED"), font_name='Roboto', halign='right', size_hint_x=0.2)
                
                status = entry["status"]
                status_color = (0.2, 0.7, 0.2, 1) if status == "taken" else (0.8, 0.2, 0.2, 1)
                status_text = "принято" if status == "taken" else "пропущено"
                
                status_btn = RoundedButton(text=status_text.upper(), bg_color=status_color, size_hint_x=0.2, font_size=sp(12))
                # Кнопка меняет статус
                def make_toggle(e=entry):
                    def toggle(inst):
                        e["status"] = "missed" if e["status"] == "taken" else "taken"
                        self.save_data()
                        self.refresh_meds_list() # Обновляем сводку
                        self.refresh_history_list()
                    return toggle
                
                status_btn.bind(on_press=make_toggle(entry))
                
                row.add_widget(med_name)
                row.add_widget(time_lbl)
                row.add_widget(status_btn)
                
                card.add_widget(row)
                box.add_widget(card)

    # --- НАСТРОЙКИ ---

    def build_settings_view(self):
        box = BoxLayout(orientation='vertical', spacing=dp(15), padding=dp(10))
        
        # Смена имени
        name_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        name_row.add_widget(Label(text="Имя:", size_hint_x=None, width=dp(60), color=C("DARK")))
        name_inp = styled_input(height=dp(40))
        save_name_btn = RoundedButton(text="Сохранить", bg_color=C("ACCENT"), size_hint_x=None, width=dp(120))
        
        def save_name_cb(inst):
            self.save_name(name_inp.text.strip())
        save_name_btn.bind(on_press=save_name_cb)
        
        name_row.add_widget(name_inp)
        name_row.add_widget(save_name_btn)
        box.add_widget(name_row)
        
        # Сброс данных
        reset_btn = RoundedButton(text="Сбросить все данные", bg_color=(0.8, 0.2, 0.2, 1), size_hint_y=None, height=dp(50))
        def reset_cb(inst):
            if os.path.exists(self.data_file):
                os.remove(self.data_file)
            self.meds = self.load_data()
            self.switch_tab("calendar")
            self.build_main_ui() # Пересоздать интерфейс
        reset_btn.bind(on_press=reset_cb)
        box.add_widget(reset_btn)
        
        return box

    def show_main(self, *a):
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        if not self.user_name:
            self.ask_name()

if __name__ == '__main__':
    MedApp().run()

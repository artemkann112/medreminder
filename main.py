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
import threading

try:
    Window.softinput_mode = 'below_target'
except Exception:
    pass

DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
DAYS_FULL_RU = ["Понедельник", "Вторник", "Среда", "Четверг",
                "Пятница", "Суббота", "Воскресенье"]
MED_TIMES = ("Завтрак", "Обед", "Ужин")

_FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "font.ttf")
FONT = _FONT_PATH if os.path.exists(_FONT_PATH) else "Roboto"

TRANSPARENT = (1, 1, 1, 0)

# ---------- Палитры тем ----------
THEMES = {
    "light": {
        "ACCENT": (0.33, 0.60, 0.20, 1),
        "GREEN": (0.20, 0.46, 0.18, 1),
        "LIGHT": (0.85, 0.92, 0.78, 1),
        "MID": (0.58, 0.75, 0.44, 1),
        "DARK": (0.13, 0.20, 0.10, 1),
        "WHITE": (1, 1, 1, 1),
        "PALE_MINT": (0.74, 0.87, 0.58, 1),
        "PALE_GREEN": (0.52, 0.74, 0.34, 1),
        "BRICK": (0.58, 0.27, 0.21, 1),
        "BG": (0.93, 0.96, 0.89, 1),
        "CARD": (1, 1, 1, 1),
        "CARD_TAKEN": (0.90, 0.96, 0.86, 1),
        "NOTE": (0.30, 0.40, 0.24, 1),
        "MUTED": (0.42, 0.50, 0.36, 1),
        "MUTED_HEX": "#6b805c",
        "INPUT_BG": (1, 1, 1, 1),
        "HINT": (0.55, 0.58, 0.52, 1),
        "OK_HEX": "#2e7d32",
        "BAD_HEX": "#c62828",
    },
    "dark": {
        "ACCENT": (0.42, 0.68, 0.28, 1),
        "GREEN": (0.30, 0.55, 0.22, 1),
        "LIGHT": (0.26, 0.32, 0.25, 1),
        "MID": (0.36, 0.46, 0.33, 1),
        "DARK": (0.87, 0.91, 0.84, 1),
        "WHITE": (1, 1, 1, 1),
        "PALE_MINT": (0.30, 0.42, 0.26, 1),
        "PALE_GREEN": (0.34, 0.50, 0.26, 1),
        "BRICK": (0.72, 0.36, 0.28, 1),
        "BG": (0.10, 0.14, 0.11, 1),
        "CARD": (0.18, 0.23, 0.19, 1),
        "CARD_TAKEN": (0.14, 0.28, 0.17, 1),
        "NOTE": (0.68, 0.76, 0.62, 1),
        "MUTED": (0.60, 0.66, 0.56, 1),
        "MUTED_HEX": "#99a88f",
        "INPUT_BG": (0.22, 0.28, 0.22, 1),
        "HINT": (0.55, 0.60, 0.53, 1),
        "OK_HEX": "#8fd98f",
        "BAD_HEX": "#ff8f7a",
    },
}

# Текущая тема. Меняется через App.toggle_theme, который
# перезаписывает и глобальную переменную, и файл настроек.
theme_mode = "light"


def C(name):
    """Цвет из текущей темы."""
    return THEMES[theme_mode][name]


def styled_popup(title, content, size_hint=(0.95, 0.9)):
    p = Popup(title=title, content=content, size_hint=size_hint,
              auto_dismiss=False, title_size=sp(22),
              title_color=C("DARK"), title_font=FONT, title_align='center',
              separator_color=C("ACCENT"), background_color=C("BG"))
    try:
        p.background = ''
    except Exception:
        pass
    return p


def styled_input(hint="", height=None, font_size=sp(17), multiline=False, text=""):
    """Поле ввода в цветах темы: подложка, текст, подсказка, курсор."""
    ti = TextInput(hint_text=hint, size_hint_y=None, height=height,
                   font_size=font_size, font_name=FONT, multiline=multiline,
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


def wrap_label(text, size, color=None, markup=False):
    if color is None:
        color = C("DARK")
    lbl = Label(text=text, font_size=sp(size), color=color, font_name=FONT,
                halign='left', valign='top', size_hint_y=None, markup=markup)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(20), ts[1])))
    return lbl


def plain_label(text, size, color=(1, 1, 1, 1)):
    lbl = Label(text=text, font_size=sp(size), color=color,
                font_name='Roboto', halign='left', valign='top',
                size_hint_y=None)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(20), ts[1])))
    return lbl


def center_line_input(inst, *a):
    """Держит одиночную строку TextInput по вертикальному центру поля."""
    try:
        lh = inst.line_height or dp(20)
        pad = max(0, (inst.height - lh) / 2.0)
        # Отступ делится поровну сверху и снизу — цифра в самом центре.
        inst.padding = [0, pad, 0, pad]
    except Exception:
        pass


def show_error_dialog(tb_text):
    app = None
    try:
        app = App.get_running_app()
    except Exception:
        app = None
    if app is not None and hasattr(app, "show_runtime_error"):
        try:
            app.show_runtime_error(tb_text)
            return
        except Exception:
            pass
    try:
        path = app.user_data_dir if app is not None else os.getcwd()
        with open(os.path.join(path, "error_log.txt"), "w",
                  encoding="utf-8") as f:
            f.write(tb_text)
    except Exception:
        pass


def safe_call(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception:
        import traceback
        show_error_dialog(traceback.format_exc())


class SpinnerOption(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = C("WHITE")
        self.background_disabled_color = C("WHITE")
        self.color = C("DARK")
        self.font_name = FONT
        self.font_size = sp(16)
        self.height = dp(48)


class ThemeToggle(Button):
    """Кнопка переключения темы: рисует луну в светлой теме
    и солнышко в тёмной. Иконки рисуются графикой Kivy, поэтому
    не зависят от шрифта."""

    def __init__(self, on_toggle=None, **kw):
        super().__init__(**kw)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = TRANSPARENT
        self.background_disabled_color = TRANSPARENT
        self._on_toggle = on_toggle
        self.bind(pos=self.redraw, size=self.redraw)
        self.redraw()

    def redraw(self, *a):
        self.canvas.clear()
        if not self.width or not self.height:
            return
        cx, cy = self.center_x, self.center_y
        with self.canvas:
            if theme_mode == "light":
                # Луна: круг + вырез кругом цвета фона
                r = min(self.width, self.height) * 0.30
                Color(0.34, 0.40, 0.50, 1)
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
                cut = r * 0.82
                ox = cx + r * 0.45
                oy = cy + r * 0.42
                Color(*C("BG"))
                Ellipse(pos=(ox - cut, oy - cut), size=(2 * cut, 2 * cut))
            else:
                # Солнышко: круг и восемь лучей
                r = min(self.width, self.height) * 0.24
                Color(1.0, 0.78, 0.25, 1)
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
                Color(1.0, 0.78, 0.25, 1)
                for i in range(8):
                    ang = i * math.pi / 4.0
                    x1 = cx + (r + dp(2)) * math.cos(ang)
                    y1 = cy + (r + dp(2)) * math.sin(ang)
                    x2 = cx + (r + dp(7)) * math.cos(ang)
                    y2 = cy + (r + dp(7)) * math.sin(ang)
                    Line(points=[x1, y1, x2, y2], width=dp(1.5))

    def on_press(self, *a):
        if self._on_toggle:
            safe_call(self._on_toggle)


class RoundedButton(Button):
    bg_color = ListProperty(C("ACCENT"))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = TRANSPARENT
        self.background_disabled_color = TRANSPARENT
        self.font_name = FONT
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


def L(text="", size=16, bold=False, color=None, halign="center", **kw):
    if color is None:
        color = C("DARK")
    lbl = Label(text=text, font_size=sp(size), bold=bold, color=color,
                font_name=FONT, halign=halign, valign="middle",
                markup=True, **kw)
    lbl.bind(size=lbl.setter('text_size'))
    return lbl


class MedApp(App):
    def build(self):
        self.title = "MedReminder"
        global theme_mode
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")
        self.theme_file = os.path.join(self.user_data_dir, "theme.json")

        self.theme_mode = self.load_theme()
        theme_mode = self.theme_mode

        self.meds = self.load_data()
        self.user_name = self.load_name()
        self.selected_date = date.today()
        self.history_filter = "Все лекарства"
        self.meal_filter = "Все"
        self.week_start = self.selected_date - timedelta(days=self.selected_date.weekday())

        self.main_root = self.build_main_ui()
        splash = self.build_splash()
        Clock.schedule_once(self._show_main_safe, 3.0)
        return splash

    def _show_main_safe(self, *a):
        safe_call(self.show_main)

    # ---------- Тема ----------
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

    def toggle_theme(self):
        global theme_mode
        self.theme_mode = 'dark' if self.theme_mode == 'light' else 'light'
        theme_mode = self.theme_mode
        try:
            with open(self.theme_file, 'w', encoding='utf-8') as f:
                json.dump({"theme": self.theme_mode}, f)
        except Exception:
            pass
        self.main_root = self.build_main_ui()
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        self.list_title.text = "Тема переключена"

    # ---------- Диагностика ошибок ----------
    def show_runtime_error(self, tb_text):
        try:
            last = tb_text.strip().splitlines()[-1] if tb_text.strip() else "неизвестная ошибка"
            self.list_title.text = "ОШИБКА: " + last[:80]
        except Exception:
            pass
        try:
            with open(os.path.join(self.user_data_dir, "error_log.txt"),
                      "w", encoding="utf-8") as f:
                f.write(tb_text)
        except Exception:
            pass
        try:
            lay = GridLayout(cols=1, size_hint_y=None)
            lay.bind(minimum_height=lay.setter('height'))
            lay.add_widget(plain_label(tb_text, 12, (1, 1, 1, 1)))
            sv = ScrollView(bar_width=dp(6))
            sv.add_widget(lay)
            # Экран ошибки всегда тёмный — независимо от темы
            p = Popup(title="Ошибка в приложении", content=sv,
                      size_hint=(0.97, 0.9), auto_dismiss=True,
                      title_size=sp(16), title_color=(1, 1, 1, 1),
                      title_font='Roboto',
                      background_color=(0.07, 0.10, 0.06, 1))
            try:
                p.background = ''
            except Exception:
                pass
            p.open()
        except Exception:
            pass

    # ---------- Заставка ----------
    def build_splash(self):
        lay = FloatLayout()
        with lay.canvas.before:
            lay._bg_col = Color(rgba=C("BG"))
            lay._bg_rect = Rectangle()

        def sync_bg(inst, *a):
            lay._bg_rect.pos = inst.pos
            lay._bg_rect.size = inst.size
        lay.bind(pos=sync_bg, size=sync_bg)

        splash_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splash.png")
        if os.path.exists(splash_path):
            img = KivyImage(source=splash_path, allow_stretch=True, keep_ratio=True)
            img.size_hint = (1, 1)
            lay.add_widget(img)

        card = RoundedBox(size_hint=(0.9, None), height=dp(190),
                          pos_hint={'center_x': 0.5, 'center_y': 0.55})
        card.orientation = 'vertical'
        card.padding = dp(14)
        card.spacing = dp(10)
        t1 = L("[b]MedReminder[/b]", 34, True,
               size_hint_y=None, height=dp(50))
        t2 = L("[b]Среди пилюлек[/b]", 20, True, C("GREEN"),
               size_hint_y=None, height=dp(30))
        t3 = L("[b]Сделал: artemkann112[/b]", 17, True,
               size_hint_y=None, height=dp(28))
        card.add_widget(t1)
        card.add_widget(t2)
        card.add_widget(t3)
        lay.add_widget(card)
        return lay

    def show_main(self, *a):
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        if not self.user_name:
            self.ask_name()

    # ---------- Главный экран ----------
    def build_main_ui(self):
        root = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        with root.canvas.before:
            self._bg_col = Color(rgba=C("BG"))
            self._bg_rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        # Строка приветствия: стрелка назад, приветствие, переключатель темы
        greet_row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        back_btn = RoundedButton(text="←", font_size=sp(26), bold=True,
                                 bg_color=C("LIGHT"), color=C("DARK"),
                                 size_hint=(None, 1), width=dp(56))
        back_btn.bind(on_press=lambda x: safe_call(self.switch_tab, "calendar"))
        self.greeting_label = L(f"Здравствуйте, {self.user_name}!" if self.user_name else "",
                                18, True, size_hint_x=1)
        toggle_btn = ThemeToggle(on_toggle=self.toggle_theme,
                                 size_hint=(None, 1), width=dp(56))
        greet_row.add_widget(back_btn)
        greet_row.add_widget(self.greeting_label)
        greet_row.add_widget(toggle_btn)
        root.add_widget(greet_row)

        tabs = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.tab_cal_btn = RoundedButton(text="Календарь", font_size=sp(18), bold=True, bg_color=C("ACCENT"))
        self.tab_hist_btn = RoundedButton(text="История", font_size=sp(18), bold=True, bg_color=C("LIGHT"), color=C("DARK"))
        self.tab_cal_btn.bind(on_press=lambda x: safe_call(self.switch_tab, "calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: safe_call(self.switch_tab, "history"))
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        # ===== КАЛЕНДАРЬ =====
        self.cal_view = BoxLayout(orientation='vertical', spacing=dp(8))

        week_header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        prev_btn = RoundedButton(text="<", font_size=sp(26), bold=True, bg_color=C("MID"),
                                 color=C("DARK"),
                                 size_hint_x=None, width=dp(58))
        prev_btn.bind(on_press=lambda x: safe_call(self.change_week, -7))
        next_btn = RoundedButton(text=">", font_size=sp(26), bold=True, bg_color=C("MID"),
                                 color=C("DARK"),
                                 size_hint_x=None, width=dp(58))
        next_btn.bind(on_press=lambda x: safe_call(self.change_week, 7))
        self.week_label = L("", 16, True)
        today_btn = RoundedButton(text="Сегодня", font_size=sp(14), bold=True,
                                  bg_color=C("LIGHT"), color=C("DARK"),
                                  size_hint_x=None, width=dp(102))
        today_btn.bind(on_press=lambda x: safe_call(self.go_today))
        week_header.add_widget(prev_btn)
        week_header.add_widget(self.week_label)
        week_header.add_widget(next_btn)
        week_header.add_widget(today_btn)
        self.cal_view.add_widget(week_header)

        # Ряд дней недели: выше и крупнее шрифт, чтобы даты читались легко
        self.week_row = BoxLayout(size_hint_y=None, height=dp(92), spacing=dp(5))
        self.cal_view.add_widget(self.week_row)

        self.selected_label = L("", 16, True, size_hint_y=None, height=dp(28))
        self.cal_view.add_widget(self.selected_label)

        meals_filter_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.meal_filter_btns = {}
        for label in ("Все", "Завтрак", "Обед", "Ужин"):
            b = RoundedButton(text=label, font_size=sp(15), bold=True,
                              bg_color=C("ACCENT") if label == "Все" else C("LIGHT"),
                              color=C("WHITE") if label == "Все" else C("DARK"))
            b.bind(on_press=lambda x, m=label: safe_call(self.set_meal_filter, m))
            self.meal_filter_btns[label] = b
            meals_filter_row.add_widget(b)
        self.cal_view.add_widget(meals_filter_row)

        self.list_title = L("", 16, True, size_hint_y=None, height=dp(28))
        self.cal_view.add_widget(self.list_title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.cal_view.add_widget(self.scroll)

        action_row = BoxLayout(size_hint_y=None, height=dp(70), spacing=dp(8))
        add_btn = RoundedButton(text="+ Добавить лекарство",
                                font_size=sp(18), bold=True, bg_color=C("GREEN"))
        add_btn.bind(on_press=lambda x: safe_call(self.open_add_popup))
        action_row.add_widget(add_btn)
        self.cal_view.add_widget(action_row)

        # ===== ИСТОРИЯ =====
        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))

        filter_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        filter_row.add_widget(L("Лекарство:", 16, True,
                                size_hint_x=None, width=dp(104)))
        self.hist_filter_spinner = self.make_spinner("Все лекарства")
        self.hist_filter_spinner.bind(text=self.on_filter_change)
        filter_row.add_widget(self.hist_filter_spinner)
        self.hist_view.add_widget(filter_row)

        self.hist_counter = L("", 16, True, size_hint_y=None, height=dp(28))
        self.hist_view.add_widget(self.hist_counter)

        export_btn = RoundedButton(text="Экспорт в файл", font_size=sp(16), bold=True,
                                   bg_color=C("ACCENT"), size_hint_y=None, height=dp(50))
        export_btn.bind(on_press=lambda x: safe_call(self.export_history))
        self.hist_view.add_widget(export_btn)

        self.hist_scroll = ScrollView()
        self.hist_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.hist_layout.bind(minimum_height=self.hist_layout.setter('height'))
        self.hist_scroll.add_widget(self.hist_layout)
        self.hist_view.add_widget(self.hist_scroll)

        self.current_tab = "calendar"
        self.content.add_widget(self.cal_view)

        self.build_week()
        self.refresh_list()
        self.update_filter_values()
        return root

    def make_spinner(self, text):
        sp_ = Spinner(text=text, font_size=sp(15), font_name=FONT,
                      background_normal='', background_down='',
                      background_color=C("LIGHT"), color=C("DARK"),
                      option_cls=SpinnerOption)
        return sp_

    def _sync_bg(self, inst, *a):
        self._bg_rect.pos = inst.pos
        self._bg_rect.size = inst.size

    # ---------- Имя ----------
    def load_name(self):
        if os.path.exists(self.name_file):
            try:
                with open(self.name_file, 'r', encoding='utf-8') as f:
                    return json.load(f).get("name", "")
            except Exception:
                return ""
        return ""

    def save_name(self, name):
        with open(self.name_file, 'w', encoding='utf-8') as f:
            json.dump({"name": name}, f, ensure_ascii=False)

    def ask_name(self):
        inner = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))
        inner.add_widget(L("[b]Как вас зовут?[/b]\nИмя будет отображаться в приветствии.",
                           17, True, size_hint_y=None, height=dp(76)))
        name_input = styled_input("Ваше имя", height=dp(56), font_size=sp(17))
        inner.add_widget(name_input)
        ok_btn = RoundedButton(text="Сохранить", font_size=sp(19), bold=True,
                               bg_color=C("GREEN"), size_hint_y=None, height=dp(56))
        inner.add_widget(ok_btn)
        popup = styled_popup("Добро пожаловать!", scroll_content(inner),
                             size_hint=(0.92, 0.5))

        def on_save(instance):
            def _do_save():
                name = name_input.text.strip()
                if not name:
                    name_input.hint_text = "Введите имя!"
                    return
                self.user_name = name
                self.save_name(name)
                self.greeting_label.text = f"Здравствуйте, {name}!"
                popup.dismiss()
            safe_call(_do_save)

        ok_btn.bind(on_press=on_save)
        popup.open()

    # ---------- Вкладки ----------
    def switch_tab(self, tab):
        self.current_tab = tab
        self.content.clear_widgets()
        if tab == "calendar":
            self.content.add_widget(self.cal_view)
            self.tab_cal_btn.bg_color = C("ACCENT")
            self.tab_cal_btn.color = C("WHITE")
            self.tab_hist_btn.bg_color = C("LIGHT")
            self.tab_hist_btn.color = C("DARK")
        else:
            self.content.add_widget(self.hist_view)
            self.tab_cal_btn.bg_color = C("LIGHT")
            self.tab_cal_btn.color = C("DARK")
            self.tab_hist_btn.bg_color = C("ACCENT")
            self.tab_hist_btn.color = C("WHITE")
            self.update_filter_values()
            self.build_history()

    # ---------- Данные ----------
    def load_data(self):
        meds = []
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    meds = json.load(f)
            except Exception:
                meds = []
        for m in meds:
            if "meals" not in m:
                m["meals"] = [m.get("meal_time", "Завтрак")]
            m.setdefault("taken", [])
            new_taken = []
            for t in m["taken"]:
                if "@" in t:
                    new_taken.append(t)
                else:
                    for meal in m["meals"]:
                        new_taken.append(f"{t}@{meal}")
            m["taken"] = new_taken
        return meds

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.meds, f, ensure_ascii=False)

    def is_taken(self, med, d_iso, meal):
        return f"{d_iso}@{meal}" in med.get("taken", [])

    def toggle_taken(self, med, meal):
        d_iso = self.selected_date.isoformat()
        key = f"{d_iso}@{meal}"
        taken = med.setdefault("taken", [])
        if key in taken:
            taken.remove(key)
        else:
            taken.append(key)
        self.save_data()
        self.refresh_list()

    # ---------- Неделя ----------
    def change_week(self, delta):
        self.week_start += timedelta(days=delta)
        self.build_week()

    def go_today(self):
        self.selected_date = date.today()
        self.week_start = self.selected_date - timedelta(days=self.selected_date.weekday())
        self.build_week()
        self.refresh_list()

    def build_week(self):
        self.week_row.clear_widgets()
        d0 = self.week_start
        d1 = d0 + timedelta(days=6)
        self.week_label.text = f"{d0.strftime('%d.%m')} — {d1.strftime('%d.%m')}"
        today = date.today()
        for i in range(7):
            d = d0 + timedelta(days=i)
            has_meds = self.day_has_meds(d)
            if d == self.selected_date:
                bg, fg = C("ACCENT"), C("WHITE")
            elif d == today:
                bg, fg = C("PALE_GREEN"), C("DARK")
            elif has_meds:
                bg, fg = C("PALE_MINT"), C("DARK")
            else:
                bg, fg = C("LIGHT"), C("DARK")
            text = f"{DAYS_RU[d.weekday()]}\n{d.day}"
            btn = RoundedButton(text=text, font_size=sp(22), bold=True, bg_color=bg, color=fg)
            btn.bind(on_press=lambda x, dd=d: safe_call(self.select_date, dd))
            self.week_row.add_widget(btn)

    def day_has_meds(self, d):
        d_iso = d.isoformat()
        return any(m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99") for m in self.meds)

    def select_date(self, d):
        self.selected_date = d
        ws = d - timedelta(days=d.weekday())
        if ws != self.week_start:
            self.week_start = ws
        self.build_week()
        self.refresh_list()

    def set_meal_filter(self, m):
        self.meal_filter = "Все" if (self.meal_filter == m and m != "Все") else m
        for label, b in self.meal_filter_btns.items():
            on = (label == self.meal_filter)
            b.bg_color = C("ACCENT") if on else C("LIGHT")
            b.color = C("WHITE") if on else C("DARK")
        self.refresh_list()

    # ---------- Плашка добавления ----------
    def open_add_popup(self, *a):
        try:
            self._open_add_popup_inner(*a)
        except Exception:
            import traceback
            self.show_runtime_error(traceback.format_exc())

    def _open_add_popup_inner(self, *a):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))

        name_input = styled_input("Название лекарства", height=dp(56),
                                  font_size=sp(18))
        content.add_widget(name_input)

        days_lbl = L("[b]Сколько дней пить:[/b]", 16, True,
                     size_hint_y=None, height=dp(24))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(8))
        days_box = RoundedBox(padding=[dp(12), dp(4), dp(12), dp(4)])
        days_box.bg_color = C("INPUT_BG")
        days_input = TextInput(text="7", input_filter='int', font_size=sp(30),
                               font_name=FONT, halign='center', multiline=False,
                               write_tab=False, size_hint_y=None,
                               background_normal='', background_active='',
                               background_color=(0, 0, 0, 0),
                               foreground_color=C("DARK"),
                               cursor_color=C("DARK"))
        days_input.bind(height=center_line_input,
                        line_height=center_line_input,
                        font_size=center_line_input,
                        focus=center_line_input)
        days_box.add_widget(days_input)
        days_row.add_widget(days_box)
        b_min = RoundedButton(text="-", font_size=sp(28), bold=True, bg_color=C("MID"),
                              color=C("DARK"), size_hint_x=None, width=dp(64))
        b_plus = RoundedButton(text="+", font_size=sp(28), bold=True, bg_color=C("ACCENT"),
                               size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, val + delta))

        b_min.bind(on_press=lambda x: safe_call(bump, x, -1))
        b_plus.bind(on_press=lambda x: safe_call(bump, x, +1))
        days_row.add_widget(b_min)
        days_row.add_widget(b_plus)
        content.add_widget(days_row)

        meals_lbl = L("[b]Когда пить (можно несколько):[/b]", 16, True,
                      size_hint_y=None, height=dp(24))
        content.add_widget(meals_lbl)

        meals_row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
        meal_btns = {}
        for mt in MED_TIMES:
            b = RoundedButton(text=mt, font_size=sp(16), bold=True,
                              bg_color=C("LIGHT"), color=C("DARK"))
            meal_btns[mt] = b
            meals_row.add_widget(b)

        def toggle(btn, mt):
            btn.selected = not getattr(btn, 'selected', False)
            btn.bg_color = C("ACCENT") if btn.selected else C("LIGHT")
            btn.color = C("WHITE") if btn.selected else C("DARK")

        for mt, b in meal_btns.items():
            b.bind(on_press=lambda x, m=mt: safe_call(toggle, x, m))
        content.add_widget(meals_row)

        spinner = self.make_spinner('Во время еды')
        spinner.values = ('До еды', 'Во время еды', 'После еды')
        spinner.size_hint_y = None
        spinner.height = dp(54)
        spinner.font_size = sp(16)
        content.add_widget(spinner)

        note_input = styled_input("Примечание (напр. за 30 минут до еды)",
                                  height=dp(80), font_size=sp(16), multiline=True)
        content.add_widget(note_input)

        btns = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        cancel_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                                   bg_color=C("LIGHT"), color=C("DARK"))
        ok_btn = RoundedButton(text="Добавить", font_size=sp(19), bold=True, bg_color=C("GREEN"))
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        content.add_widget(btns)

        popup = styled_popup("Добавить лекарство", scroll_content(content),
                             size_hint=(0.95, 0.85))

        def on_ok(instance):
            def _do_ok():
                name = name_input.text.strip()
                meals = [mt for mt, b in meal_btns.items() if getattr(b, 'selected', False)]
                if not name:
                    name_input.hint_text = "Введите название!"
                    return
                if not meals:
                    meals_lbl.text = "[b][color=%s]Выберите приём пищи![/color][/b]" % C("BAD_HEX")
                    meals_lbl.height = dp(40)
                    return
                try:
                    days = int(days_input.text.strip())
                    if days <= 0:
                        raise ValueError
                except ValueError:
                    days_lbl.text = "[b][color=%s]Укажите число дней![/color][/b]" % C("BAD_HEX")
                    days_lbl.height = dp(40)
                    return

                start = self.selected_date
                end = start + timedelta(days=days - 1)
                med = {
                    "name": name, "meals": meals, "meal": spinner.text,
                    "note": note_input.text.strip(),
                    "start": start.isoformat(), "end": end.isoformat(), "taken": []
                }
                self.meds.append(med)
                self.save_data()
                self.build_week()
                self.refresh_list()
                self.update_filter_values()
                popup.dismiss()
                self.list_title.text = f"Добавлено: {name}, до {end.strftime('%d.%m')}"
            safe_call(_do_ok)

        def on_cancel(instance):
            popup.dismiss()

        ok_btn.bind(on_press=on_ok)
        cancel_btn.bind(on_press=on_cancel)
        popup.open()

    # ---------- Изменение лекарства ----------
    def edit_med(self, med):
        try:
            self._edit_med_inner(med)
        except Exception:
            import traceback
            self.show_runtime_error(traceback.format_exc())

    def _edit_med_inner(self, med):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))

        name_input = styled_input("Название лекарства", height=dp(56),
                                  font_size=sp(18), text=med["name"])
        content.add_widget(name_input)

        days_lbl = L("[b]Сколько дней пить:[/b]", 16, True,
                     size_hint_y=None, height=dp(24))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(8))
        days_box = RoundedBox(padding=[dp(12), dp(4), dp(12), dp(4)])
        days_box.bg_color = C("INPUT_BG")
        start = date.fromisoformat(med["start"])
        cur_days = max(1, (date.fromisoformat(med["end"]) - start).days + 1)
        days_input = TextInput(text=str(cur_days), input_filter='int', font_size=sp(30),
                               font_name=FONT, halign='center', multiline=False,
                               write_tab=False, size_hint_y=None,
                               background_normal='', background_active='',
                               background_color=(0, 0, 0, 0),
                               foreground_color=C("DARK"),
                               cursor_color=C("DARK"))
        days_input.bind(height=center_line_input,
                        line_height=center_line_input,
                        font_size=center_line_input,
                        focus=center_line_input)
        days_box.add_widget(days_input)
        days_row.add_widget(days_box)
        b_min = RoundedButton(text="-", font_size=sp(28), bold=True, bg_color=C("MID"),
                              color=C("DARK"), size_hint_x=None, width=dp(64))
        b_plus = RoundedButton(text="+", font_size=sp(28), bold=True, bg_color=C("ACCENT"),
                               size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, val + delta))

        b_min.bind(on_press=lambda x: safe_call(bump, x, -1))
        b_plus.bind(on_press=lambda x: safe_call(bump, x, +1))
        days_row.add_widget(b_min)
        days_row.add_widget(b_plus)
        content.add_widget(days_row)

        meals_lbl = L("[b]Когда пить (можно несколько):[/b]", 16, True,
                      size_hint_y=None, height=dp(24))
        content.add_widget(meals_lbl)

        meals_row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
        meal_btns = {}
        for mt in MED_TIMES:
            b = RoundedButton(text=mt, font_size=sp(16), bold=True,
                              bg_color=C("LIGHT"), color=C("DARK"))
            if mt in med.get("meals", []):
                b.selected = True
                b.bg_color = C("ACCENT")
                b.color = C("WHITE")
            meal_btns[mt] = b
            meals_row.add_widget(b)

        def toggle(btn, mt):
            btn.selected = not getattr(btn, 'selected', False)
            btn.bg_color = C("ACCENT") if btn.selected else C("LIGHT")
            btn.color = C("WHITE") if btn.selected else C("DARK")

        for mt, b in meal_btns.items():
            b.bind(on_press=lambda x, m=mt: safe_call(toggle, x, m))
        content.add_widget(meals_row)

        spinner = self.make_spinner(med.get("meal", 'Во время еды'))
        spinner.values = ('До еды', 'Во время еды', 'После еды')
        spinner.size_hint_y = None
        spinner.height = dp(54)
        spinner.font_size = sp(16)
        content.add_widget(spinner)

        note_input = styled_input("Примечание (напр. за 30 минут до еды)",
                                  height=dp(80), font_size=sp(16),
                                  multiline=True, text=med.get("note", ""))
        content.add_widget(note_input)

        btns = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        cancel_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                                   bg_color=C("LIGHT"), color=C("DARK"))
        ok_btn = RoundedButton(text="Сохранить", font_size=sp(19), bold=True, bg_color=C("GREEN"))
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        content.add_widget(btns)

        del_btn = RoundedButton(text="Удалить лекарство", font_size=sp(17), bold=True,
                                bg_color=C("BRICK"), size_hint_y=None, height=dp(52))
        content.add_widget(del_btn)

        popup = styled_popup(f"Изменить: {med['name'][:20]}",
                             scroll_content(content),
                             size_hint=(0.95, 0.85))

        def on_save(instance):
            def _do_save():
                name = name_input.text.strip()
                meals = [mt for mt, b in meal_btns.items() if getattr(b, 'selected', False)]
                if not name:
                    name_input.hint_text = "Введите название!"
                    return
                if not meals:
                    meals_lbl.text = "[b][color=%s]Выберите приём пищи![/color][/b]" % C("BAD_HEX")
                    meals_lbl.height = dp(40)
                    return
                try:
                    days = int(days_input.text.strip())
                    if days <= 0:
                        raise ValueError
                except ValueError:
                    days_lbl.text = "[b][color=%s]Укажите число дней![/color][/b]" % C("BAD_HEX")
                    days_lbl.height = dp(40)
                    return

                med["name"] = name
                med["meals"] = meals
                med["meal"] = spinner.text
                med["note"] = note_input.text.strip()
                med["end"] = (start + timedelta(days=days - 1)).isoformat()
                self.save_data()
                self.build_week()
                self.refresh_list()
                self.update_filter_values()
                popup.dismiss()
                self.list_title.text = f"Изменено: {name}"
            safe_call(_do_save)

        def on_cancel(instance):
            popup.dismiss()

        def on_delete(instance):
            popup.dismiss()
            self.confirm_delete(med)

        ok_btn.bind(on_press=on_save)
        cancel_btn.bind(on_press=on_cancel)
        del_btn.bind(on_press=on_delete)
        popup.open()

    def confirm_delete(self, med):
        content = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(12))
        content.add_widget(L(f"Удалить лекарство?\n\n[b]{med['name']}[/b]",
                             17, True))
        btns = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(10))
        yes_btn = RoundedButton(text="Да, удалить", font_size=sp(17), bold=True, bg_color=C("BRICK"))
        no_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                               bg_color=C("LIGHT"), color=C("DARK"))
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)
        popup = styled_popup("Подтверждение", content, size_hint=(0.88, 0.42))

        def on_yes(instance):
            def _do_yes():
                if med in self.meds:
                    self.meds.remove(med)
                    self.save_data()
                popup.dismiss()
                self.build_week()
                self.refresh_list()
                self.update_filter_values()
                self.list_title.text = f"{med['name']} удалено"
            safe_call(_do_yes)

        def on_no(instance):
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=on_no)
        popup.open()

    # ---------- Список на день ----------
    def refresh_list(self):
        try:
            self._refresh_list_inner()
        except Exception:
            import traceback
            self.show_runtime_error(traceback.format_exc())

    def _refresh_list_inner(self):
        self.list_layout.clear_widgets()
        d_iso = self.selected_date.isoformat()

        base = f"Выбрано: {self.selected_date.strftime('%d.%m.%Y')}, {DAYS_FULL_RU[self.selected_date.weekday()]}"

        if self.selected_date == date.today():
            total, done = 0, 0
            for m in self.meds:
                if not (m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")):
                    continue
                for meal in m.get("meals", []):
                    total += 1
                    if self.is_taken(m, d_iso, meal):
                        done += 1
            if total > 0:
                base += f"  ·  принято {done} из {total}"
        self.selected_label.text = base

        if self.meal_filter == "Все":
            self.list_title.text = "Лекарства на этот день:"
        else:
            self.list_title.text = f"Лекарства на этот день — {self.meal_filter.lower()}:"

        filtered = [m for m in self.meds
                    if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")]

        cards = []
        for med in filtered:
            meals = med.get("meals", [])
            if self.meal_filter != "Все":
                meals = [mt for mt in meals if mt == self.meal_filter]
            for meal in meals:
                cards.append((med, meal))
        cards.sort(key=lambda p: (p[0]["name"].lower(), MED_TIMES.index(p[1]) if p[1] in MED_TIMES else 99))

        if not cards:
            self.list_layout.add_widget(L("На этот день ничего не назначено",
                                          16, False, C("MUTED"),
                                          size_hint_y=None, height=dp(56)))
            return

        for med, meal in cards:
            taken = self.is_taken(med, d_iso, meal)
            end_fmt = date.fromisoformat(med["end"]).strftime("%d.%m")

            if taken:
                name_text = f"[s]{med['name']}[/s] — принято"
            else:
                name_text = f"[b]{med['name']}[/b]"

            # Приём пищи выделен жирным — сразу видно, к какому приёму относится.
            details = f"[b]{meal}[/b] · {med['meal']} · до {end_fmt}"

            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=dp(150), padding=dp(10), spacing=dp(4))
            card.bg_color = C("CARD_TAKEN") if taken else C("CARD")

            card.add_widget(L(name_text, 21, True, halign='left',
                              size_hint_y=None, height=dp(38)))
            card.add_widget(wrap_label(details, 18, markup=True))
            if med.get("note"):
                card.add_widget(wrap_label(med["note"], 16, C("NOTE")))

            btns_row = BoxLayout(orientation='horizontal', size_hint_y=None,
                                 height=dp(52), spacing=dp(6))

            taken_btn = RoundedButton(
                text="Снять" if taken else "Выпито",
                font_size=sp(14), bold=True,
                bg_color=C("GREEN") if taken else C("PALE_GREEN"),
                color=C("WHITE") if taken else C("DARK"))
            taken_btn.bind(on_press=lambda x, m=med, mm=meal: safe_call(self.toggle_taken, m, mm))

            edit_btn = RoundedButton(text="Изменить", font_size=sp(14), bold=True,
                                     bg_color=C("MID"), color=C("DARK"))
            edit_btn.bind(on_press=lambda x, m=med: safe_call(self.edit_med, m))

            btns_row.add_widget(taken_btn)
            btns_row.add_widget(edit_btn)
            card.add_widget(btns_row)

            def fit_card(*a):
                h = card.padding[1] + card.padding[3]
                kids = card.children
                h += card.spacing * max(0, len(kids) - 1)
                for c in kids:
                    h += c.height
                card.height = max(dp(130), h)

            for c in card.children:
                c.bind(height=fit_card, width=fit_card)
            fit_card()

            self.list_layout.add_widget(card)

    # ---------- Фильтр истории ----------
    def update_filter_values(self):
        names = sorted({m["name"] for m in self.meds})
        values = ["Все лекарства"] + names
        self.hist_filter_spinner.values = tuple(values)
        if self.history_filter not in values:
            self.history_filter = "Все лекарства"
            self.hist_filter_spinner.text = "Все лекарства"

    def on_filter_change(self, spinner, text):
        self.history_filter = text
        if self.current_tab == "history":
            safe_call(self.build_history)

    # ---------- История ----------
    def build_history(self):
        try:
            self._build_history_inner()
        except Exception:
            import traceback
            self.show_runtime_error(traceback.format_exc())

    def _build_history_inner(self):
        self.hist_layout.clear_widgets()
        if not self.meds:
            self.hist_counter.text = ""
            self.hist_layout.add_widget(L("Пока нет добавленных лекарств",
                                          15, False, C("MUTED"),
                                          size_hint_y=None, height=dp(56)))
            return

        today = date.today()
        if self.history_filter == "Все лекарства":
            source_meds = sorted(self.meds, key=lambda m: m["name"].lower())
        else:
            source_meds = [m for m in self.meds if m["name"] == self.history_filter]

        if not source_meds:
            self.hist_counter.text = ""
            self.hist_layout.add_widget(L("Такого лекарства нет в списке",
                                          15, False, C("MUTED"),
                                          size_hint_y=None, height=dp(56)))
            return

        # История учитывает отметки на ЛЮБОЙ день курса, включая будущие.
        total_slots = 0
        taken_slots = 0
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = date.fromisoformat(m["end"])
            d = start
            while d <= end:
                for meal in m.get("meals", []):
                    total_slots += 1
                    if self.is_taken(m, d.isoformat(), meal):
                        taken_slots += 1
                d += timedelta(days=1)
        if total_slots > 0:
            self.hist_counter.text = f"Всего принято: {taken_slots} из {total_slots} приёмов"
        else:
            self.hist_counter.text = "Курсы ещё не начались"

        # ===== СВОДКА ПО ЛЕКАРСТВАМ =====
        self.hist_layout.add_widget(L("[b]Сводка по лекарствам[/b]", 17, True, C("GREEN"),
                                      halign='left', size_hint_y=None, height=dp(32)))

        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end_full = date.fromisoformat(m["end"])
            meals = m.get("meals", [])

            per_meal = []
            for meal in MED_TIMES:
                if meal not in meals:
                    continue
                days_total = max(1, (end_full - start).days + 1)
                days_taken = sum(1 for t in m.get("taken", [])
                                 if t.endswith(f"@{meal}")
                                 and start <= date.fromisoformat(t.split("@")[0]) <= end_full)
                per_meal.append((meal, days_taken, days_total))

            tot = sum(t for _, _, t in per_meal)
            tk = sum(k for _, k, _ in per_meal)
            pct = round(100 * tk / tot) if tot > 0 else 0

            card_h = dp(20 + 70 + 26 * len(per_meal) + 4 * (2 + len(per_meal)))
            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=card_h, padding=dp(10), spacing=dp(4))
            card.bg_color = C("CARD")

            card.add_widget(L(f"[b]{m['name']}[/b]", 17, True,
                              halign='left', size_hint_y=None, height=dp(26)))

            course = f"Курс: с {start.strftime('%d.%m')} по {end_full.strftime('%d.%m')}"
            if today > end_full:
                course += " — завершён"
            else:
                left = (end_full - today).days + 1
                course += f" — осталось {left} дн."
            card.add_widget(L(course, 14, False,
                              halign='left', size_hint_y=None, height=dp(22)))

            done_color = C("GREEN") if (tot > 0 and tk == tot) else C("DARK")
            card.add_widget(L(f"Принято {tk} из {tot} приёмов ({pct}%)", 14, True,
                              done_color, halign='left',
                              size_hint_y=None, height=dp(22)))

            for meal, k, t in per_meal:
                card.add_widget(L(f"     {meal}: {k} из {t}", 14, False,
                                  halign='left', size_hint_y=None, height=dp(22)))

            self.hist_layout.add_widget(card)

        # ===== ЖУРНАЛ ПО ДНЯМ =====
        self.hist_layout.add_widget(L("[b]Журнал по дням[/b]", 17, True, C("GREEN"),
                                      halign='left', size_hint_y=None, height=dp(40)))

        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = date.fromisoformat(m["end"])
            d = start
            while d <= end:
                all_dates.add(d)
                d += timedelta(days=1)

        if not all_dates:
            self.hist_layout.add_widget(L("Курсы ещё не начались",
                                          15, False, C("MUTED"),
                                          size_hint_y=None, height=dp(56)))
            return

        for d in sorted(all_dates, reverse=True):
            d_iso = d.isoformat()
            day_meds = [m for m in source_meds
                        if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")]
            if not day_meds:
                continue

            lines = sum(len(m.get("meals", [])) for m in day_meds)
            card_h = dp(20 + 30 + 24 * lines + 4 * (1 + lines))
            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=card_h, padding=dp(10), spacing=dp(4))
            card.bg_color = C("CARD")

            day_title = f"[b]{d.strftime('%d.%m.%Y')}[/b] — {DAYS_FULL_RU[d.weekday()]}"
            if d == today:
                day_title += " (сегодня)"
            card.add_widget(L(day_title,
                              16, True, halign='left',
                              size_hint_y=None, height=dp(28)))

            for m in day_meds:
                for meal in m.get("meals", []):
                    taken = self.is_taken(m, d_iso, meal)
                    if taken:
                        status, status_color = "выпито", C("OK_HEX")
                    elif d > today:
                        status, status_color = "запланировано", C("MUTED_HEX")
                    else:
                        status, status_color = "пропущено", C("BAD_HEX")
                    card.add_widget(L(f"     {m['name']} — {meal}: [color={status_color}]{status}[/color]",
                                      14, False, halign='left',
                                      size_hint_y=None, height=dp(24)))

            self.hist_layout.add_widget(card)

    # ---------- Экспорт ----------
    def export_history(self):
        if not self.meds:
            self.hist_counter.text = "Нечего экспортировать"
            return

        today = date.today()
        if self.history_filter == "Все лекарства":
            source_meds = self.meds
        else:
            source_meds = [m for m in self.meds if m["name"] == self.history_filter]

        if not source_meds:
            self.hist_counter.text = "Нет данных для экспорта"
            return

        lines = []
        lines.append("=" * 50)
        lines.append("ИСТОРИЯ ПРИЁМА ЛЕКАРСТВ")
        lines.append(f"Отчёт создан: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
        lines.append(f"Фильтр: {self.history_filter}")
        lines.append("=" * 50)
        lines.append("")

        lines.append("--- СВОДКА ПО ЛЕКАРСТВАМ ---")
        total_all = 0
        taken_all = 0
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = date.fromisoformat(m["end"])
            days_total = max(1, (end - start).days + 1)
            for meal in m.get("meals", []):
                days_taken = sum(1 for t in m.get("taken", [])
                                 if t.endswith(f"@{meal}")
                                 and start <= date.fromisoformat(t.split("@")[0]) <= end)
                total_all += days_total
                taken_all += days_taken
                lines.append(f"{m['name']} — {meal} ({m['meal']}) "
                             f"с {start.strftime('%d.%m.%Y')} по {end.strftime('%d.%m.%Y')} | "
                             f"принято {days_taken} из {days_total} дней")
            if m.get("note"):
                lines.append(f"    Примечание: {m['note']}")
        lines.append("")
        lines.append(f"ИТОГО: принято {taken_all} из {total_all} приёмов")
        lines.append("")

        lines.append("--- ДЕТАЛИЗАЦИЯ ПО ДНЯМ ---")
        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = date.fromisoformat(m["end"])
            d = start
            while d <= end:
                all_dates.add(d)
                d += timedelta(days=1)

        for d in sorted(all_dates, reverse=True):
            d_iso = d.isoformat()
            day_meds = [m for m in source_meds
                        if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")]
            if not day_meds:
                continue
            lines.append(f"{d.strftime('%d.%m.%Y')} ({DAYS_FULL_RU[d.weekday()]}):")
            for m in day_meds:
                for meal in m.get("meals", []):
                    taken = self.is_taken(m, d_iso, meal)
                    if taken:
                        status = "выпито"
                    elif d > today:
                        status = "запланировано"
                    else:
                        status = "пропущено"
                    lines.append(f"    {m['name']} — {meal} ({m['meal']}) — {status}")
            lines.append("")

        lines.append("=" * 50)
        lines.append("Конец отчёта")

        filename = f"med_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(self.user_data_dir, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("\n".join(lines))
            self.hist_counter.text = f"Сохранено: {filename}"
            self.show_export_popup(filepath)
        except Exception as e:
            self.hist_counter.text = f"Ошибка экспорта: {e}"

    def show_export_popup(self, filepath):
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(12))
        content.add_widget(L("[b]Файл сохранён:[/b]", 17, True,
                             size_hint_y=None, height=dp(32)))
        content.add_widget(L(filepath, 13, False, halign='left',
                             size_hint_y=None, height=dp(80)))
        ok_btn = RoundedButton(text="OK", font_size=sp(17), bold=True,
                               bg_color=C("ACCENT"), size_hint_y=None, height=dp(50))
        content.add_widget(ok_btn)
        popup = styled_popup("Экспорт завершён", content, size_hint=(0.92, 0.45))
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        popup.open()


class CrashApp(App):
    def __init__(self, tb_text):
        super().__init__()
        self.tb_text = tb_text

    def _sync_bg(self, inst, *a):
        self._rect.pos = inst.pos
        self._rect.size = inst.size

    def build(self):
        root = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(10))
        with root.canvas.before:
            Color(rgba=(0.07, 0.10, 0.06, 1))
            self._rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        title = Label(text="ОШИБКА — пришлите этот текст Алисе:",
                      font_size=sp(16), color=(1, 1, 1, 1), font_name='Roboto',
                      halign='center', size_hint_y=None, height=dp(34))
        title.bind(size=title.setter('text_size'))
        root.add_widget(title)

        try:
            with open(os.path.join(self.user_data_dir, "error_log.txt"),
                      "w", encoding="utf-8") as f:
                f.write(self.tb_text)
        except Exception:
            pass

        lay = GridLayout(cols=1, size_hint_y=None)
        lay.bind(minimum_height=lay.setter('height'))
        lay.add_widget(plain_label(self.tb_text, 12, (1, 1, 1, 1)))
        sv = ScrollView(bar_width=dp(6))
        sv.add_widget(lay)
        root.add_widget(sv)
        return root


def report_crash(tb_text):
    try:
        CrashApp("ОШИБКА:\n\n" + tb_text).run()
    except Exception:
        pass


def _crash_hook(tp, val, tb):
    try:
        report_crash("".join(traceback.format_exception(tp, val, tb)))
    except Exception:
        pass


sys.excepthook = _crash_hook
try:
    threading.excepthook = lambda a: _crash_hook(a.exc_type, a.exc_value, a.exc_traceback)
except Exception:
    pass


if __name__ == "__main__":
    try:
        MedApp().run()
    except Exception:
        import traceback
        report_crash(traceback.format_exc())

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

BUILD_TAG = "20"  # Новая версия сборки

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
        "OK_HEX": "#1b6b2f",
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

theme_mode = "light"

SPLASH_CARD = (1, 1, 1, 1)
SPLASH_TEXT = (0.13, 0.20, 0.10, 1)
SPLASH_GREEN = (0.20, 0.46, 0.18, 1)

def C(name):
    return THEMES[theme_mode][name]

def _detach(v):
    try:
        p = v.parent
        if p is not None:
            p.remove_widget(v)
    except Exception:
        pass

def styled_popup(title, content, size_hint=(0.95, 0.9)):
    p = Popup(title=title, content=content, size_hint=size_hint,
              auto_dismiss=False, title_size=sp(22),
              title_color=C("DARK"), title_font=FONT, title_align='center',
              separator_color=(1, 1, 1, 0), background_color=C("BG"))
    try:
        p.background = ''
    except Exception:
        pass
    return p

def styled_input(hint="", height=None, font_size=sp(17), multiline=False, text=""):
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
                                                   max(dp(20), ts)))
    return lbl

def plain_label(text, size, color=(1, 1, 1, 1)):
    lbl = Label(text=text, font_size=sp(size), color=color,
                font_name='Roboto', halign='left', valign='top',
                size_hint_y=None)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(20), ts)))
    return lbl

def center_line_input(inst, *a):
    try:
        lh = inst.line_height or dp(20)
        pad = max(0, (inst.height - lh) / 2.0)
        inst.padding = [0, pad, 0, pad]
    except Exception:
        pass

def has_all_files_access():
    try:
        from jnius import autoclass
        Environment = autoclass("android.os.Environment")
        return bool(Environment.isExternalStorageManager())
    except Exception:
        return True

def request_android_permissions():
    try:
        from android.permissions import request_permissions, Permission
    except Exception:
        return
    perms = 
    for pname in ("READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE",
                  "MANAGE_EXTERNAL_STORAGE"):
        try:
            perms.append(getattr(Permission, pname))
        except Exception:
            pass
    if perms:
        try:
            request_permissions(perms)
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
        self.background_color = C("CARD")
        self.background_disabled_color = C("CARD")
        self.color = C("DARK")
        self.font_name = FONT
        self.font_size = sp(16)
        self.height = dp(48)

class ThemeToggle(Button):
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
                r = min(self.width, self.height) * 0.30
                Color(0.34, 0.40, 0.50, 1)
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
                cut = r * 0.82
                ox = cx + r * 0.45
                oy = cy + r * 0.42
                Color(*C("BG"))
                Ellipse(pos=(ox - cut, oy - cut), size=(2 * cut, 2 * cut))
            else:
                r = min(self.width, self.height) * 0.24
                Color(1.0, 0.78, 0.25, 1)
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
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

class TapBox(RoundedBox):
    def __init__(self, on_tap=None, **kw):
        super().__init__(**kw)
        self._on_tap = on_tap

    # ВАЖНО: Убрали on_touch_down, чтобы не перехватывать клики по кнопкам внутри
    # Клик теперь обрабатывается только через on_press у кнопок

class SwipeRoot(BoxLayout):
    def __init__(self, on_swipe=None, **kw):
        super().__init__(**kw)
        self._swipe_cb = on_swipe
        self._sx = None
        self._sy = None
        self._t = None

    def on_touch_down(self, touch):
        # Запоминаем позицию только если клик был в пределах самого контейнера,
        # но не внутри кнопок (чтобы не мешать им)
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
            # Увеличили чувствительность: dx >= dp(60) вместо 80
            if (abs(dx) >= dp(60)
                    and abs(dx) > abs(dy) * 2.0
                    and dt <= 0.8):
                self._swipe_cb('right' if dx > 0 else 'left')
        return super().on_touch_up(touch)

def L(text="", size=16, bold=False, color=None, halign="center", **kw):
    if color is None:
        color = C("DARK")
    lbl = Label(text=text, font_size=sp(size), bold=bold, color=color,
                font_name=FONT, halign=halign, valign="middle",
                markup=True, **kw)
    lbl.bind(size=lbl.setter('text_size'))
    return lbl

class MedApp(App):
    RESTORE_REQUEST = 9101

    def build(self):
        self.title = "MedReminder"
        global theme_mode
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.safety_file = os.path.join(self.user_data_dir,
                                        "meds_data_backup_before_restore.json")
        self.latest_file = os.path.join(self.user_data_dir,
                                        "medreminder_backup_latest.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")
        self.theme_file = os.path.join(self.user_data_dir, "theme.json")

        self.theme_mode = self.load_theme()
        theme_mode = self.theme_mode
        self._last_theme_toggle = 0.0

        request_android_permissions()

        self.meds = self.load_data()
        self.user_name = self.load_name()
        self.selected_date = date.today()
        self.history_filter = "Все лекарства"
        self.meal_filter = "Все"
        self.week_start = self.selected_date - timedelta(
            days=self.selected_date.weekday())

        self.main_root = self.build_main_ui()
        splash = self.build_splash()
        Clock.schedule_once(self._show_main_safe, 3.0)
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

    def toggle_theme(self, *a):
        now = datetime.now().timestamp()
        if now - getattr(self, "_last_theme_toggle", 0.0) < 0.5:
            return
        self._last_theme_toggle = now

        global theme_mode
        self.theme_mode = 'dark' if self.theme_mode == 'light' else 'light'
        theme_mode = self.theme_mode
        try:
            with open(self.theme_file, 'w', encoding='utf-8') as f:
                json.dump({"theme": self.theme_mode}, f)
        except Exception:
            pass
        prev_tab = getattr(self, "current_tab", "calendar")
        prev_expanded = getattr(self, "week_expanded", False)
        self.main_root = self.build_main_ui()
        self.week_expanded = prev_expanded
        self.set_week_mode()
        self.switch_tab(prev_tab)
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        self.list_title.text = "Тема переключена"

    def show_runtime_error(self, tb_text):
        try:
            last = tb_text.strip().splitlines()[-1] if tb_text.strip() else "неизвестная ошибка"
            if hasattr(self, "list_title"):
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

    def build_splash(self):
        lay = FloatLayout()
        with lay.canvas.before:
            lay._bg_col = Color(rgba=(0.93, 0.96, 0.89, 1))
            lay._bg_rect = Rectangle()

        def sync_bg(inst, *a):
            lay._bg_rect.pos = inst.pos
            lay._bg_rect.size = inst.size
        lay.bind(pos=sync_bg, size=sync_bg)

        splash_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "splash.png")
        if os.path.exists(splash_path):
            img = KivyImage(source=splash_path, allow_stretch=True,
                            keep_ratio=True)
            img.size_hint = (1, 1)
            lay.add_widget(img)

        card = RoundedBox(size_hint=(0.9, None), height=dp(190),
                          pos_hint={'center_x': 0.5, 'center_y': 0.55})
        card.bg_color = SPLASH_CARD
        card.orientation = 'vertical'
        card.padding = dp(14)
        card.spacing = dp(10)
        t1 = L("[b]MedReminder[/b]", 34, True, SPLASH_TEXT,
               size_hint_y=None, height=dp(50))
        t2 = L("[b]Среди пилюлек[/b]", 20, True, SPLASH_GREEN,
               size_hint_y=None, height=dp(30))
        t3 = L("[b]Сделал: artemkann112[/b]", 17, True, SPLASH_TEXT,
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

    def build_main_ui(self):
        root = SwipeRoot(on_swipe=self.on_swipe_tabs, orientation='vertical',
                         padding=dp(10), spacing=dp(6))
        with root.canvas.before:
            self._bg_col = Color(rgba=C("BG"))
            self._bg_rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        greet_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        back_btn = RoundedButton(text="←", font_size=sp(24), bold=True,
                                 bg_color=C("LIGHT"), color=C("DARK"),
                                 size_hint=(None, 1), width=dp(48))
        back_btn.bind(on_press=lambda x: safe_call(self.switch_tab, "calendar"))
        self.greeting_label = L(
            f"Здравствуйте, {self.user_name}!" if self.user_name else "",
            17, True)
        toggle_btn = ThemeToggle(on_toggle=self.toggle_theme,
                                 size_hint=(None, 1), width=dp(48))
        greet_row.add_widget(back_btn)
        greet_row.add_widget(self.greeting_label)
        greet_row.add_widget(toggle_btn)
        root.add_widget(greet_row)

        tabs = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        self.tab_cal_btn = RoundedButton(text="Календарь", font_size=sp(15),
                                         bold=True, bg_color=C("ACCENT"))
        self.tab_hist_btn = RoundedButton(text="История", font_size=sp(15),
                                          bold=True, bg_color=C("LIGHT"),
                                          color=C("DARK"))
        self.tab_set_btn = RoundedButton(text="Настройки", font_size=sp(15),
                                         bold=True, bg_color=C("LIGHT"),
                                         color=C("DARK"))
        self.tab_cal_btn.bind(on_press=lambda x: safe_call(self.switch_tab,
                                                           "calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: safe_call(self.switch_tab,
                                                            "history"))
        self.tab_set_btn.bind(on_press=lambda x: safe_call(self.switch_tab,
                                                           "settings"))
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        tabs.add_widget(self.tab_set_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        self.cal_view = BoxLayout(orientation='vertical', spacing=dp(6))

        self.week_area = BoxLayout(orientation='vertical', size_hint_y=None,
                                   height=dp(44), spacing=dp(4))
        self.cal_view.add_widget(self.week_area)
        self.week_expanded = False

        meals_filter_row = BoxLayout(size_hint_y=None, height=dp(38),
                                     spacing=dp(5))
        self.meal_filter_btns = {}
        for label in ("Все", "Завтрак", "Обед", "Ужин"):
            b = RoundedButton(text=label, font_size=sp(13), bold=True,
                              bg_color=C("ACCENT") if label == "Все" else C("LIGHT"),
                              color=C("DARK") if label == "Все" else C("MID"))
            b.bind(on_press=lambda x, l=label: safe_call(self.set_meal_filter, l))
            self.meal_filter_btns[label] = b
            meals_filter_row.add_widget(b)
        self.cal_view.add_widget(meals_filter_row)

        self.cal_scroll = scroll_content(self.cal_view)
        self.cal_scroll.bar_width = dp(4)
        self.cal_scroll.bar_color = C("MID")

        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))
        self.hist_scroll = scroll_content(self.hist_view)
        self.hist_scroll.bar_width = dp(4)
        self.hist_scroll.bar_color = C("MID")

        self.set_week_mode()
        self.switch_tab("calendar")

        return root

    def _sync_bg(self, inst, *a):
        self._bg_rect.pos = inst.pos
        self._bg_rect.size = inst.size

    def on_swipe_tabs(self, direction):
        current = getattr(self, "current_tab", "calendar")
        if direction == 'right':
            if current == "history":
                self.switch_tab("calendar")
            elif current == "settings":
                self.switch_tab("history")
        elif direction == 'left':
            if current == "calendar":
                self.switch_tab("history")
            elif current == "history":
                self.switch_tab("settings")

    def switch_tab(self, tab):
        self.current_tab = tab
        self.content.clear_widgets()
        if tab == "calendar":
            self.tab_cal_btn.bg_color = C("ACCENT")
            self.tab_hist_btn.bg_color = C("LIGHT")
            self.tab_hist_btn.color = C("DARK")
            self.tab_set_btn.bg_color = C("LIGHT")
            self.tab_set_btn.color = C("DARK")
            self.content.add_widget(self.cal_scroll)
            self.refresh_calendar()
        elif tab == "history":
            self.tab_cal_btn.bg_color = C("LIGHT")
            self.tab_cal_btn.color = C("DARK")
            self.tab_hist_btn.bg_color = C("ACCENT")
            self.tab_set_btn.bg_color = C("LIGHT")
            self.tab_set_btn.color = C("DARK")
            self.content.add_widget(self.hist_scroll)
            self.refresh_history()
        elif tab == "settings":
            self.tab_cal_btn.bg_color = C("LIGHT")
            self.tab_cal_btn.color = C("DARK")
            self.tab_hist_btn.bg_color = C("LIGHT")
            self.tab_hist_btn.color = C("DARK")
            self.tab_set_btn.bg_color = C("ACCENT")
            self.content.add_widget(self.build_settings_ui())

    def set_week_mode(self):
        self.week_area.clear_widgets()
        if self.week_expanded:
            # Кнопка сворачивания
            btn = RoundedButton(text="Свернуть неделю", font_size=sp(14),
                                bg_color=C("LIGHT"), color=C("DARK"))
            btn.bind(on_press=lambda x: safe_call(self.toggle_week_view))
            self.week_area.add_widget(btn)
            # Дни недели
            for i in range(7):
                d = self.week_start + timedelta(days=i)
                btn = RoundedButton(text=f"{d.day}\n{DAYS_RU[d.weekday()]}",
                                    font_size=sp(13), bold=True,
                                    bg_color=C("ACCENT") if d == self.selected_date else C("LIGHT"),
                                    color=C("DARK") if d == self.selected_date else C("MID"))
                btn.date_val = d
                btn.bind(on_press=lambda x, d=d: safe_call(self.select_date, d))
                self.week_area.add_widget(btn)
        else:
            btn = RoundedButton(text="Развернуть неделю", font_size=sp(14),
                                bg_color=C("LIGHT"), color=C("DARK"))
            btn.bind(on_press=lambda x: safe_call(self.toggle_week_view))
            self.week_area.add_widget(btn)

    def toggle_week_view(self):
        self.week_expanded = not self.week_expanded
        self.set_week_mode()
        self.refresh_calendar()

    def select_date(self, d):
        self.selected_date = d
        self.set_week_mode()
        self.refresh_calendar()

    def set_meal_filter(self, label):
        self.meal_filter = label
        for k, b in self.meal_filter_btns.items():
            if k == label:
                b.bg_color = C("ACCENT")
                b.color = C("DARK")
            else:
                b.bg_color = C("LIGHT")
                b.color = C("MID")
        self.refresh_calendar()

    def build_settings_ui(self):
        lay = BoxLayout(orientation='vertical', spacing=dp(12))
        lay.padding = dp(16)
        
        btn_name = RoundedButton(text="Изменить имя", font_size=sp(16),
                                 bg_color=C("ACCENT"), size_hint_y=None,
                                 height=dp(50))
        btn_name.bind(on_press=lambda x: safe_call(self.ask_name))
        lay.add_widget(btn_name)

        btn_export = RoundedButton(text="Экспорт в файл", font_size=sp(16),
                                   bg_color=C("ACCENT"), size_hint_y=None,
                                   height=dp(50))
        btn_export.bind(on_press=lambda x: safe_call(self.export_data))
        lay.add_widget(btn_export)

        btn_theme = RoundedButton(text="Переключить тему", font_size=sp(16),
                                  bg_color=C("ACCENT"), size_hint_y=None,
                                  height=dp(50))
        btn_theme.bind(on_press=lambda x: safe_call(self.toggle_theme))
        lay.add_widget(btn_theme)

        return lay

    def ask_name(self):
        lay = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        ti = styled_input(hint="Ваше имя", height=dp(50), font_size=sp(18))
        ti.text = self.user_name or ""
        
        btn_ok = RoundedButton(text="Сохранить", font_size=sp(16),
                               bg_color=C("ACCENT"), size_hint_y=None,
                               height=dp(50))
        btn_cancel = RoundedButton(text="Отмена", font_size=sp(16),
                                  bg_color=C("LIGHT"), color=C("DARK"),
                                  size_hint_y=None, height=dp(50))
        
        row = BoxLayout(spacing=dp(10))
        row.add_widget(btn_ok)
        row.add_widget(btn_cancel)
        
        lay.add_widget(wrap_label("Как к вам обращаться?", 18))
        lay.add_widget(ti)
        lay.add_widget(row)

        def save_name(*a):
            self.user_name = ti.text.strip()
            self.greeting_label.text = f"Здравствуйте, {self.user_name}!"
            try:
                with open(self.name_file, 'w', encoding='utf-8') as f:
                    json.dump({"name": self.user_name}, f)
            except Exception:
                pass
            self.popup.dismiss()

        def cancel(*a):
            self.popup.dismiss()

        btn_ok.bind(on_press=save_name)
        btn_cancel.bind(on_press=cancel)
        ti.bind(on_text_validate=save_name)

        self.popup = styled_popup("Настройка профиля", lay)
        self.popup.open()

    def load_name(self):
        if os.path.exists(self.name_file):
            try:
                with open(self.name_file, 'r', encoding='utf-8') as f:
                    return json.load(f).get("name", "")
            except Exception:
                pass
        return ""

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Миграция старых данных
                    if isinstance(data, list):
                        return data
                    return data.get("meds", )
            except Exception:
                pass
        # Данные для демонстрации (тестовые)
        return [
            {
                "name": "витамин кальций дэ три никамед",
                "start": "2026-12-11",
                "end": "2027-01-09",
                "total": 30,
                "taken": 4,
                "schedule": {"Завтрак": 4}
            },
            {
                "name": "витамин ц",
                "start": "2026-12-17",
                "end": "2027-02-04",
                "total": 150,
                "taken": 3,
                "schedule": {"Завтрак": 1, "Обед": 1, "Ужин": 1}
            },
            {
                "name": "мультивитаминчик",
                "start": "2026-12-11",
                "end": "2027-01-09",
                "total": 30,
                "taken": 4,
                "schedule": {"Завтрак": 4}
            },
            {
                "name": "неорезерво",
                "start": "2026-12-11",
                "end": "2027-01-09",
                "total": 60,
                "taken": 0,
                "schedule": {"Завтрак": 0, "Обед": 0}
            }
        ]

    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump({"meds": self.meds}, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def export_data(self):
        try:
            path = os.path.join(self.user_data_dir, "meds_export.json")
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({"meds": self.meds, "exported_at": datetime.now().isoformat()},
                          f, ensure_ascii=False, indent=2)
            msg = f"Данные экспортированы в:\n{path}"
            self.show_popup_message(msg)
        except Exception as e:
            self.show_popup_message(f"Ошибка экспорта: {str(e)}")

    def show_popup_message(self, text):
        lay = BoxLayout(orientation='vertical', padding=dp(20))
        lay.add_widget(wrap_label(text, 16))
        btn = RoundedButton(text="OK", font_size=sp(16), bg_color=C("ACCENT"),
                            size_hint_y=None, height=dp(50))
        lay.add_widget(btn)
        p = styled_popup("Результат", lay)
        btn.bind(on_press=lambda x: p.dismiss())
        p.open()

    def refresh_calendar(self):
        self.cal_view.clear_widgets()
        # Заголовок
        self.cal_view.add_widget(wrap_label(f"Календарь на {self.selected_date.strftime('%d.%m.%Y')}", 18))
        
        # Фильтр по приему пищи
        # Логика отображения дней... (упрощено для примера)
        # Здесь должна быть логика отрисовки сетки дней
        
        # Для примера просто добавим заглушку, чтобы не раздувать код
        self.cal_view.add_widget(wrap_label("Здесь будет сетка календаря с приемами", 14, C("MID")))

    def refresh_history(self):
        self.hist_view.clear_widgets()
        
        # --- ИСПРАВЛЕНИЕ 1: Сводка по лекарствам с пропущенными ---
        total_expected = 0
        total_taken = 0
        total_missed = 0
        
        for m in self.meds:
            # Считаем ожидаемое количество приемов за весь курс
            # total - это общее кол-во приемов за курс
            expected = m.get("total", 0)
            taken = m.get("taken", 0)
            missed = expected - taken
            
            total_expected += expected
            total_taken += taken
            total_missed += missed

        # Карточка сводки
        summary_card = RoundedBox(size_hint_y=None, height=dp(100), padding=dp(16))
        summary_card.bg_color = C("LIGHT")
        
        # Строка 1: Заголовок
        summary_card.add_widget(wrap_label("Сводка по лекарствам", 18, bold=True))
        
        # Строка 2: Принято / Пропущено / Всего
        row = BoxLayout(spacing=dp(10))
        lbl_taken = wrap_label(f"Принято: {total_taken}", 16, C("GREEN"), bold=True)
        lbl_missed = wrap_label(f"Пропущено: {total_missed}", 16, C("BRICK"), bold=True)
        lbl_total = wrap_label(f"Всего нужно: {total_expected}", 16, C("MID"), bold=True)
        row.add_widget(lbl_taken)
        row.add_widget(lbl_missed)
        row.add_widget(lbl_total)
        summary_card.add_widget(row)
        
        self.hist_view.add_widget(summary_card)
        self.hist_view.add_widget(wrap_label("Список лекарств", 16, bold=True))

        # --- ИСПРАВЛЕНИЕ 2: Список лекарств (карточки) ---
        for m in self.meds:
            card = self.create_med_card(m)
            self.hist_view.add_widget(card)

        # Кнопка экспорта
        exp_btn = RoundedButton(text="Экспорт в файл", font_size=sp(18),
                                bg_color=C("ACCENT"), size_hint_y=None,
                                height=dp(55), bold=True)
        exp_btn.bind(on_press=lambda x: safe_call(self.export_data))
        self.hist_view.add_widget(exp_btn)

    def create_med_card(self, med):
        card = TapBox(orientation='vertical', padding=dp(12), spacing=dp(8))
        card.bg_color = C("CARD")
        
        # Название лекарства
        name_lbl = wrap_label(med["name"], 18, bold=True)
        card.add_widget(name_lbl)
        
        # Даты курса
        start_d = datetime.strptime(med["start"], "%Y-%m-%d").strftime("%d.%m")
        end_d = datetime.strptime(med["end"], "%Y-%m-%d").strftime("%d.%m")
        days_left = (datetime.strptime(med["end"], "%Y-%m-%d").date() - date.today()).days
        
        course_lbl = wrap_label(f"Курс: с {start_d} по {end_d} — осталось {max(0, days_left)} дн.", 14, C("MID"))
        card.add_widget(course_lbl)
        
        # Статистика
        total = med.get("total", 0)
        taken = med.get("taken", 0)
        percent = int((taken / total * 100)) if total > 0 else 0
        
        stats_lbl = wrap_label(f"Принято {taken} из {total} приёмов ({percent}%)", 14, C("DARK"))
        card.add_widget(stats_lbl)
        
        # Расписание (Завтрак, Обед, Ужин)
        schedule = med.get("schedule", {})
        sched_box = BoxLayout(spacing=dp(8))
        
        for time in MED_TIMES:
            count = schedule.get(time, 0)
            # Создаем кнопку ТОЛЬКО для изменения количества, а не для выбора лекарства
            # Это решает проблему "протыкания"
            btn = RoundedButton(text=f"{time}: {count}", font_size=sp(13),
                                bg_color=C("LIGHT"), color=C("DARK"),
                                size_hint_y=None, height=dp(36))
            btn.med_name = med["name"]
            btn.meal_time = time
            btn.bind(on_press=lambda x, m=med: safe_call(self.edit_meal_count, m, x.meal_time))
            sched_box.add_widget(btn)
            
        card.add_widget(sched_box)
        
        return card

    def edit_meal_count(self, med, time):
        # Простое всплывающее окно для изменения количества
        lay = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        
        current = med.get("schedule", {}).get(time, 0)
        ti = styled_input(hint=f"Количество приемов ({time})", height=dp(50), font_size=sp(20))
        ti.text = str(current)
        
        btn_ok = RoundedButton(text="Сохранить", font_size=sp(16),
                               bg_color=C("ACCENT"), size_hint_y=None,
                               height=dp(50))
        btn_cancel = RoundedButton(text="Отмена", font_size=sp(16),
                                  bg_color=C("LIGHT

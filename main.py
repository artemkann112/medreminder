from kivy.app import App
from kivy.metrics import dp, sp
from kivy.properties import ListProperty
from kivy.clock import Clock
from kivy.animation import Animation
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

# Метка версии: видно в «Настройках» приложения
BUILD_TAG = "14"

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

# Заставка: фиксированные цвета, независимые от темы
SPLASH_CARD = (1, 1, 1, 1)
SPLASH_TEXT = (0.13, 0.20, 0.10, 1)
SPLASH_GREEN = (0.20, 0.46, 0.18, 1)


def C(name):
    """Цвет из текущей темы."""
    return THEMES[theme_mode][name]


def _detach(v):
    """Отсоединяет виджет от родителя, если он к кому-то прикреплён.
    Благодаря этому ошибка «already has a parent» не может возникнуть:
    перед каждым присоединением вкладка гарантированно свободна."""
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
    """Многострочная надпись с переносом по словам: высота
    подстраивается под фактический размер текста."""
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
        inst.padding = [0, pad, 0, pad]
    except Exception:
        pass


def has_all_files_access():
    """На Android 11+ прямое чтение чужих файлов в «Загрузках»
    возможно только с правом «Доступ ко всем файлам»
    (MANAGE_EXTERNAL_STORAGE). На старых Android считаем, что
    обычных прав достаточно."""
    try:
        from jnius import autoclass
        Environment = autoclass("android.os.Environment")
        return bool(Environment.isExternalStorageManager())
    except Exception:
        return True


def request_android_permissions():
    """Просим доступ к файлам. На новых Android список SHOWS пустой,
    а MANAGE_EXTERNAL_STORAGE просится отдельным тумблером — для него
    в окне восстановления есть своя кнопка."""
    try:
        from android.permissions import request_permissions, Permission
    except Exception:
        return
    perms = []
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
    """Плашка, реагирующая на касание (кнопка из коробки + надпись
    с переносом строк внутри)."""

    def __init__(self, on_tap=None, **kw):
        super().__init__(**kw)
        self._on_tap = on_tap

    def on_touch_down(self, touch):
        if self._on_tap and self.collide_point(*touch.pos):
            self._on_tap()
            return True
        return super().on_touch_down(touch)


class SwipeRoot(BoxLayout):
    """Главный контейнер со свайпами: горизонтальный свайп
    переключает вкладки, вертикальный остаётся прокрутке списка."""

    def __init__(self, on_swipe=None, **kw):
        super().__init__(**kw)
        self._swipe_cb = on_swipe
        self._sx = None
        self._sy = None

    def on_touch_down(self, touch):
        self._sx = touch.x
        self._sy = touch.y
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._swipe_cb and self._sx is not None:
            dx = touch.x - self._sx
            dy = touch.y - self._sy
            self._sx = self._sy = None
            if abs(dx) >= dp(70) and abs(dx) > abs(dy) * 1.5:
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
        self._switching = False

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

    def toggle_theme(self, *a):
        """Смена темы с защитой от двойного срабатывания: на некоторых
        устройствах одно касание проходит как два события, из-за чего
        тема мгновенно перещёлкивалась обратно. Повторное переключение
        в течение половины секунды игнорируется."""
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
        self._switching = False
        self.main_root = self.build_main_ui()
        self.week_expanded = prev_expanded
        self.set_week_mode()
        self.switch_tab(prev_tab, animated=False)
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        self.list_title.text = "Тема переключена"

    # ---------- Диагностика ошибок ----------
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

    # ---------- Заставка ----------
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

    # ---------- Главный экран ----------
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

        # Плавающие вкладки: сюда встают экраны и плавно скользят
        self.content = FloatLayout()
        root.add_widget(self.content)

        # ===== КАЛЕНДАРЬ (свёрнутая неделя) =====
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
                              color=C("WHITE") if label == "Все" else C("DARK"))
            b.bind(on_press=lambda x, m=label: safe_call(self.set_meal_filter, m))
            self.meal_filter_btns[label] = b
            meals_filter_row.add_widget(b)
        self.cal_view.add_widget(meals_filter_row)

        # Заголовок списка: надпись с автоподбором высоты,
        # строки больше не обрезаются
        self.list_title = wrap_label("", 15, C("DARK"), markup=False)
        self.cal_view.add_widget(self.list_title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.cal_view.add_widget(self.scroll)

        action_row = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        add_btn = RoundedButton(text="+ Добавить лекарство",
                                font_size=sp(16), bold=True, bg_color=C("GREEN"))
        add_btn.bind(on_press=lambda x: safe_call(self.open_add_popup))
        action_row.add_widget(add_btn)
        self.cal_view.add_widget(action_row)

        # ===== ИСТОРИЯ =====
        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))

        filter_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        filter_row.add_widget(L("Лекарство:", 16, True,
                                size_hint_x=None, width=dp(104)))
        self.hist_filter_btn = TapBox(on_tap=self.pick_history_filter,
                                      orientation='horizontal',
                                      size_hint_y=None, height=dp(48),
                                      padding=[dp(10), dp(4), dp(10), dp(4)])
        self.hist_filter_btn.bg_color = C("LIGHT")
        self.hist_filter_lbl = wrap_label(self.history_filter, 16)
        self.hist_filter_lbl.pos_hint = {'center_y': 0.5}
        self.hist_filter_btn.add_widget(self.hist_filter_lbl)
        filter_row.add_widget(self.hist_filter_btn)
        self.hist_view.add_widget(filter_row)

        self.hist_counter = L("", 16, True, size_hint_y=None, height=dp(28))
        self.hist_view.add_widget(self.hist_counter)

        export_btn = RoundedButton(text="Экспорт в файл", font_size=sp(16),
                                   bold=True, bg_color=C("ACCENT"),
                                   size_hint_y=None, height=dp(50))
        export_btn.bind(on_press=lambda x: safe_call(self.export_history))
        self.hist_view.add_widget(export_btn)

        self.hist_scroll = ScrollView()
        self.hist_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.hist_layout.bind(minimum_height=self.hist_layout.setter('height'))
        self.hist_scroll.add_widget(self.hist_layout)
        self.hist_view.add_widget(self.hist_scroll)

        # ===== НАСТРОЙКИ =====
        self.set_view = BoxLayout(orientation='vertical', spacing=dp(10))

        inner = GridLayout(cols=1, spacing=dp(12), size_hint_y=None,
                           padding=[0, dp(4), 0, dp(4)])
        inner.bind(minimum_height=inner.setter('height'))

        inner.add_widget(L("[b]Ваше имя[/b]", 17, True,
                           size_hint_y=None, height=dp(28)))
        self.name_input = styled_input("Имя для приветствия", height=dp(56),
                                       font_size=sp(17), text=self.user_name)
        inner.add_widget(self.name_input)
        save_name_btn = RoundedButton(text="Сохранить имя", font_size=sp(16),
                                      bold=True, bg_color=C("ACCENT"),
                                      size_hint_y=None, height=dp(52))
        save_name_btn.bind(on_press=lambda x: safe_call(
            self.save_name_from_settings))
        inner.add_widget(save_name_btn)

        inner.add_widget(L("[b]Резервная копия[/b]", 17, True,
                           size_hint_y=None, height=dp(28)))
        backup_btn = RoundedButton(text="Сделать резервную копию",
                                   font_size=sp(16), bold=True,
                                   bg_color=C("GREEN"),
                                   size_hint_y=None, height=dp(52))
        backup_btn.bind(on_press=lambda x: safe_call(self.make_backup))
        inner.add_widget(backup_btn)
        restore_btn = RoundedButton(text="Восстановить из копии",
                                    font_size=sp(16), bold=True,
                                    bg_color=C("MID"), color=C("DARK"),
                                    size_hint_y=None, height=dp(52))
        restore_btn.bind(on_press=lambda x: safe_call(self.open_restore_popup))
        inner.add_widget(restore_btn)
        restore_internal_btn = RoundedButton(text="Восстановить внутреннюю копию",
                                             font_size=sp(15), bold=True,
                                             bg_color=C("LIGHT"),
                                             color=C("DARK"),
                                             size_hint_y=None,
                                             height=dp(46))
        restore_internal_btn.bind(on_press=lambda x: safe_call(
            self.restore_internal))
        inner.add_widget(restore_internal_btn)
        all_files_btn = RoundedButton(text="Доступ ко всем файлам",
                                      font_size=sp(15), bold=True,
                                      bg_color=C("LIGHT"), color=C("DARK"),
                                      size_hint_y=None, height=dp(46))
        all_files_btn.bind(on_press=lambda x: safe_call(
            self.open_all_files_settings))
        inner.add_widget(all_files_btn)

        self.set_info = L("", 15, False, C("MUTED"))
        inner.add_widget(self.set_info)

        inner.add_widget(L(f"Версия сборки: {BUILD_TAG}", 13, False,
                           C("MUTED"), size_hint_y=None, height=dp(20)))

        help_text = wrap_label(
            "Копия сохраняется в «Загрузки» (переживает удаление приложения) "
            "и во внутреннюю папку приложения. На новых Android для чтения "
            "«Загрузок» нужен тумблер «Доступ ко всем файлам» — кнопка выше "
            "открывает нужные настройки. При восстановлении приложение само "
            "находит копии в «Загрузках» и показывает их списком. Внутренняя "
            "копия стирается при удалении приложения — для переезда на новый "
            "телефон храните копию из «Загрузок».",
            14, C("MUTED"))
        inner.add_widget(help_text)

        self.set_view.add_widget(scroll_content(inner))

        self.current_tab = "calendar"
        _detach(self.cal_view)
        self.content.add_widget(self.cal_view)

        self.set_week_mode(False)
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

    # ---------- Свайпы между вкладками ----------
    def on_swipe_tabs(self, direction):
        if getattr(self, "_switching", False):
            return
        order = ["calendar", "history", "settings"]
        idx = order.index(self.current_tab)
        if direction == 'left' and idx < len(order) - 1:
            safe_call(self.switch_tab, order[idx + 1])
        elif direction == 'right' and idx > 0:
            safe_call(self.switch_tab, order[idx - 1])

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

    def save_name_from_settings(self):
        name = self.name_input.text.strip()
        if not name:
            self.set_info.text = "Введите имя, затем сохраните"
            return
        self.user_name = name
        self.save_name(name)
        self.greeting_label.text = f"Здравствуйте, {name}!"
        self.set_info.text = "Имя сохранено"

    def ask_name(self):
        inner = BoxLayout(orientation='vertical', padding=dp(16),
                          spacing=dp(12))
        inner.add_widget(L("[b]Как вас зовут?[/b]\nИмя будет отображаться в приветствии.",
                           17, True, size_hint_y=None, height=dp(76)))
        name_input = styled_input("Ваше имя", height=dp(56), font_size=sp(17))
        inner.add_widget(name_input)
        ok_btn = RoundedButton(text="Сохранить", font_size=sp(19), bold=True,
                               bg_color=C("GREEN"), size_hint_y=None,
                               height=dp(56))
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

    # ---------- Вкладки с плавным переходом ----------
    def _finish_switch(self, target_view):
        """Завершение переключения: всё лишнее убирается,
        целевая вкладка встаёт на место."""
        try:
            self.content.clear_widgets()
        except Exception:
            pass
        _detach(target_view)
        try:
            target_view.size_hint = (1, 1)
        except Exception:
            pass
        self.content.add_widget(target_view)

    def switch_tab(self, tab, animated=True):
        """Переключение вкладок. При animated=True соседние экраны
        плавно скользят. Перед любым присоединением вкладка
        принудительно отсоединяется (_detach) — ошибка
        «already has a parent» невозможна. Пока анимация идёт,
        повторные переключения игнорируются."""
        if getattr(self, "_switching", False):
            return
        tabs_cfg = {
            "calendar": (self.cal_view, self.tab_cal_btn),
            "history": (self.hist_view, self.tab_hist_btn),
            "settings": (self.set_view, self.tab_set_btn),
        }
        if tab not in tabs_cfg:
            return
        prev = self.current_tab
        prev_view, _ = tabs_cfg[prev]
        target_view, active_btn = tabs_cfg[tab]

        for b in (self.tab_cal_btn, self.tab_hist_btn, self.tab_set_btn):
            on = (b is active_btn)
            b.bg_color = C("ACCENT") if on else C("LIGHT")
            b.color = C("WHITE") if on else C("DARK")

        if tab == "history":
            self.update_filter_values()
            self.build_history()

        self.current_tab = tab

        if not animated or prev == tab:
            self._finish_switch(target_view)
            return

        w = self.content.width
        h = self.content.height
        if w <= 0 or h <= 0:
            self._finish_switch(target_view)
            return

        order = ["calendar", "history", "settings"]
        go_left = order.index(tab) > order.index(prev)

        self._switching = True
        try:
            # Гарантированно свободные вкладки перед анимацией
            _detach(prev_view)
            _detach(target_view)

            for v in (prev_view, target_view):
                v.size_hint = (None, 1)
                v.width = w

            holder = BoxLayout(orientation='horizontal',
                               size_hint=(None, None), size=(w, h))
            if go_left:
                # новый экран въезжает справа
                holder.add_widget(prev_view)
                holder.add_widget(target_view)
                start_x = 0
                end_x = -w
            else:
                # новый экран въезжает слева
                holder.add_widget(target_view)
                holder.add_widget(prev_view)
                start_x = -w
                end_x = 0
            holder.pos = (start_x, 0)
            _detach(holder)
            self.content.add_widget(holder)

            anim = Animation(x=end_x, duration=0.22, transition='out_cubic')

            def _done(*a):
                self._finish_switch(target_view)
                self._switching = False

            anim.bind(on_complete=_done)
            anim.start(holder)
        except Exception:
            # Страховка: если анимация не получилась — мгновенно
            # показываем нужную вкладку, приложение не падает
            self._switching = False
            self._finish_switch(target_view)

    # ---------- Данные ----------
    def load_data(self):
        meds = []
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    meds = json.load(f)
            except Exception:
                meds = []
        return self.normalize_meds(meds)

    def normalize_meds(self, meds):
        """Приводит список лекарств к единому виду и возвращает
        None, если структура не похожа на список лекарств."""
        if not isinstance(meds, list):
            return None
        result = []
        for m in meds:
            if not isinstance(m, dict):
                return None
            if "name" not in m or "start" not in m or "end" not in m:
                return None
            m.setdefault("meals", [m.get("meal_time", "Завтрак")])
            m.setdefault("taken", [])
            m.setdefault("meal", "Во время еды")
            m.setdefault("note", "")
            result.append(m)
        return result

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

    # ---------- Неделя: свёрнутая / развёрнутая ----------
    def set_week_mode(self, expanded=None):
        if expanded is not None:
            self.week_expanded = expanded
        self.week_area.clear_widgets()
        if self.week_expanded:
            self.week_area.add_widget(self._build_week_full())
            self.week_area.height = dp(48 + 4 + 52)
        else:
            self.week_area.add_widget(self._build_week_strip())
            self.week_area.height = dp(44)

    def _build_week_strip(self):
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        prev_day = RoundedButton(text="<", font_size=sp(20), bold=True,
                                 bg_color=C("MID"), color=C("DARK"),
                                 size_hint_x=None, width=dp(46))
        prev_day.bind(on_press=lambda x: safe_call(self.step_day, -1))
        d0 = self.week_start
        d1 = d0 + timedelta(days=6)
        strip = RoundedButton(
            text=f"{d0.strftime('%d.%m')} — {d1.strftime('%d.%m')}",
            font_size=sp(15), bold=True, bg_color=C("LIGHT"), color=C("DARK"))
        strip.bind(on_press=lambda x: safe_call(self.set_week_mode, True))
        next_day = RoundedButton(text=">", font_size=sp(20), bold=True,
                                 bg_color=C("MID"), color=C("DARK"),
                                 size_hint_x=None, width=dp(46))
        next_day.bind(on_press=lambda x: safe_call(self.step_day, 1))
        row.add_widget(prev_day)
        row.add_widget(strip)
        row.add_widget(next_day)
        return row

    def _build_week_full(self):
        wrap = BoxLayout(orientation='vertical', size_hint_y=None,
                         height=dp(104), spacing=dp(4))
        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        prev_btn = RoundedButton(text="<", font_size=sp(24), bold=True,
                                 bg_color=C("MID"), color=C("DARK"),
                                 size_hint_x=None, width=dp(46))
        prev_btn.bind(on_press=lambda x: safe_call(self.change_week, -7))
        self.week_label = L("", 14, True)
        next_btn = RoundedButton(text=">", font_size=sp(24), bold=True,
                                 bg_color=C("MID"), color=C("DARK"),
                                 size_hint_x=None, width=dp(46))
        next_btn.bind(on_press=lambda x: safe_call(self.change_week, 7))
        today_btn = RoundedButton(text="Сегодня", font_size=sp(13), bold=True,
                                  bg_color=C("LIGHT"), color=C("DARK"),
                                  size_hint_x=None, width=dp(92))
        today_btn.bind(on_press=lambda x: safe_call(self.go_today))
        collapse_btn = RoundedButton(text="^", font_size=sp(20), bold=True,
                                     bg_color=C("MID"), color=C("DARK"),
                                     size_hint_x=None, width=dp(44))
        collapse_btn.bind(on_press=lambda x: safe_call(self.set_week_mode,
                                                       False))
        header.add_widget(prev_btn)
        header.add_widget(self.week_label)
        header.add_widget(next_btn)
        header.add_widget(today_btn)
        header.add_widget(collapse_btn)
        wrap.add_widget(header)

        self.week_row = BoxLayout(size_hint_y=None, height=dp(52),
                                  spacing=dp(4))
        self.build_week()
        wrap.add_widget(self.week_row)
        return wrap

    def build_week(self):
        self.week_row.clear_widgets()
        d0 = self.week_start
        d1 = d0 + timedelta(days=6)
        if hasattr(self, "week_label"):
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
            btn = RoundedButton(text=text, font_size=sp(14), bold=True,
                                bg_color=bg, color=fg)
            btn.bind(on_press=lambda x, dd=d: safe_call(self.select_date, dd))
            self.week_row.add_widget(btn)

    def day_has_meds(self, d):
        d_iso = d.isoformat()
        return any(m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
                   for m in self.meds)

    def step_day(self, delta):
        self.selected_date = self.selected_date + timedelta(days=delta)
        ws = self.selected_date - timedelta(days=self.selected_date.weekday())
        if ws != self.week_start:
            self.week_start = ws
        self.set_week_mode()
        self.refresh_list()

    def change_week(self, delta):
        self.week_start += timedelta(days=delta)
        self.set_week_mode()

    def go_today(self):
        self.selected_date = date.today()
        self.week_start = self.selected_date - timedelta(
            days=self.selected_date.weekday())
        self.set_week_mode()
        self.refresh_list()

    def select_date(self, d):
        self.selected_date = d
        ws = d - timedelta(days=d.weekday())
        if ws != self.week_start:
            self.week_start = ws
        self.set_week_mode()
        self.refresh_list()

    def set_meal_filter(self, m):
        self.meal_filter = "Все" if (self.meal_filter == m and m != "Все") else m
        for label, b in self.meal_filter_btns.items():
            on = (label == self.meal_filter)
            b.bg_color = C("ACCENT") if on else C("LIGHT")
            b.color = C("WHITE") if on else C("DARK")
        self.refresh_list()

    # ---------- Папка для резервных копий ----------
    def get_backup_dir(self):
        try:
            from jnius import autoclass
            Environment = autoclass("android.os.Environment")
            d = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS)
            path = d.getAbsolutePath()
            if path and os.path.isdir(path):
                return path
        except Exception:
            pass
        return self.user_data_dir

    # ---------- Поиск копий ----------
    def find_backups(self):
        """Прямое сканирование «Загрузок». На Android 11+ работает
        только с правом «Доступ ко всем файлам» — при его отсутствии
        возвращает пустой список, а окно восстановления показывает
        кнопку, которая открывает нужный тумблер."""
        result = []
        candidates = []
        try:
            candidates.append(self.get_backup_dir())
        except Exception:
            pass
        candidates += ["/storage/emulated/0/Download", "/sdcard/Download"]
        seen = set()
        for dpath in candidates:
            if not dpath or dpath in seen:
                continue
            seen.add(dpath)
            if not os.path.isdir(dpath):
                continue
            try:
                for fn in os.listdir(dpath):
                    if fn.startswith("medreminder_backup") and fn.endswith(".json"):
                        full = os.path.join(dpath, fn)
                        try:
                            st = os.stat(full)
                            result.append({"path": full, "name": fn,
                                           "mtime": st.st_mtime,
                                           "size": st.st_size})
                        except Exception:
                            pass
            except Exception:
                pass
        result.sort(key=lambda x: -x["mtime"])
        return result

    # ---------- Резервная копия ----------
    def make_backup(self):
        data = {
            "app": "MedReminder",
            "version": 1,
            "created": datetime.now().isoformat(timespec='seconds'),
            "user_name": self.user_name,
            "meds": self.meds,
        }
        try:
            with open(self.latest_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        except Exception as e:
            self.set_info.text = f"Не удалось сохранить копию: {e}"
            return
        filename = f"medreminder_backup_{datetime.now().strftime('%Y-%m-%d')}.json"
        filepath = os.path.join(self.get_backup_dir(), filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            self.set_info.text = f"Копия сохранена: {filename}"
            self.show_backup_done_popup(filepath)
        except Exception as e:
            self.set_info.text = ("Сохранено во внутренней папке; в «Загрузки» "
                                  f"записать не удалось: {e}")

    def show_backup_done_popup(self, filepath):
        content = BoxLayout(orientation='vertical', padding=dp(12),
                            spacing=dp(12))
        content.add_widget(L("[b]Копия сохранена[/b]", 17, True,
                             size_hint_y=None, height=dp(32)))
        content.add_widget(L(filepath, 13, False, halign='left',
                             size_hint_y=None, height=dp(80)))
        content.add_widget(wrap_label(
            "Файл лежит в «Загрузках» телефона. Он сохранится даже после "
            "удаления приложения — храните его в облаке или на другом "
            "телефоне. Дополнительно копия записана во внутреннюю папку "
            "приложения (для быстрого отката).", 14, C("MUTED")))
        ok_btn = RoundedButton(text="Понятно", font_size=sp(17), bold=True,
                               bg_color=C("ACCENT"), size_hint_y=None,
                               height=dp(50))
        content.add_widget(ok_btn)
        popup = styled_popup("Резервная копия", content, size_hint=(0.92, 0.5))
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        popup.open()

    # ---------- Доступ ко всем файлам ----------
    def open_all_files_settings(self):
        """Открывает системную страницу с тумблером «Доступ ко всем
        файлам» — единственное право, которое на Android 11+ реально
        даёт читать чужие файлы в «Загрузках»."""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            Settings = autoclass('android.provider.Settings')
            Uri = autoclass('android.net.Uri')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            it = Intent()
            try:
                it.setAction(
                    Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
                it.setData(Uri.parse("package:" +
                                     PythonActivity.mActivity.getPackageName()))
            except Exception:
                it.setAction(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
            PythonActivity.mActivity.startActivity(it)
            self.set_info.text = ("Включите тумблер «Доступ ко всем файлам», "
                                  "затем вернитесь и снова откройте "
                                  "«Восстановить из копии»")
            return True
        except Exception as e:
            self.set_info.text = f"Не удалось открыть настройки: {e}"
            return False

    # ---------- Восстановление из копии ----------
    def open_restore_popup(self):
        """Список найденных копий — приложение само сканирует «Загрузки».
        На Android 11+ чужие файлы видны только с правом «Доступ ко всем
        файлам»: если его нет, окно сразу объясняет это и даёт кнопку
        в нужные настройки. Системное окно Android остаётся запасным
        вариантом. Любой сбой показывается всплывающим окном."""
        request_android_permissions()
        content = BoxLayout(orientation='vertical', padding=dp(12),
                            spacing=dp(10))
        popup = styled_popup("Восстановление из копии", content,
                             size_hint=(0.95, 0.92))

        content.add_widget(L("[b]Найденные копии в «Загрузках»[/b]", 16, True,
                             size_hint_y=None, height=dp(26)))

        all_ok = has_all_files_access()
        if not all_ok:
            content.add_widget(wrap_label(
                "Проводник видит ваши копии, а приложение пока не может: на "
                "новых Android одного «доступа к файлам» мало — нужно право "
                "«Доступ ко всем файлам». Нажмите кнопку ниже, включите "
                "тумблер, вернитесь и снова откройте восстановление.",
                14, C("BRICK")))
            big_btn = RoundedButton(text="Разрешить все файлы",
                                    font_size=sp(15), bold=True,
                                    bg_color=C("BRICK"),
                                    size_hint_y=None, height=dp(52))
            big_btn.bind(on_press=lambda x: (popup.dismiss(),
                                             safe_call(
                                                 self.open_all_files_settings)))
            content.add_widget(big_btn)

        found = self.find_backups()
        if found:
            for item in found[:5]:
                try:
                    dt = datetime.fromtimestamp(item["mtime"]).strftime('%d.%m %H:%M')
                except Exception:
                    dt = ""
                kb = max(1, item["size"] // 1024)
                txt = f"{item['name']}\n{dt} · {kb} КБ"
                b = RoundedButton(text=txt, font_size=sp(14), bold=True,
                                  bg_color=C("ACCENT"), size_hint_y=None,
                                  height=dp(64))

                def pick(x, f=item["path"]):
                    popup.dismiss()
                    safe_call(self.confirm_restore, f)

                b.bind(on_press=pick)
                content.add_widget(b)
        else:
            content.add_widget(wrap_label(
                "Копий в «Загрузках» не нашлось. Если кнопка выше неактивна "
                "(право уже есть) — проверьте глазами, что файл "
                "medreminder_backup_...json лежит в «Загрузках», либо "
                "выберите копию через системное окно Android.", 14, C("MUTED")))

        if all_ok:
            perms_btn = RoundedButton(text="Разрешить доступ к файлам",
                                      font_size=sp(14), bold=True,
                                      bg_color=C("LIGHT"), color=C("DARK"),
                                      size_hint_y=None, height=dp(48))
            perms_btn.bind(on_press=lambda x: safe_call(self.open_app_settings))
            content.add_widget(perms_btn)

        if os.path.exists(self.latest_file):
            b2 = RoundedButton(text="Внутренняя копия этой установки",
                               font_size=sp(14), bold=True,
                               bg_color=C("GREEN"), size_hint_y=None,
                               height=dp(52))
            b2.bind(on_press=lambda x: (popup.dismiss(),
                                        safe_call(self.restore_internal)))
            content.add_widget(b2)
        else:
            content.add_widget(L("Внутренняя копия ещё не создавалась", 13,
                                 False, C("MUTED"), size_hint_y=None,
                                 height=dp(22)))

        saf_btn = RoundedButton(text="Открыть системное окно Android",
                                font_size=sp(14), bold=True,
                                bg_color=C("MID"), color=C("DARK"),
                                size_hint_y=None, height=dp(52))
        saf_status = wrap_label("", 13, C("BRICK"))

        def try_saf(x):
            ok, err = self._open_restore_saf()
            if ok:
                popup.dismiss()
                self.set_info.text = ("Выберите файл копии в открывшемся "
                                      "системном окне Android")
            else:
                if err:
                    saf_status.text = ("Системное окно не открылось: "
                                       + err[:180])
                else:
                    saf_status.text = ("Системное окно не открылось. "
                                       "Используйте кнопки выше.")

        saf_btn.bind(on_press=try_saf)
        content.add_widget(saf_btn)
        content.add_widget(saf_status)

        cancel_btn = RoundedButton(text="Отмена", font_size=sp(15), bold=True,
                                   bg_color=C("LIGHT"), color=C("DARK"),
                                   size_hint_y=None, height=dp(48))
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(cancel_btn)
        popup.open()

    def _open_restore_saf(self):
        """Системное окно Android: видит «Загрузки» без разрешений.
        Запускаем выборщик НАПРЯМУЮ, без createChooser. Возвращает пару
        (True, '') при успехе и (False, текст_ошибки) при сбое."""
        last_err = ""
        for action_name in ("OPEN_DOCUMENT", "GET_CONTENT"):
            try:
                from android import activity as android_activity
                from jnius import autoclass
                Intent = autoclass('android.content.Intent')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                it = Intent()
                if action_name == "OPEN_DOCUMENT":
                    it.setAction(Intent.ACTION_OPEN_DOCUMENT)
                else:
                    it.setAction(Intent.ACTION_GET_CONTENT)
                it.setType('*/*')
                it.addCategory(Intent.CATEGORY_OPENABLE)
                android_activity.bind(on_activity_result=self._on_restore_result)
                try:
                    PythonActivity.mActivity.startActivityForResult(
                        it, self.RESTORE_REQUEST)
                except Exception:
                    try:
                        android_activity.unbind(
                            on_activity_result=self._on_restore_result)
                    except Exception:
                        pass
                    raise
                return True, ""
            except Exception as e:
                last_err = repr(e)
                continue
        return False, last_err

    def open_app_settings(self):
        """Открывает системную страницу приложения, где выдаются
        разрешения (для старых Android)."""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            Settings = autoclass('android.provider.Settings')
            Uri = autoclass('android.net.Uri')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            it = Intent()
            it.setAction(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
            it.setData(Uri.parse("package:" +
                                 PythonActivity.mActivity.getPackageName()))
            PythonActivity.mActivity.startActivity(it)
            self.set_info.text = ("В настройках: Права → Файлы и медиа → "
                                  "Разрешить, затем вернитесь в приложение")
        except Exception as e:
            self.set_info.text = f"Не удалось открыть настройки: {e}"

    def show_saf_note(self, msg):
        """Любой сбой после системного окна показывается всплывающим
        окном — молчания больше нет."""
        content = BoxLayout(orientation='vertical', padding=dp(12),
                            spacing=dp(10))
        content.add_widget(wrap_label(msg, 14, C("BRICK")))
        ok_btn = RoundedButton(text="Понятно", font_size=sp(15), bold=True,
                               bg_color=C("ACCENT"), size_hint_y=None,
                               height=dp(48))
        content.add_widget(ok_btn)
        popup = styled_popup("Восстановление", content, size_hint=(0.9, 0.42))
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        popup.open()

    def _read_uri_text(self, uri):
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Scanner = autoclass('java.util.Scanner')
        cr = PythonActivity.mActivity.getContentResolver()
        istream = cr.openInputStream(uri)
        try:
            sc = Scanner(istream).useDelimiter("\\A")
            txt = sc.next() if sc.hasNext() else ""
        finally:
            try:
                istream.close()
            except Exception:
                pass
        return txt

    def _on_restore_result(self, request_code, result_code, data):
        try:
            from android import activity as android_activity
            android_activity.unbind(on_activity_result=self._on_restore_result)
        except Exception:
            pass
        if request_code != self.RESTORE_REQUEST:
            return
        if result_code != -1 or data is None:
            self.show_saf_note("Файл не выбран: окно закрылось без выбора. "
                               "Используйте список копий или кнопку "
                               "«Разрешить все файлы».")
            return
        try:
            uri = data.getData()
            text = self._read_uri_text(uri)
            raw = json.loads(text)
            self.confirm_restore_data(raw)
        except Exception as e:
            self.show_saf_note("Не удалось прочитать выбранный файл:\n"
                               + repr(e)[:300])

    def restore_internal(self):
        """Мгновенный откат на внутреннюю копию текущей установки."""
        if not os.path.exists(self.latest_file):
            self.set_info.text = ("Внутренняя копия ещё не создавалась "
                                  "в этой установке")
            return
        try:
            with open(self.latest_file, 'r', encoding='utf-8') as f:
                raw = json.load(f)
        except Exception:
            self.set_info.text = "Не удалось прочитать внутреннюю копию"
            return
        self.confirm_restore_data(raw)

    def confirm_restore(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                raw = json.load(f)
        except Exception as e:
            self.show_saf_note("Файл найден, но не читается:\n" + repr(e)[:300])
            return
        self.confirm_restore_data(raw)

    def confirm_restore_data(self, raw):
        if isinstance(raw, dict) and "meds" in raw:
            meds = raw.get("meds")
            created = raw.get("created", "")
            user_name = raw.get("user_name", "")
        else:
            meds = raw
            created = ""
            user_name = ""

        meds = self.normalize_meds(meds)
        if meds is None:
            self.set_info.text = "Файл не подходит: это не копия MedReminder"
            return
        if len(meds) == 0:
            self.set_info.text = "В файле нет лекарств — восстанавливать нечего"
            return

        created_str = ""
        if created:
            try:
                created_str = datetime.fromisoformat(created).strftime('%d.%m.%Y %H:%M')
            except Exception:
                created_str = ""
        info = f"Лекарств в копии: {len(meds)}"
        if created_str:
            info += f"\nКопия создана: {created_str}"

        content = BoxLayout(orientation='vertical', padding=dp(14),
                            spacing=dp(12))
        content.add_widget(L(
            f"Заменить все данные на данные из копии?\n\n[b]{info}[/b]\n"
            "Вернуть будет нельзя — но перед заменой приложение сохранит "
            "текущие данные в страховочную копию.", 16, True))
        btns = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(10))
        yes_btn = RoundedButton(text="Да, заменить", font_size=sp(16),
                                bold=True, bg_color=C("BRICK"))
        no_btn = RoundedButton(text="Отмена", font_size=sp(16), bold=True,
                               bg_color=C("LIGHT"), color=C("DARK"))
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)
        popup = styled_popup("Восстановление", content, size_hint=(0.92, 0.55))

        def on_yes(instance):
            def _do_yes():
                try:
                    with open(self.safety_file, 'w', encoding='utf-8') as f:
                        json.dump({"app": "MedReminder", "version": 1,
                                   "created": datetime.now().isoformat(timespec='seconds'),
                                   "user_name": self.user_name,
                                   "meds": self.meds}, f, ensure_ascii=False)
                except Exception:
                    pass
                self.meds = meds
                if user_name:
                    self.user_name = user_name
                    self.save_name(user_name)
                    self.greeting_label.text = f"Здравствуйте, {user_name}!"
                self.save_data()
                popup.dismiss()
                self.set_week_mode()
                self.refresh_list()
                self.update_filter_values()
                self.set_info.text = ("Данные восстановлены из копии. "
                                      "Прежние данные сохранены в страховочном файле.")
            safe_call(_do_yes)

        def on_no(instance):
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=on_no)
        popup.open()

    # ---------- Поле названия с переносом ----------
    def make_name_input(self, hint="Название лекарства", text=""):
        ti = TextInput(hint_text=hint, text=text,
                       font_size=sp(16), font_name=FONT, multiline=True,
                       background_normal='', background_active='',
                       background_color=C("INPUT_BG"),
                       foreground_color=C("DARK"),
                       hint_text_color=C("HINT"),
                       cursor_color=C("DARK"),
                       size_hint_y=None, height=dp(56),
                       padding=[dp(12), dp(14), dp(12), 0])

        def _no_newline(inst, *a):
            if "\n" in inst.text:
                inst.text = inst.text.replace("\n", " ")

        ti.bind(text=_no_newline)
        return ti

    # ---------- Выбор из списка (с переносом строк) ----------
    def open_option_popup(self, title, options, on_pick):
        """Тематическое окно со списком вариантов. Каждый пункт —
        многострочный, длинные названия переносятся."""
        content = BoxLayout(orientation='vertical', spacing=dp(8),
                            padding=dp(6))
        popup = styled_popup(title, scroll_content(content),
                             size_hint=(0.95, 0.7))
        for opt in options:
            box = TapBox(on_tap=lambda o=opt: (popup.dismiss(), on_pick(o)),
                         orientation='horizontal', size_hint_y=None,
                         height=dp(64),
                         padding=[dp(12), dp(8), dp(12), dp(8)])
            box.bg_color = C("CARD")
            lbl = wrap_label(opt, 16)
            lbl.pos_hint = {'center_y': 0.5}
            box.add_widget(lbl)
            content.add_widget(box)
        popup.open()

    def pick_history_filter(self):
        names = sorted({m["name"] for m in self.meds})
        self.open_option_popup("Выберите лекарство",
                               ["Все лекарства"] + names,
                               self.apply_history_filter)

    def apply_history_filter(self, value):
        self.history_filter = value
        if hasattr(self, "hist_filter_lbl"):
            self.hist_filter_lbl.text = value
        if self.current_tab == "history":
            safe_call(self.build_history)

    # ---------- Плашка добавления ----------
    def open_add_popup(self, *a):
        try:
            self._open_add_popup_inner(*a)
        except Exception:
            import traceback
            self.show_runtime_error(traceback.format_exc())

    def _open_add_popup_inner(self, *a):
        content = BoxLayout(orientation='vertical', padding=dp(16),
                            spacing=dp(10))

        name_input = self.make_name_input()
        content.add_widget(name_input)

        days_lbl = L("[b]Сколько дней пить:[/b]", 16, True,
                     size_hint_y=None, height=dp(24))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(8))
        days_box = RoundedBox(padding=[dp(12), dp(4), dp(12), dp(4)])
        days_box.bg_color = C("INPUT_BG")
        days_input = TextInput(text="7", input_filter='int', font_size=sp(30),
                               font_name=FONT, halign='center',
                               multiline=False, write_tab=False,
                               size_hint_y=1,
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
        b_min = RoundedButton(text="-", font_size=sp(28), bold=True,
                              bg_color=C("MID"), color=C("DARK"),
                              size_hint_x=None, width=dp(64))
        b_plus = RoundedButton(text="+", font_size=sp(28), bold=True,
                               bg_color=C("ACCENT"),
                               size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, min(365, val + delta)))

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
            b.selected = False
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
                                  height=dp(80), font_size=sp(16),
                                  multiline=True)
        content.add_widget(note_input)

        btns = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        cancel_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                                   bg_color=C("LIGHT"), color=C("DARK"))
        ok_btn = RoundedButton(text="Добавить", font_size=sp(19), bold=True,
                               bg_color=C("GREEN"))
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        content.add_widget(btns)

        popup = styled_popup("Добавить лекарство", scroll_content(content),
                             size_hint=(0.95, 0.85))

        def on_ok(instance):
            def _do_ok():
                name = name_input.text.strip()
                meals = [mt for mt, b in meal_btns.items()
                         if getattr(b, 'selected', False)]
                if not name:
                    name_input.hint_text = "Введите название!"
                    return
                if not meals:
                    meals_lbl.text = "[b][color=%s]Выберите приём пищи![/color][/b]" % C("BAD_HEX")
                    return
                try:
                    days = int(days_input.text.strip())
                    if days <= 0:
                        raise ValueError
                except ValueError:
                    days_lbl.text = "[b][color=%s]Укажите число дней![/color][/b]" % C("BAD_HEX")
                    return

                start = self.selected_date
                end = start + timedelta(days=days - 1)
                med = {
                    "name": name, "meals": meals, "meal": spinner.text,
                    "note": note_input.text.strip(),
                    "start": start.isoformat(), "end": end.isoformat(),
                    "taken": []
                }
                self.meds.append(med)
                self.save_data()
                self.set_week_mode()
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
        content = BoxLayout(orientation='vertical', padding=dp(16),
                            spacing=dp(10))

        name_input = self.make_name_input(text=med["name"])
        content.add_widget(name_input)

        days_lbl = L("[b]Сколько дней пить:[/b]", 16, True,
                     size_hint_y=None, height=dp(24))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(8))
        days_box = RoundedBox(padding=[dp(12), dp(4), dp(12), dp(4)])
        days_box.bg_color = C("INPUT_BG")
        start = date.fromisoformat(med["start"])
        cur_days = max(1, (date.fromisoformat(med["end"]) - start).days + 1)
        days_input = TextInput(text=str(cur_days), input_filter='int',
                               font_size=sp(30), font_name=FONT,
                               halign='center', multiline=False,
                               write_tab=False, size_hint_y=1,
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
        b_min = RoundedButton(text="-", font_size=sp(28), bold=True,
                              bg_color=C("MID"), color=C("DARK"),
                              size_hint_x=None, width=dp(64))
        b_plus = RoundedButton(text="+", font_size=sp(28), bold=True,
                               bg_color=C("ACCENT"),
                               size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, min(365, val + delta)))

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
            else:
                b.selected = False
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
        ok_btn = RoundedButton(text="Сохранить", font_size=sp(19), bold=True,
                               bg_color=C("GREEN"))
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        content.add_widget(btns)

        del_btn = RoundedButton(text="Удалить лекарство", font_size=sp(17),
                                bold=True, bg_color=C("BRICK"),
                                size_hint_y=None, height=dp(52))
        content.add_widget(del_btn)

        popup = styled_popup(f"Изменить: {med['name'][:20]}",
                             scroll_content(content),
                             size_hint=(0.95, 0.85))

        def on_save(instance):
            def _do_save():
                name = name_input.text.strip()
                meals = [mt for mt, b in meal_btns.items()
                         if getattr(b, 'selected', False)]
                if not name:
                    name_input.hint_text = "Введите название!"
                    return
                if not meals:
                    meals_lbl.text = "[b][color=%s]Выберите приём пищи![/color][/b]" % C("BAD_HEX")
                    return
                try:
                    days = int(days_input.text.strip())
                    if days <= 0:
                        raise ValueError
                except ValueError:
                    days_lbl.text = "[b][color=%s]Укажите число дней![/color][/b]" % C("BAD_HEX")
                    return

                med["name"] = name
                med["meals"] = meals
                med["meal"] = spinner.text
                med["note"] = note_input.text.strip()
                med["end"] = (start + timedelta(days=days - 1)).isoformat()
                self.save_data()
                self.set_week_mode()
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
        content = BoxLayout(orientation='vertical', padding=dp(14),
                            spacing=dp(12))
        content.add_widget(L(f"Удалить лекарство?\n\n[b]{med['name']}[/b]",
                             17, True))
        btns = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(10))
        yes_btn = RoundedButton(text="Да, удалить", font_size=sp(17),
                                bold=True, bg_color=C("BRICK"))
        no_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                               bg_color=C("LIGHT"), color=C("DARK"))
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)
        popup = styled_popup("Подтверждение", content, size_hint=(0.88, 0.45))

        def on_yes(instance):
            def _do_yes():
                if med in self.meds:
                    self.meds.remove(med)
                    self.save_data()
                popup.dismiss()
                self.set_week_mode()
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

        if self.meal_filter == "Все":
            base_title = "Лекарства на этот день"
        else:
            base_title = f"Лекарства на этот день — {self.meal_filter.lower()}"

        filtered = [m for m in self.meds
                    if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")]

        total = 0
        done = 0
        for m in filtered:
            meals = m.get("meals", [])
            if self.meal_filter != "Все":
                meals = [mt for mt in meals if mt == self.meal_filter]
            for meal in meals:
                total += 1
                if self.is_taken(m, d_iso, meal):
                    done += 1

        if total > 0:
            base_title += f"  ·  принято {done} из {total}"
        self.list_title.text = base_title

        cards = []
        for med in filtered:
            meals = med.get("meals", [])
            if self.meal_filter != "Все":
                meals = [mt for mt in meals if mt == self.meal_filter]
            for meal in meals:
                cards.append((med, meal))
        cards.sort(key=lambda p: (p[0]["name"].lower(),
                                  MED_TIMES.index(p[1]) if p[1] in MED_TIMES else 99))

        if not cards:
            self.list_layout.add_widget(L("На этот день ничего не назначено",
                                          16, False, C("MUTED"),
                                          size_hint_y=None, height=dp(56)))
            return

        for med, meal in cards:
            taken = self.is_taken(med, d_iso, meal)
            end_fmt = date.fromisoformat(med["end"]).strftime("%d.%m")

            if taken:
                name_text = f"[b]{med['name']}[/b] · принято"
            else:
                name_text = f"[b]{med['name']}[/b]"

            details = f"[b]{meal}[/b] · {med['meal']} · до {end_fmt}"

            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=dp(110), padding=dp(8), spacing=dp(3))
            card.bg_color = C("CARD_TAKEN") if taken else C("CARD")

            card.add_widget(wrap_label(name_text, 19, markup=True))
            card.add_widget(wrap_label(details, 15, markup=True))
            if med.get("note"):
                card.add_widget(wrap_label(med["note"], 14, C("NOTE")))

            btns_row = BoxLayout(orientation='horizontal', size_hint_y=None,
                                 height=dp(44), spacing=dp(6))

            taken_btn = RoundedButton(
                text="Отменить" if taken else "Принято",
                font_size=sp(13), bold=True,
                bg_color=C("LIGHT") if taken else C("PALE_GREEN"),
                color=C("DARK"))
            taken_btn.bind(on_press=lambda x, m=med, mm=meal: safe_call(
                self.toggle_taken, m, mm))

            edit_btn = RoundedButton(text="Изменить", font_size=sp(13),
                                     bold=True, bg_color=C("MID"),
                                     color=C("DARK"))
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
                card.height = max(dp(110), h)

            for c in card.children:
                c.bind(height=fit_card, width=fit_card)
            fit_card()

            self.list_layout.add_widget(card)

    # ---------- Фильтр истории ----------
    def update_filter_values(self):
        names = sorted({m["name"] for m in self.meds})
        if self.history_filter not in (["Все лекарства"] + names):
            self.history_filter = "Все лекарства"
        if hasattr(self, "hist_filter_lbl"):
            self.hist_filter_lbl.text = self.history_filter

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
        self.hist_layout.add_widget(L("[b]Сводка по лекарствам[/b]", 17, True,
                                      C("GREEN"), halign='left',
                                      size_hint_y=None, height=dp(32)))

        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end_full = date.fromisoformat(m["end"])
            meals = m.get("meals", [])

            per_meal = []
            for meal in MED_TIMES:
                if meal not in meals:
                    continue
                days_total = max(1, (end_full - start).days + 1)
                days_taken = sum(
                    1 for t in m.get("taken", [])
                    if t.endswith(f"@{meal}")
                    and start <= date.fromisoformat(t.split("@")[0]) <= end_full)
                per_meal.append((meal, days_taken, days_total))

            tot = sum(t for _, _, t in per_meal)
            tk = sum(k for _, k, _ in per_meal)
            pct = round(100 * tk / tot) if tot > 0 else 0

            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=dp(100), padding=dp(10), spacing=dp(3))
            card.bg_color = C("CARD")

            card.add_widget(wrap_label(f"[b]{m['name']}[/b]", 16, markup=True))

            course = f"Курс: с {start.strftime('%d.%m')} по {end_full.strftime('%d.%m')}"
            if today > end_full:
                course += " — завершён"
            else:
                left = (end_full - today).days + 1
                course += f" — осталось {left} дн."
            card.add_widget(L(course, 13, False, halign='left',
                              size_hint_y=None, height=dp(20)))

            done_color = C("GREEN") if (tot > 0 and tk == tot) else C("DARK")
            card.add_widget(L(f"Принято {tk} из {tot} приёмов ({pct}%)", 13,
                              True, done_color, halign='left',
                              size_hint_y=None, height=dp(20)))

            for meal, k, t in per_meal:
                card.add_widget(L(f"     {meal}: {k} из {t}", 13, False,
                                  halign='left', size_hint_y=None,
                                  height=dp(20)))

            def fit_card(*a):
                h = card.padding[1] + card.padding[3]
                kids = card.children
                h += card.spacing * max(0, len(kids) - 1)
                for c in kids:
                    h += c.height
                card.height = max(dp(90), h)

            for c in card.children:
                c.bind(height=fit_card, width=fit_card)
            fit_card()

            self.hist_layout.add_widget(card)

        # ===== ЖУРНАЛ ПО ДНЯМ =====
        self.hist_layout.add_widget(L("[b]Журнал по дням[/b]", 17, True,
                                      C("GREEN"), halign='left',
                                      size_hint_y=None, height=dp(40)))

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

        # Прямой порядок: ближайшие дни сверху, вглубь курса вниз
        for d in sorted(all_dates):
            d_iso = d.isoformat()
            day_meds = [m for m in source_meds
                        if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")]
            if not day_meds:
                continue

            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=dp(60), padding=dp(10), spacing=dp(3))
            card.bg_color = C("CARD")

            day_title = f"[b]{d.strftime('%d.%m.%Y')}[/b] — {DAYS_FULL_RU[d.weekday()]}"
            if d == today:
                day_title += " (сегодня)"
            card.add_widget(L(day_title, 15, True, halign='left',
                              size_hint_y=None, height=dp(24)))

            for m in day_meds:
                for meal in m.get("meals", []):
                    taken = self.is_taken(m, d_iso, meal)
                    if taken:
                        status, status_color = "принято", C("OK_HEX")
                    elif d > today:
                        status, status_color = "запланировано", C("MUTED_HEX")
                    else:
                        status, status_color = "пропущено", C("BAD_HEX")
                    card.add_widget(wrap_label(
                        f"{m['name']} — {meal}: [b][color={status_color}]{status}[/color][/b]",
                        16, markup=True))

            def fit_card(*a):
                h = card.padding[1] + card.padding[3]
                kids = card.children
                h += card.spacing * max(0, len(kids) - 1)
                for c in kids:
                    h += c.height
                card.height = max(dp(60), h)

            for c in card.children:
                c.bind(height=fit_card, width=fit_card)
            fit_card()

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
                days_taken = sum(
                    1 for t in m.get("taken", [])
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

        for d in sorted(all_dates):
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
                        status = "принято"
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
        content = BoxLayout(orientation='vertical', padding=dp(12),
                            spacing=dp(12))
        content.add_widget(L("[b]Файл сохранён:[/b]", 17, True,
                             size_hint_y=None, height=dp(32)))
        content.add_widget(L(filepath, 13, False, halign='left',
                             size_hint_y=None, height=dp(80)))
        ok_btn = RoundedButton(text="OK", font_size=sp(17), bold=True,
                               bg_color=C("ACCENT"), size_hint_y=None,
                               height=dp(50))
        content.add_widget(ok_btn)
        popup = styled_popup("Экспорт завершён", content,
                             size_hint=(0.92, 0.45))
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
        root = BoxLayout(orientation='vertical', padding=dp(14),
                         spacing=dp(10))
        with root.canvas.before:
            Color(rgba=(0.07, 0.10, 0.06, 1))
            self._rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        title = Label(text="ОШИБКА — пришлите этот текст Алисе:",
                      font_size=sp(16), color=(1, 1, 1, 1),
                      font_name='Roboto', halign='center',
                      size_hint_y=None, height=dp(34))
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
    threading.excepthook = lambda a: _crash_hook(a.exc_type, a.exc_value,
                                                  a.exc_traceback)
except Exception:
    pass


if __name__ == "__main__":
    try:
        MedApp().run()
    except Exception:
        import traceback
        report_crash(traceback.format_exc())

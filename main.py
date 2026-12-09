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
from kivy.graphics import Color, Rectangle, RoundedRectangle
from datetime import date, timedelta, datetime
import json
import os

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

ACCENT = (0.33, 0.60, 0.20, 1)
GREEN = (0.20, 0.46, 0.18, 1)
LIGHT = (0.85, 0.92, 0.78, 1)
MID = (0.58, 0.75, 0.44, 1)
DARK = (0.13, 0.20, 0.10, 1)
WHITE = (1, 1, 1, 1)
PALE_MINT = (0.74, 0.87, 0.58, 1)
PALE_GREEN = (0.52, 0.74, 0.34, 1)
BRICK = (0.58, 0.27, 0.21, 1)
BG = (0.93, 0.96, 0.89, 1)
CARD = (1, 1, 1, 1)
TRANSPARENT = (1, 1, 1, 0)
NOTE_COLOR = (0.30, 0.40, 0.24, 1)


def styled_popup(title, content, size_hint=(0.95, 0.9)):
    """Светлая зелёная плашка вместо тёмной темы Kivy.
    Заголовок — по центру, жирным шрифтом приложения."""
    p = Popup(title=title, content=content, size_hint=size_hint,
              auto_dismiss=False, title_size=sp(22),
              title_color=DARK, title_font=FONT, title_align='center',
              separator_color=ACCENT, background_color=BG)
    try:
        p.background = ''
    except Exception:
        pass
    return p


def scroll_content(inner):
    """Оборачивает содержимое плашки в прокрутку: длинное всегда долистывается,
    и исчезает пустой промежуток над полями."""
    inner.size_hint_y = None
    inner.bind(minimum_height=inner.setter('height'))
    sv = ScrollView(bar_width=0)
    sv.add_widget(inner)
    return sv


def wrap_label(text, size, color=DARK):
    """Метка с переносом по ширине: высота подстраивается под текст."""
    lbl = Label(text=text, font_size=sp(size), color=color, font_name=FONT,
                halign='left', valign='top', size_hint_y=None, markup=False)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(18), ts[1])))
    return lbl


def plain_label(text, size, color=WHITE):
    """Метка БЕЗ разметки для текстов ошибок. Высота тянется за текстом."""
    lbl = Label(text=text, font_size=sp(size), color=color,
                font_name='Roboto', halign='left', valign='top',
                size_hint_y=None)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(20), ts[1])))
    return lbl


class SpinnerOption(Button):
    """Светлая строка выпадающего списка.
    По умолчанию Kivy рисует тёмно-серые строки — переделываем на белые."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = WHITE
        self.background_disabled_color = WHITE
        self.color = DARK
        self.font_name = FONT
        self.font_size = sp(16)
        self.height = dp(48)


class RoundedButton(Button):
    """Скруглённая кнопка. Штатную подложку делаем прозрачной,
    иначе белая заливка закрашивает наш зелёный скруглённый фон."""
    bg_color = ListProperty(ACCENT)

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
            self.color = WHITE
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
    bg_color = ListProperty(CARD)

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


def L(text="", size=16, bold=False, color=DARK, halign="center", **kw):
    lbl = Label(text=text, font_size=sp(size), bold=bold, color=color,
                font_name=FONT, halign=halign, valign="middle",
                markup=True, **kw)
    lbl.bind(size=lbl.setter('text_size'))
    return lbl


class MedApp(App):
    def build(self):
        self.title = "MedReminder"
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")

        self.meds = self.load_data()
        self.user_name = self.load_name()
        self.selected_date = date.today()
        self.selected_med = None
        self.history_filter = "Все лекарства"
        self.meal_filter = "Все"
        self.week_start = self.selected_date - timedelta(days=self.selected_date.weekday())

        self.main_root = self.build_main_ui()
        splash = self.build_splash()
        Clock.schedule_once(self.show_main, 3.0)
        return splash

    # ---------- Диагностика ошибок ----------
    def show_runtime_error(self, tb_text):
        """Показывает ошибку целиком, не убивая приложение.
        Дубль пишется в файл в памяти приложения."""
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
            lay.add_widget(plain_label(tb_text, 12, WHITE))
            sv = ScrollView(bar_width=dp(6))
            sv.add_widget(lay)
            p = Popup(title="Ошибка в приложении", content=sv,
                      size_hint=(0.97, 0.9), auto_dismiss=True,
                      title_size=sp(16), title_color=WHITE,
                      title_font='Roboto')
            p.open()
        except Exception:
            pass

    # ---------- Заставка ----------
    def build_splash(self):
        lay = FloatLayout()
        with lay.canvas.before:
            lay._bg_col = Color(rgba=BG)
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
        t1 = L("[b]MedReminder[/b]", 34, True, DARK,
               size_hint_y=None, height=dp(50))
        t2 = L("[b]Среди пилюлек[/b]", 20, True, GREEN,
               size_hint_y=None, height=dp(30))
        t3 = L("[b]Сделал: artemkann112[/b]", 17, True, DARK,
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
            self._bg_col = Color(rgba=BG)
            self._bg_rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        self.greeting_label = L(f"Здравствуйте, {self.user_name}!" if self.user_name else "",
                                18, True, DARK, size_hint_y=None, height=dp(30))
        root.add_widget(self.greeting_label)

        tabs = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.tab_cal_btn = RoundedButton(text="Календарь", font_size=sp(18), bold=True, bg_color=ACCENT)
        self.tab_hist_btn = RoundedButton(text="История", font_size=sp(18), bold=True, bg_color=LIGHT, color=DARK)
        self.tab_cal_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: self.switch_tab("history"))
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        # ===== КАЛЕНДАРЬ =====
        self.cal_view = BoxLayout(orientation='vertical', spacing=dp(8))

        week_header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        prev_btn = RoundedButton(text="<", font_size=sp(26), bold=True, bg_color=MID,
                                 size_hint_x=None, width=dp(58))
        prev_btn.bind(on_press=lambda x: self.change_week(-7))
        next_btn = RoundedButton(text=">", font_size=sp(26), bold=True, bg_color=MID,
                                 size_hint_x=None, width=dp(58))
        next_btn.bind(on_press=lambda x: self.change_week(7))
        self.week_label = L("", 16, True, DARK)
        today_btn = RoundedButton(text="Сегодня", font_size=sp(14), bold=True,
                                  bg_color=LIGHT, color=DARK,
                                  size_hint_x=None, width=dp(102))
        today_btn.bind(on_press=lambda x: self.go_today())
        week_header.add_widget(prev_btn)
        week_header.add_widget(self.week_label)
        week_header.add_widget(next_btn)
        week_header.add_widget(today_btn)
        self.cal_view.add_widget(week_header)

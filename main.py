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
import sys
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
    inner.size_hint_y = None
    inner.bind(minimum_height=inner.setter('height'))
    sv = ScrollView(bar_width=0)
    sv.add_widget(inner)
    return sv


def wrap_label(text, size, color=DARK):
    lbl = Label(text=text, font_size=sp(size), color=color, font_name=FONT,
                halign='left', valign='top', size_hint_y=None, markup=False)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(18), ts[1])))
    return lbl


def plain_label(text, size, color=WHITE):
    lbl = Label(text=text, font_size=sp(size), color=color,
                font_name='Roboto', halign='left', valign='top',
                size_hint_y=None)
    lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
    lbl.bind(texture_size=lambda inst, ts: setattr(inst, 'height',
                                                   max(dp(20), ts[1])))
    return lbl


def show_error_dialog(tb_text):
    """Показывает ошибку поверх работающего приложения или пишет в файл."""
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
        self.background_color = WHITE
        self.background_disabled_color = WHITE
        self.color = DARK
        self.font_name = FONT
        self.font_size = sp(16)
        self.height = dp(48)


class RoundedButton(Button):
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
        Clock.schedule_once(self._show_main_safe, 3.0)
        return splash

    def _show_main_safe(self, *a):
        safe_call(self.show_main)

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
        prev_btn = RoundedButton(text="<", font_size=sp(26), bold=True, bg_color=MID,
                                 size_hint_x=None, width=dp(58))
        prev_btn.bind(on_press=lambda x: safe_call(self.change_week, -7))
        next_btn = RoundedButton(text=">", font_size=sp(26), bold=True, bg_color=MID,
                                 size_hint_x=None, width=dp(58))
        next_btn.bind(on_press=lambda x: safe_call(self.change_week, 7))
        self.week_label = L("", 16, True, DARK)
        today_btn = RoundedButton(text="Сегодня", font_size=sp(14), bold=True,
                                  bg_color=LIGHT, color=DARK,
                                  size_hint_x=None, width=dp(102))
        today_btn.bind(on_press=lambda x: safe_call(self.go_today))
        week_header.add_widget(prev_btn)
        week_header.add_widget(self.week_label)
        week_header.add_widget(next_btn)
        week_header.add_widget(today_btn)
        self.cal_view.add_widget(week_header)

        self.week_row = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(5))
        self.cal_view.add_widget(self.week_row)

        self.selected_label = L("", 14, True, DARK, size_hint_y=None, height=dp(24))
        self.cal_view.add_widget(self.selected_label)

        meals_filter_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.meal_filter_btns = {}
        for label in ("Все", "Завтрак", "Обед", "Ужин"):
            b = RoundedButton(text=label, font_size=sp(14), bold=True,
                              bg_color=ACCENT if label == "Все" else LIGHT,
                              color=WHITE if label == "Все" else DARK)
            b.bind(on_press=lambda x, m=label: safe_call(self.set_meal_filter, m))
            self.meal_filter_btns[label] = b
            meals_filter_row.add_widget(b)
        self.cal_view.add_widget(meals_filter_row)

        self.list_title = L("", 14, True, DARK, size_hint_y=None, height=dp(24))
        self.cal_view.add_widget(self.list_title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.cal_view.add_widget(self.scroll)

        action_row = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        add_btn = RoundedButton(text="+ Добавить лекарство", font_size=sp(18), bold=True, bg_color=GREEN)
        add_btn.bind(on_press=lambda x: safe_call(self.open_add_popup))
        dec_btn = RoundedButton(text="Убавить", font_size=sp(14), bold=True,
                                bg_color=MID, color=DARK,
                                size_hint_x=None, width=dp(112))
        dec_btn.bind(on_press=lambda x: safe_call(self.decrease_med))
        action_row.add_widget(add_btn)
        action_row.add_widget(dec_btn)
        self.cal_view.add_widget(action_row)

        # ===== ИСТОРИЯ =====
        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))

        filter_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        filter_row.add_widget(L("Лекарство:", 16, True, DARK,
                                size_hint_x=None, width=dp(104)))
        self.hist_filter_spinner = self.make_spinner("Все лекарства")
        self.hist_filter_spinner.bind(text=self.on_filter_change)
        filter_row.add_widget(self.hist_filter_spinner)
        self.hist_view.add_widget(filter_row)

        self.hist_counter = L("", 16, True, DARK, size_hint_y=None, height=dp(28))
        self.hist_view.add_widget(self.hist_counter)

        export_btn = RoundedButton(text="Экспорт в файл", font_size=sp(16), bold=True,
                                   bg_color=ACCENT, size_hint_y=None, height=dp(50))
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
                      background_color=LIGHT, color=DARK,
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
                           17, True, DARK, size_hint_y=None, height=dp(76)))
        name_input = TextInput(hint_text="Ваше имя", size_hint_y=None, height=dp(56),
                               font_size=sp(17), font_name=FONT,
                               padding=[dp(12), dp(15), dp(12), 0])
        inner.add_widget(name_input)
        ok_btn = RoundedButton(text="Сохранить", font_size=sp(19), bold=True,
                               bg_color=GREEN, size_hint_y=None, height=dp(56))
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
            self.tab_cal_btn.bg_color = ACCENT
            self.tab_cal_btn.color = WHITE
            self.tab_hist_btn.bg_color = LIGHT
            self.tab_hist_btn.color = DARK
        else:
            self.content.add_widget(self.hist_view)
            self.tab_cal_btn.bg_color = LIGHT
            self.tab_cal_btn.color = DARK
            self.tab_hist_btn.bg_color = ACCENT
            self.tab_hist_btn.color = WHITE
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
        self.selected_med = None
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
                bg, fg = ACCENT, WHITE
            elif d == today:
                bg, fg = PALE_GREEN, DARK
            elif has_meds:
                bg, fg = PALE_MINT, DARK
            else:
                bg, fg = LIGHT, DARK
            text = f"{DAYS_RU[d.weekday()]}\n{d.day}"
            btn = RoundedButton(text=text, font_size=sp(18), bold=True, bg_color=bg, color=fg)
            btn.bind(on_press=lambda x, dd=d: safe_call(self.select_date, dd))
            self.week_row.add_widget(btn)

    def day_has_meds(self, d):
        d_iso = d.isoformat()
        return any(m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99") for m in self.meds)

    def select_date(self, d):
        self.selected_date = d
        self.selected_med = None
        ws = d - timedelta(days=d.weekday())
        if ws != self.week_start:
            self.week_start = ws
        self.build_week()
        self.refresh_list()

    def set_meal_filter(self, m):
        self.meal_filter = "Все" if (self.meal_filter == m and m != "Все") else m
        for label, b in self.meal_filter_btns.items():
            on = (label == self.meal_filter)
            b.bg_color = ACCENT if on else LIGHT
            b.color = WHITE if on else DARK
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

        name_input = TextInput(hint_text="Название лекарства", size_hint_y=None,
                               height=dp(56), font_size=sp(18), font_name=FONT,
                               halign='center',
                               padding=[dp(12), dp(15), dp(12), 0])
        content.add_widget(name_input)

        days_lbl = L("[b]Сколько дней пить:[/b]", 16, True, DARK,
                     size_hint_y=None, height=dp(24))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(68), spacing=dp(8))
        days_box = RoundedBox(padding=[dp(12), dp(6), dp(12), dp(6)])
        days_input = TextInput(text="7", input_filter='int', font_size=sp(22),
                               font_name=FONT, halign='center', multiline=False,
                               write_tab=False,
                               background_normal='', background_active='',
                               background_color=(0, 0, 0, 0),
                               cursor_color=DARK)
        days_box.add_widget(days_input)
        days_row.add_widget(days_box)
        b_min = RoundedButton(text="-", font_size=sp(26), bold=True, bg_color=MID,
                              color=DARK, size_hint_x=None, width=dp(64))
        b_plus = RoundedButton(text="+", font_size=sp(26), bold=True, bg_color=ACCENT,
                               size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, val + delta))

        b_min.bind(on_press=lambda x: bump(x, -1))
        b_plus.bind(on_press=lambda x: bump(x, +1))
        days_row.add_widget(b_min)
        days_row.add_widget(b_plus)
        content.add_widget(days_row)

        meals_lbl = L("[b]Когда пить (можно несколько):[/b]", 16, True, DARK,
                      size_hint_y=None, height=dp(24))
        content.add_widget(meals_lbl)

        meals_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        meal_btns = {}
        for mt in MED_TIMES:
            b = RoundedButton(text=mt, font_size=sp(16), bold=True, bg_color=LIGHT, color=DARK)
            meal_btns[mt] = b
            meals_row.add_widget(b)

        def toggle(btn, mt):
            btn.selected = not getattr(btn, 'selected', False)
            btn.bg_color = ACCENT if btn.selected else LIGHT
            btn.color = WHITE if btn.selected else DARK

        def on_meal_press(btn, mt):
            safe_call(toggle, btn, mt)

        for mt, b in meal_btns.items():
            b.bind(on_press=lambda x, m=mt: on_meal_press(x, m))
        content.add_widget(meals_row)

        spinner = self.make_spinner('Во время еды')
        spinner.values = ('До еды', 'Во время еды', 'После еды')
        spinner.size_hint_y = None
        spinner.height = dp(50)
        spinner.font_size = sp(16)
        content.add_widget(spinner)

        note_input = TextInput(hint_text="Примечание (напр. за 30 минут до еды)",
                               size_hint_y=None, height=dp(80), font_size=sp(16),
                               font_name=FONT, multiline=True,
                               padding=[dp(12), dp(15), dp(12), 0])
        content.add_widget(note_input)

        btns = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(10))
        cancel_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                                   bg_color=LIGHT, color=DARK)
        ok_btn = RoundedButton(text="Добавить", font_size=sp(19), bold=True, bg_color=GREEN)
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
                    meals_lbl.text = "[b][color=#a03020]Выберите хотя бы один приём пищи![/color][/b]"
                    return
                try:
                    days = int(days_input.text.strip())
                    if days <= 0:
                        raise ValueError
                except ValueError:
                    days_lbl.text = "[b][color=#a03020]Укажите дни (целое больше 0):[/color][/b]"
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

    # ---------- Убавить / удалить ----------
    def decrease_med(self, instance):
        if not self.selected_med:
            self.list_title.text = "Сначала нажмите «Выбрать» у лекарства"
            return
        med = self.selected_med
        start = date.fromisoformat(med["start"])
        end = date.fromisoformat(med["end"])
        if (end - start).days >= 1:
            med["end"] = (end - timedelta(days=1)).isoformat()
            self.save_data()
            self.build_week()
            self.refresh_list()
            self.list_title.text = f"{med['name']}: срок уменьшен до {med['end']}"
        else:
            self.confirm_delete(med)

    def confirm_delete(self, med):
        content = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(12))
        content.add_widget(L(f"Удалить лекарство?\n\n[b]{med['name']}[/b]",
                             17, True, DARK))
        btns = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(10))
        yes_btn = RoundedButton(text="Да, удалить", font_size=sp(17), bold=True, bg_color=BRICK)
        no_btn = RoundedButton(text="Отмена", font_size=sp(17), bold=True,
                               bg_color=LIGHT, color=DARK)
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)
        popup = styled_popup("Подтверждение", content, size_hint=(0.88, 0.42))

        def on_yes(instance):
            def _do_yes():
                if med in self.meds:
                    self.meds.remove(med)
                    self.save_data()
                if self.selected_med is med:
                    self.selected_med = None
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
        self.selected_label.text = f"Выбрано: {self.selected_date.strftime('%d.%m.%Y')}, {DAYS_FULL_RU[self.selected_date.weekday()]}"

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
                                          15, False, (0.42, 0.50, 0.36, 1),
                                          size_hint_y=None, height=dp(56)))
            return

        for med, meal in cards:
            taken = self.is_taken(med, d_iso, meal)
            end_fmt = date.fromisoformat(med["end"]).strftime("%d.%m")

            if taken:
                name_text = f"[s]{med['name']}[/s] — принято"
            else:
                name_text = f"[b]{med['name']}[/b]"

            details = f"{meal} · {med['meal']} · до {end_fmt}"

            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=dp(150), padding=dp(10), spacing=dp(4))
            card.bg_color = (0.90, 0.96, 0.86, 1) if taken else CARD

            card.add_widget(L(name_text, 17, True, DARK, halign='left',
                              size_hint_y=None, height=dp(30)))
            card.add_widget(wrap_label(details, 14, DARK))
            if med.get("note"):
                card.add_widget(wrap_label(med["note"], 14, NOTE_COLOR))

            btns_row = BoxLayout(orientation='horizontal', size_hint_y=None,
                                 height=dp(48), spacing=dp(6))
            select_btn = RoundedButton(
                text="Выбрать" if med is not self.selected_med else "Выбрано",
                font_size=sp(14), bold=True,
                bg_color=ACCENT if med is self.selected_med else MID,
                color=WHITE if med is self.selected_med else DARK)
            select_btn.bind(on_press=lambda x, m=med: safe_call(self.select_med, m))

            taken_btn = RoundedButton(
                text="Снять" if taken else "Выпито",
                font_size=sp(14), bold=True,
                bg_color=GREEN if taken else PALE_GREEN,
                color=WHITE if taken else DARK)
            taken_btn.bind(on_press=lambda x, m=med, mm=meal: safe_call(self.toggle_taken, m, mm))

            del_btn = RoundedButton(text="Удалить", font_size=sp(14), bold=True, bg_color=BRICK)
            del_btn.bind(on_press=lambda x, m=med: safe_call(self.confirm_delete, m))

            btns_row.add_widget(select_btn)
            btns_row.add_widget(taken_btn)
            btns_row.add_widget(del_btn)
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

    def select_med(self, med):
        self.selected_med = med
        self.refresh_list()
        self.list_title.text = f"Выбрано: {med['name']}. Кнопка «Убавить» внизу"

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
                                          15, False, (0.42, 0.50, 0.36, 1),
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
                                          15, False, (0.42, 0.50, 0.36, 1),
                                          size_hint_y=None, height=dp(56)))
            return

        total_slots = 0
        taken_slots = 0
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = min(date.fromisoformat(m["end"]), today)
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
        self.hist_layout.add_widget(L("[b]Сводка по лекарствам[/b]", 17, True, GREEN,
                                      halign='left', size_hint_y=None, height=dp(32)))

        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end_full = date.fromisoformat(m["end"])
            past_end = min(end_full, today)
            meals = m.get("meals", [])

            per_meal = []
            for meal in MED_TIMES:
                if meal not in meals:
                    continue
                days_total = max(1, (past_end - start).days + 1)
                days_taken = sum(1 for t in m.get("taken", [])
                                 if t.endswith(f"@{meal}")
                                 and start <= date.fromisoformat(t.split("@")[0]) <= past_end)
                per_meal.append((meal, days_taken, days_total))

            tot = sum(t for _, _, t in per_meal)
            tk = sum(k for _, k, _ in per_meal)
            pct = round(100 * tk / tot) if tot > 0 else 0

            card_h = dp(20 + 70 + 26 * len(per_meal) + 4 * (2 + len(per_meal)))
            card = RoundedBox(orientation='vertical', size_hint_y=None,
                              height=card_h, padding=dp(10), spacing=dp(4))

            card.add_widget(L(f"[b]{m['name']}[/b]", 17, True, DARK,
                              halign='left', size_hint_y=None, height=dp(26)))

            course = f"Курс: с {start.strftime('%d.%m')} по {end_full.strftime('%d.%m')}"
            if today > end_full:
                course += " — завершён"
            else:
                left = (end_full - today).days + 1
                course += f" — осталось {left} дн."
            card.add_widget(L(course, 14, False, DARK, halign='left',
                              size_hint_y=None, height=dp(22)))

            done_color = GREEN if (tot > 0 and tk == tot) else DARK
            card.add_widget(L(f"Принято {tk} из {tot} приёмов ({pct}%)", 14, True,
                              done_color, halign='left',
                              size_hint_y=None, height=dp(22)))

            for meal, k, t in per_meal:
                card.add_widget(L(f"     {meal}: {k} из {t}", 14, False, DARK,
                                  halign='left', size_hint_y=None, height=dp(22)))

            self.hist_layout.add_widget(card)

        # ===== ЖУРНАЛ ПО ДНЯМ =====
        self.hist_layout.add_widget(L("[b]Журнал по дням[/b]", 17, True, GREEN,
                                      halign='left', size_hint_y=None, height=dp(40)))

        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = min(date.fromisoformat(m["end"]), today)
            d = start
            while d <= end:
                all_dates.add(d)
                d += timedelta(days=1)

        if not all_dates:
            self.hist_layout.add_widget(L("Курсы ещё не начались",
                                          15, False, (0.42, 0.50, 0.36, 1),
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

            card.add_widget(L(f"[b]{d.strftime('%d.%m.%Y')}[/b] — {DAYS_FULL_RU[d.weekday()]}",
                              16, True, DARK, halign='left',
                              size_hint_y=None, height=dp(28)))

            for m in day_meds:
                for meal in m.get("meals", []):
                    taken = self.is_taken(m, d_iso, meal)
                    status = "выпито" if taken else "пропущено"
                    status_color = "#2e7d32" if taken else "#c62828"
                    card.add_widget(L(f"     {m['name']} — {meal}: [color={status_color}]{status}[/color]",
                                      14, False, DARK, halign='left',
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
            past_end = min(end, today)
            days_total = max(0, (past_end - start).days + 1)
            for meal in m.get("meals", []):
                days_taken = sum(1 for t in m.get("taken", [])
                                 if t.endswith(f"@{meal}")
                                 and start <= date.fromisoformat(t.split("@")[0]) <= past_end)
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
            end = min(date.fromisoformat(m["end"]), today)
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
                    status = "выпито" if taken else "пропущено"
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
        content.add_widget(L("[b]Файл сохранён:[/b]", 17, True, DARK,
                             size_hint_y=None, height=dp(32)))
        content.add_widget(L(filepath, 13, False, DARK, halign='left',
                             size_hint_y=None, height=dp(80)))
        ok_btn = RoundedButton(text="OK", font_size=sp(17), bold=True,
                               bg_color=ACCENT, size_hint_y=None, height=dp(50))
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
                      font_size=sp(16), color=WHITE, font_name='Roboto',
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
        lay.add_widget(plain_label(self.tb_text, 12, WHITE))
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

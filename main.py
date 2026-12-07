from kivy.app import App
from kivy.metrics import dp, sp
from kivy.properties import ListProperty
from kivy.clock import Clock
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
import calendar

MONTHS_RU = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
             "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
DAYS_FULL_RU = ["Понедельник", "Вторник", "Среда", "Четверг",
                "Пятница", "Суббота", "Воскресенье"]

# Палитра: спокойная салатовая гамма
ACCENT = (0.49, 0.72, 0.34, 1)
GREEN = (0.27, 0.55, 0.30, 1)
ORANGE = (0.90, 0.55, 0.25, 1)
RED = (0.85, 0.38, 0.35, 1)
LIGHT = (0.88, 0.93, 0.82, 1)
DARK = (0.16, 0.22, 0.14, 1)
WHITE = (1, 1, 1, 1)
PALE_MINT = (0.80, 0.89, 0.68, 1)
PALE_GREEN = (0.62, 0.80, 0.45, 1)
PALE_CREAM = (0.97, 0.92, 0.72, 1)
BG = (0.96, 0.97, 0.93, 1)


class RoundedButton(Button):
    bg_color = ListProperty(ACCENT)

    def __init__(self, **kwargs):
        self.background_normal = ''
        self.background_down = ''
        super().__init__(**kwargs)
        if 'font_size' not in kwargs:
            self.font_size = sp(16)
        self.color = kwargs.get('color', WHITE)
        with self.canvas.before:
            self._col = Color(rgba=self.bg_color)
            self._rrect = RoundedRectangle(radius=[dp(16)])
        self.bind(pos=self._sync, size=self._sync, bg_color=self._sync_color)

    def _sync(self, *a):
        self._rrect.pos = self.pos
        self._rrect.size = self.size

    def _sync_color(self, *a):
        self._col.rgba = self.bg_color


class MedApp(App):
    def build(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")

        self.meds = self.load_data()
        self.user_name = self.load_name()
        today = date.today()
        self.view_year = today.year
        self.view_month = today.month
        self.selected_date = today
        self.current_meal_time = "Завтрак"
        self.selected_med = None
        self.history_filter = "Все лекарства"

        # Главное окно строим заранее, но показываем сначала заставку
        self.main_root = self.build_main_ui()

        splash = self.build_splash()
        Clock.schedule_once(self.show_main, 3.0)
        return splash

    # ---------- Заставка ----------
    def build_splash(self):
        lay = FloatLayout()

        # Фон в цвет палитры (на случай, если картинка не найдена)
        with lay.canvas.before:
            lay._bg_col = Color(rgba=BG)
            lay._bg_rect = Rectangle()

        def sync_bg(inst, *a):
            lay._bg_rect.pos = inst.pos
            lay._bg_rect.size = inst.size
        lay.bind(pos=sync_bg, size=sync_bg)

        # Картинка с пилюлями на весь экран
        splash_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splash.png")
        if os.path.exists(splash_path):
            img = KivyImage(source=splash_path,
                            allow_stretch=True, keep_ratio=True)
            img.size_hint = (1, 1)
            lay.add_widget(img)

        # Полупрозрачная карточка с текстом
        card = FloatLayout(size_hint=(0.9, None), height=dp(170),
                           pos_hint={'center_x': 0.5, 'center_y': 0.60})
        with card.canvas.before:
            ccol = Color(rgba=(1, 1, 1, 0.85))
            crect = RoundedRectangle(radius=[dp(28)])

        def sync_card(inst, *a):
            crect.pos = inst.pos
            crect.size = inst.size
        card.bind(pos=sync_card, size=sync_card)
        lay.add_widget(card)

        title = Label(
            text="[b]MedReminder[/b]",
            markup=True, font_size=sp(42), color=DARK,
            size_hint=(1, None), height=dp(62),
            pos_hint={'center_x': 0.5, 'top': 0.82}
        )
        card.add_widget(title)

        subtitle = Label(
            text="Среди пилюлек",
            font_size=sp(20), color=(0.35, 0.45, 0.30, 1),
            size_hint=(1, None), height=dp(32),
            pos_hint={'center_x': 0.5, 'top': 0.56}
        )
        card.add_widget(subtitle)

        divider = Label(
            text="· · ·",
            font_size=sp(22), color=ACCENT,
            size_hint=(1, None), height=dp(26),
            pos_hint={'center_x': 0.5, 'top': 0.38}
        )
        card.add_widget(divider)

        credits = Label(
            text="Сделал: artemkann112",
            font_size=sp(18), bold=True, color=DARK,
            size_hint=(1, None), height=dp(32),
            pos_hint={'center_x': 0.5, 'top': 0.16}
        )
        card.add_widget(credits)

        return lay

    def show_main(self, *a):
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        if not self.user_name:
            self.ask_name()

    # ---------- Построение главного экрана ----------
    def build_main_ui(self):
        root = BoxLayout(orientation='vertical',
                         padding=dp(14), spacing=dp(8))

        with root.canvas.before:
            self._bg_col = Color(rgba=BG)
            self._bg_rect = Rectangle()

        def sync_bg(inst, *a):
            self._bg_rect.pos = inst.pos
            self._bg_rect.size = inst.size
        root.bind(pos=sync_bg, size=sync_bg)

        # --- Приветствие ---
        self.greeting_label = Label(
            text=f"Здравствуйте, {self.user_name}!" if self.user_name else "",
            size_hint_y=None, height=dp(30),
            font_size=sp(18), bold=True, color=DARK
        )
        root.add_widget(self.greeting_label)

        # --- Вкладки ---
        tabs = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.tab_cal_btn = RoundedButton(text="Календарь", font_size=sp(18),
                                         bg_color=ACCENT)
        self.tab_hist_btn = RoundedButton(text="История", font_size=sp(18),
                                          bg_color=LIGHT, color=DARK)
        self.tab_cal_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: self.switch_tab("history"))
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        # ================= КАЛЕНДАРЬ =================
        self.cal_view = BoxLayout(orientation='vertical', spacing=dp(8))

        cal_header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        prev_btn = RoundedButton(text="<", font_size=sp(24),
                                 size_hint_x=None, width=dp(60), bg_color=LIGHT, color=DARK)
        prev_btn.bind(on_press=lambda x: self.change_month(-1))
        next_btn = RoundedButton(text=">", font_size=sp(24),
                                 size_hint_x=None, width=dp(60), bg_color=LIGHT, color=DARK)
        next_btn.bind(on_press=lambda x: self.change_month(1))
        self.month_label = Label(text="", bold=True,
                                 font_size=sp(20), color=DARK)
        today_btn = RoundedButton(text="Сегодня", font_size=sp(15),
                                  size_hint_x=None, width=dp(115), bg_color=PALE_CREAM, color=DARK)
        today_btn.bind(on_press=lambda x: self.go_today())
        cal_header.add_widget(prev_btn)
        cal_header.add_widget(self.month_label)
        cal_header.add_widget(next_btn)
        cal_header.add_widget(today_btn)
        self.cal_view.add_widget(cal_header)

        self.cell_h = dp(44)
        self.cell_sp = dp(3)
        self.cal_grid = GridLayout(cols=7, size_hint_y=None,
                                   height=7 * self.cell_h + 6 * self.cell_sp,
                                   spacing=self.cell_sp)
        self.cal_view.add_widget(self.cal_grid)

        self.selected_label = Label(text="", size_hint_y=None, height=dp(26),
                                    font_size=sp(15), bold=True, color=DARK)
        self.cal_view.add_widget(self.selected_label)

        meal_buttons = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        self.meal_btn = {}
        for meal_time in ("Завтрак", "Обед", "Ужин"):
            btn = RoundedButton(text=meal_time, font_size=sp(16), bg_color=ACCENT)
            btn.bind(on_press=lambda x, mt=meal_time: self.select_meal_time(mt))
            meal_buttons.add_widget(btn)
            self.meal_btn[meal_time] = btn
        self.cal_view.add_widget(meal_buttons)

        self.name_input = TextInput(hint_text="Название лекарства",
                                    size_hint_y=None, height=dp(52),
                                    font_size=sp(16), padding=[dp(12), dp(14), dp(12), 0])
        self.meal_spinner = Spinner(
            text='Во время еды',
            values=('До еды', 'Во время еды', 'После еды'),
            size_hint_y=None, height=dp(52), font_size=sp(16)
        )
        self.note_input = TextInput(hint_text="Примечание (напр. за 30 минут до еды)",
                                    size_hint_y=None, height=dp(52),
                                    font_size=sp(16), padding=[dp(12), dp(14), dp(12), 0])
        self.days_input = TextInput(hint_text="Сколько дней пить (напр. 15)",
                                    input_filter='int',
                                    size_hint_y=None, height=dp(52),
                                    font_size=sp(16), padding=[dp(12), dp(14), dp(12), 0])

        action_row = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        add_btn = RoundedButton(text="+ Добавить", font_size=sp(18), bg_color=GREEN)
        add_btn.bind(on_press=self.add_med)
        dec_btn = RoundedButton(text="− Убавить", font_size=sp(18), bg_color=ORANGE)
        dec_btn.bind(on_press=self.decrease_med)
        action_row.add_widget(add_btn)
        action_row.add_widget(dec_btn)

        self.cal_view.add_widget(self.name_input)
        self.cal_view.add_widget(self.meal_spinner)
        self.cal_view.add_widget(self.note_input)
        self.cal_view.add_widget(self.days_input)
        self.cal_view.add_widget(action_row)

        self.list_title = Label(text="", size_hint_y=None, height=dp(28),
                                font_size=sp(15), bold=True, color=DARK)
        self.cal_view.add_widget(self.list_title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.cal_view.add_widget(self.scroll)

        # ================= ИСТОРИЯ =================
        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))

        filter_row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        filter_row.add_widget(Label(text="Лекарство:", size_hint_x=None,
                                    width=dp(100), font_size=sp(16), color=DARK))
        self.hist_filter_spinner = Spinner(text="Все лекарства",
                                           values=("Все лекарства",),
                                           font_size=sp(15))
        self.hist_filter_spinner.bind(text=self.on_filter_change)
        filter_row.add_widget(self.hist_filter_spinner)
        self.hist_view.add_widget(filter_row)

        self.hist_counter = Label(text="", size_hint_y=None, height=dp(30),
                                  font_size=sp(16), bold=True, color=DARK)
        self.hist_view.add_widget(self.hist_counter)

        export_btn = RoundedButton(text="Экспорт в файл", font_size=sp(16),
                                   size_hint_y=None, height=dp(50), bg_color=ACCENT)
        export_btn.bind(on_press=self.export_history)
        self.hist_view.add_widget(export_btn)

        self.hist_scroll = ScrollView()
        self.hist_layout = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        self.hist_layout.bind(minimum_height=self.hist_layout.setter('height'))
        self.hist_scroll.add_widget(self.hist_layout)
        self.hist_view.add_widget(self.hist_scroll)

        self.current_tab = "calendar"
        self.content.add_widget(self.cal_view)

        self.update_buttons()
        self.build_calendar()
        self.refresh_list()
        self.update_filter_values()

        return root

    # ---------- Имя пользователя ----------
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
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))
        info = Label(
            text="Как вас зовут?\nИмя будет отображаться в приветствии.",
            font_size=sp(17), halign='center', valign='middle',
            size_hint_y=None, height=dp(70), color=DARK
        )
        info.bind(size=info.setter('text_size'))
        content.add_widget(info)
        name_input = TextInput(hint_text="Ваше имя",
                               size_hint_y=None, height=dp(54),
                               font_size=sp(17), padding=[dp(12), dp(15), dp(12), 0])
        content.add_widget(name_input)

        ok_btn = RoundedButton(text="Сохранить", font_size=sp(18),
                               size_hint_y=None, height=dp(54), bg_color=GREEN)
        content.add_widget(ok_btn)

        popup = Popup(title="Добро пожаловать!", title_size=sp(18), content=content,
                      size_hint=(0.92, 0.5), auto_dismiss=False)

        def on_save(instance):
            name = name_input.text.strip()
            if not name:
                name_input.hint_text = "Введите имя!"
                return
            self.user_name = name
            self.save_name(name)
            self.greeting_label.text = f"Здравствуйте, {name}!"
            popup.dismiss()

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
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.meds, f, ensure_ascii=False)

    def is_taken(self, med, d_iso):
        return d_iso in med.get("taken", [])

    def toggle_taken(self, med):
        d_iso = self.selected_date.isoformat()
        taken = med.setdefault("taken", [])
        if d_iso in taken:
            taken.remove(d_iso)
            self.refresh_list()
            self.list_title.text = f"«{med['name']}»: отметка снята на {self.selected_date.strftime('%d.%m')}"
        else:
            taken.append(d_iso)
            self.refresh_list()
            self.list_title.text = f"«{med['name']}» выпито {self.selected_date.strftime('%d.%m')}"

    # ---------- Календарь ----------
    def change_month(self, delta):
        m = self.view_month + delta
        y = self.view_year
        if m < 1:
            m, y = 12, y - 1
        elif m > 12:
            m, y = 1, y + 1
        self.view_month, self.view_year = m, y
        self.build_calendar()

    def go_today(self):
        today = date.today()
        self.view_year, self.view_month = today.year, today.month
        self.selected_date = today
        self.build_calendar()
        self.refresh_list()

    def build_calendar(self):
        self.cal_grid.clear_widgets()
        self.month_label.text = f"{MONTHS_RU[self.view_month - 1]} {self.view_year}"

        for d in DAYS_RU:
            self.cal_grid.add_widget(Label(text=d, font_size=sp(15),
                                           bold=True, color=(0.42, 0.50, 0.38, 1)))

        first_weekday, days_in_month = calendar.monthrange(self.view_year, self.view_month)
        for _ in range(first_weekday):
            self.cal_grid.add_widget(Label(text=""))

        today = date.today()
        for day in range(1, days_in_month + 1):
            d = date(self.view_year, self.view_month, day)
            has_meds = self.day_has_meds(d)
            if d == self.selected_date:
                bg, fg = ACCENT, WHITE
            elif d == today:
                bg, fg = PALE_GREEN, DARK
            elif has_meds:
                bg, fg = PALE_MINT, DARK
            else:
                bg, fg = LIGHT, DARK
            text = f"{day}•" if has_meds else str(day)
            btn = RoundedButton(text=text, font_size=sp(17),
                                bg_color=bg, color=fg)
            btn.bind(on_press=lambda x, dd=d: self.select_date(dd))
            self.cal_grid.add_widget(btn)

    def day_has_meds(self, d):
        d_iso = d.isoformat()
        return any(m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99") for m in self.meds)

    def select_date(self, d):
        self.selected_date = d
        self.selected_med = None
        self.build_calendar()
        self.refresh_list()

    # ---------- Приём пищи ----------
    def select_meal_time(self, meal_time):
        self.current_meal_time = meal_time
        self.selected_med = None
        self.update_buttons()
        self.refresh_list()

    def update_buttons(self):
        for mt, btn in self.meal_btn.items():
            active = mt == self.current_meal_time
            btn.bg_color = ACCENT if active else LIGHT
            btn.color = WHITE if active else DARK

    # ---------- Добавить ----------
    def add_med(self, instance):
        name = self.name_input.text.strip()
        days_text = self.days_input.text.strip()
        if not name:
            self.list_title.text = "Введите название лекарства"
            return
        try:
            days = int(days_text)
            if days <= 0:
                raise ValueError
        except ValueError:
            self.list_title.text = "Укажите количество дней (целое > 0)"
            return

        start = self.selected_date
        end = start + timedelta(days=days - 1)
        med = {
            "name": name,
            "meal_time": self.current_meal_time,
            "meal": self.meal_spinner.text,
            "note": self.note_input.text.strip(),
            "start": start.isoformat(),
            "end": end.isoformat(),
            "taken": []
        }
        self.meds.append(med)
        self.save_data()
        self.name_input.text = ""
        self.note_input.text = ""
        self.days_input.text = ""
        self.selected_med = None
        self.build_calendar()
        self.refresh_list()
        self.update_filter_values()
        self.list_title.text = f"«{name}» добавлено до {end.strftime('%d.%m')}"

    # ---------- Убавить ----------
    def decrease_med(self, instance):
        if not self.selected_med:
            self.list_title.text = "Сначала выберите лекарство в списке"
            return
        med = self.selected_med
        start = date.fromisoformat(med["start"])
        end = date.fromisoformat(med["end"])
        if (end - start).days >= 1:
            med["end"] = (end - timedelta(days=1)).isoformat()
            self.save_data()
            self.build_calendar()
            self.refresh_list()
            self.list_title.text = f"«{med['name']}»: срок уменьшен до {med['end']}"
        else:
            self.confirm_delete(med)

    # ---------- Подтверждение удаления ----------
    def confirm_delete(self, med):
        content = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(12))
        lbl = Label(text=f"Удалить лекарство?\n\n[b]{med['name']}[/b]",
                    markup=True, halign='center', font_size=sp(17), color=DARK)
        lbl.bind(size=lbl.setter('text_size'))
        content.add_widget(lbl)
        btns = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(10))
        yes_btn = RoundedButton(text="Да, удалить", font_size=sp(16), bg_color=RED)
        no_btn = RoundedButton(text="Отмена", font_size=sp(16), bg_color=LIGHT, color=DARK)
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)

        popup = Popup(title="Подтверждение", title_size=sp(17), content=content,
                      size_hint=(0.88, 0.42), auto_dismiss=False)

        def on_yes(instance):
            if med in self.meds:
                self.meds.remove(med)
                self.save_data()
            if self.selected_med is med:
                self.selected_med = None
            popup.dismiss()
            self.build_calendar()
            self.refresh_list()
            self.update_filter_values()
            self.list_title.text = f"«{med['name']}» удалено"

        def on_no(instance):
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=on_no)
        popup.open()

    # ---------- Список (календарь) ----------
    def refresh_list(self):
        self.list_layout.clear_widgets()
        d_iso = self.selected_date.isoformat()
        self.selected_label.text = f"Выбрано: {self.selected_date.strftime('%d.%m.%Y')}"
        self.list_title.text = f"На {self.selected_date.strftime('%d.%m')} — {self.current_meal_time.lower()}:"

        filtered = [
            m for m in self.meds
            if m.get("meal_time") == self.current_meal_time
            and m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
        ]
        order = {"До еды": 0, "Во время еды": 1, "После еды": 2}
        filtered.sort(key=lambda m: order.get(m["meal"], 3))

        if not filtered:
            empty = Label(text="На этот день ничего не назначено",
                          size_hint_y=None, height=dp(70),
                          font_size=sp(15), color=(0.45, 0.52, 0.42, 1))
            self.list_layout.add_widget(empty)
            return

        for med in filtered:
            taken = self.is_taken(med, d_iso)
            end_fmt = date.fromisoformat(med["end"]).strftime("%d.%m")

            if taken:
                name_text = f"[s]{med['name']}[/s] ✓"
            else:
                name_text = f"[b]{med['name']}[/b]"

            text = f"{name_text}\n{med['meal']} · до {end_fmt}"
            if med.get("note"):
                text += f" — {med['note']}"

            row_bg = PALE_GREEN if taken else (PALE_MINT if med is self.selected_med else LIGHT)

            row = BoxLayout(orientation='horizontal', size_hint_y=None,
                            height=dp(92), spacing=dp(6))
            lbl = Label(text=text, markup=True, halign='left', valign='middle',
                        font_size=sp(15), color=DARK)
            lbl.bind(size=lbl.setter('text_size'))

            select_btn = RoundedButton(text="Выбрать", font_size=sp(13),
                                       size_hint_x=None, width=dp(84),
                                       bg_color=row_bg, color=DARK)
            select_btn.bind(on_press=lambda x, m=med: self.select_med(m))

            taken_btn = RoundedButton(
                text="Снять ✓" if taken else "✓ Выпито",
                font_size=sp(13), size_hint_x=None, width=dp(84),
                bg_color=GREEN if taken else PALE_CREAM,
                color=WHITE if taken else DARK
            )
            taken_btn.bind(on_press=lambda x, m=med: self.toggle_taken(m))

            del_btn = RoundedButton(text="Удалить", font_size=sp(13),
                                    size_hint_x=None, width=dp(84),
                                    bg_color=RED)
            del_btn.bind(on_press=lambda x, m=med: self.confirm_delete(m))

            row.add_widget(lbl)
            row.add_widget(select_btn)
            row.add_widget(taken_btn)
            row.add_widget(del_btn)
            self.list_layout.add_widget(row)

    def select_med(self, med):
        self.selected_med = med
        self.refresh_list()
        self.list_title.text = f"Выбрано: {med['name']}. Жмите «− Убавить»"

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
            self.build_history()

    # ---------- История ----------
    def build_history(self):
        self.hist_layout.clear_widgets()
        if not self.meds:
            self.hist_counter.text = ""
            self.hist_layout.add_widget(Label(
                text="Пока нет добавленных лекарств",
                size_hint_y=None, height=dp(70), font_size=sp(15),
                color=(0.45, 0.52, 0.42, 1)))
            return

        today = date.today()
        if self.history_filter == "Все лекарства":
            source_meds = self.meds
        else:
            source_meds = [m for m in self.meds if m["name"] == self.history_filter]

        total_days = 0
        taken_days = 0
        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = min(date.fromisoformat(m["end"]), today)
            d = start
            while d <= end:
                all_dates.add(d)
                total_days += 1
                if self.is_taken(m, d.isoformat()):
                    taken_days += 1
                d += timedelta(days=1)

        if total_days > 0:
            self.hist_counter.text = f"Принято {taken_days} из {total_days} дней"
        else:
            self.hist_counter.text = ""

        if not all_dates:
            self.hist_layout.add_widget(Label(
                text="Курсы ещё не начались",
                size_hint_y=None, height=dp(70), font_size=sp(15),
                color=(0.45, 0.52, 0.42, 1)))
            return

        for d in sorted(all_dates, reverse=True):
            d_iso = d.isoformat()
            day_meds = [
                m for m in source_meds
                if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
            ]
            if not day_meds:
                continue

            day_block = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(4))
            day_block.bind(minimum_height=day_block.setter('height'))

            header = Label(
                text=f"[b]{d.strftime('%d.%m.%Y')}[/b] — {DAYS_FULL_RU[d.weekday()]}",
                markup=True, halign='left', size_hint_y=None, height=dp(34),
                font_size=sp(16), color=DARK
            )
            header.bind(size=header.setter('text_size'))
            day_block.add_widget(header)

            for m in day_meds:
                taken = self.is_taken(m, d_iso)
                status = "✓ выпито" if taken else "✗ пропущено"
                status_color = "#2e7d32" if taken else "#c62828"
                line = Label(
                    text=f"  {m['name']} ({m['meal']}) — [color={status_color}]{status}[/color]",
                    markup=True, halign='left', size_hint_y=None, height=dp(30),
                    font_size=sp(15), color=DARK
                )
                line.bind(size=line.setter('text_size'))
                day_block.add_widget(line)

            self.hist_layout.add_widget(day_block)

    # ---------- Экспорт истории ----------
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
            days_taken = sum(1 for d in m.get("taken", [])
                             if start <= date.fromisoformat(d) <= past_end)
            total_all += days_total
            taken_all += days_taken
            lines.append(
                f"{m['name']} ({m['meal_time']}, {m['meal']}) — "
                f"с {start.strftime('%d.%m.%Y')} по {end.strftime('%d.%m.%Y')} | "
                f"принято {days_taken} из {days_total} дней"
            )
            if m.get("note"):
                lines.append(f"    Примечание: {m['note']}")
        lines.append("")
        lines.append(f"ИТОГО: принято {taken_all} из {total_all} дней")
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
            day_meds = [
                m for m in source_meds
                if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
            ]
            if not day_meds:
                continue
            lines.append(f"{d.strftime('%d.%m.%Y')} ({DAYS_FULL_RU[d.weekday()]}):")
            for m in day_meds:
                taken = self.is_taken(m, d_iso)
                status = "✓ выпито" if taken else "✗ пропущено"
                lines.append(f"    {m['name']} ({m['meal']}) — {status}")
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
        content.add_widget(Label(text="Файл сохранён:",
                                 size_hint_y=None, height=dp(32),
                                 font_size=sp(17), bold=True, color=DARK))
        path_label = Label(text=filepath, size_hint_y=None, height=dp(90),
                           halign='left', valign='top', font_size=sp(14), color=DARK)
        path_label.bind(size=path_label.setter('text_size'))
        content.add_widget(path_label)

        ok_btn = RoundedButton(text="OK", font_size=sp(17),
                               size_hint_y=None, height=dp(50), bg_color=ACCENT)
        content.add_widget(ok_btn)

        popup = Popup(title="Экспорт завершён", title_size=sp(17), content=content,
                      size_hint=(0.92, 0.45), auto_dismiss=False)
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        popup.open()


class CrashApp(App):
    def __init__(self, tb_text):
        super().__init__()
        self.tb_text = tb_text

    def build(self):
        lay = GridLayout(cols=1, size_hint_y=None)
        lay.bind(minimum_height=lay.setter('height'))
        lbl = Label(text=self.tb_text, size_hint_y=None,
                    halign='left', valign='top', font_size=sp(12))
        lbl.bind(size=lbl.setter('text_size'))
        lay.add_widget(lbl)
        sv = ScrollView()
        sv.add_widget(lay)
        return sv


def report_crash(tb_text):
    try:
        CrashApp("ОШИБКА ЗАПУСКА:\n\n" + tb_text).run()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        MedApp().run()
    except Exception:
        import traceback
        report_crash(traceback.format_exc())

    def on_swipe_tabs(self, direction):
        order = ["calendar", "history", "settings"]
        idx = order.index(self.current_tab)
        if direction == 'left' and idx < len(order) - 1:
            self.switch_tab(order[idx + 1])
        elif direction == 'right' and idx > 0:
            self.switch_tab(order[idx - 1])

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

    # ---------- Вкладки ----------
    def switch_tab(self, tab):
        self.current_tab = tab
        self.content.clear_widgets()
        tabs_cfg = {
            "calendar": (self.cal_view, self.tab_cal_btn),
            "history": (self.hist_view, self.tab_hist_btn),
            "settings": (self.set_view, self.tab_set_btn),
        }
        view, active_btn = tabs_cfg[tab]
        self.content.add_widget(view)
        for b in (self.tab_cal_btn, self.tab_hist_btn, self.tab_set_btn):
            on = (b is active_btn)
            b.bg_color = C("ACCENT") if on else C("LIGHT")
            b.color = C("WHITE") if on else C("DARK")
        if tab == "history":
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
        """Прямое сканирование «Загрузок» — без выборщика файлов,
        который не показывает чужие файлы."""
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
        # Внутренняя копия — всегда (мгновенный откат внутри приложения)
        try:
            with open(self.latest_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        except Exception as e:
            self.set_info.text = f"Не удалось сохранить копию: {e}"
            return
        # Копия в «Загрузки» — переживает удаление приложения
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

    # ---------- Восстановление из копии ----------
    def open_restore_popup(self):
        """Список найденных копий — приложение само сканирует «Загрузки».
        Плюс внутренняя копия и системное окно Android как запас."""
        content = BoxLayout(orientation='vertical', padding=dp(12),
                            spacing=dp(10))
        popup = styled_popup("Восстановление из копии", content,
                             size_hint=(0.95, 0.85))

        content.add_widget(L("[b]Найденные копии в «Загрузках»[/b]", 16, True,
                             size_hint_y=None, height=dp(26)))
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
                "Копий в «Загрузках» не нашлось. Если копия точно была — "
                "откройте её системным окном Android ниже.", 14, C("MUTED")))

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

        def try_saf(x):
            if self._open_restore_saf():
                popup.dismiss()
            else:
                self.set_info.text = ("Системное окно недоступно — "
                                      "используйте найденные копии выше")

        saf_btn.bind(on_press=try_saf)
        content.add_widget(saf_btn)

        cancel_btn = RoundedButton(text="Отмена", font_size=sp(15), bold=True,
                                   bg_color=C("LIGHT"), color=C("DARK"),
                                   size_hint_y=None, height=dp(48))
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(cancel_btn)
        popup.open()

    def _open_restore_saf(self):
        """Системное окно Android: видит «Загрузки» без разрешений.
        Возвращает True, если удалось запустить."""
        try:
            from android import activity as android_activity
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            it = Intent()
            it.setAction(Intent.ACTION_GET_CONTENT)
            it.setType('*/*')
            it.addCategory(Intent.CATEGORY_OPENABLE)
            android_activity.bind(on_activity_result=self._on_restore_result)
            try:
                PythonActivity.mActivity.startActivityForResult(
                    Intent.createChooser(it, "Выберите файл копии"),
                    self.RESTORE_REQUEST)
            except Exception:
                try:
                    android_activity.unbind(
                        on_activity_result=self._on_restore_result)
                except Exception:
                    pass
                raise
            self.set_info.text = ("Выберите файл копии в открывшемся "
                                  "системном окне Android")
            return True
        except Exception:
            return False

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
        if request_code != self.RESTORE_REQUEST or result_code != -1 or data is None:
            return
        try:
            uri = data.getData()
            text = self._read_uri_text(uri)
            raw = json.loads(text)
            self.confirm_restore_data(raw)
        except Exception:
            self.set_info.text = ("Не удалось прочитать файл "
                                  "или это не копия MedReminder")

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
        except Exception:
            self.set_info.text = "Файл не подходит: не удалось прочитать"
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

            # Без зачёркивания: статус рядом с названием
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
                    # Статус крупнее и жирнее — читается в обеих темах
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

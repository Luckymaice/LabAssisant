import time


class EmergencyProtocols:
    """Протоколы действий в чрезвычайных ситуациях"""

    def __init__(self, voice_engine):
        self.voice = voice_engine

    def assess_situation(self, situation_description):
        """Оценка ситуации"""

        # Анализируем ключевые слова
        situation = situation_description.lower()

        if any(word in situation for word in ['пожар', 'горит', 'огонь', 'дым']):
            self.fire_protocol()
        elif any(word in situation for word in ['разлив', 'пролил', 'растворитель', 'кислота', 'щелочь']):
            self.spill_protocol(situation)
        elif any(word in situation for word in ['ожог', 'обжег', 'кипяток']):
            self.burn_protocol()
        elif any(word in situation for word in ['порез', 'резанул', 'стекло', 'кровь']):
            self.cut_protocol()
        else:
            self.general_emergency(situation_description)

    def fire_protocol(self):
        """Протокол при пожаре"""
        self.voice.speak("⚠️ ВНИМАНИЕ! ЗАПУЩЕН ПРОТОКОЛ ПОЖАРНОЙ БЕЗОПАСНОСТИ!")
        time.sleep(1)

        steps = [
            "Шаг 1: Немедленно прекратите все работы с огнем и нагревательными приборами.",
            "Шаг 2: Отключите вентиляцию и электроэнергию в зоне возгорания.",
            "Шаг 3: Используйте огнетушитель. Для электрооборудования - углекислотный, для горючих жидкостей - пенный.",
            "Шаг 4: Если огонь не удается потушить за 30 секунд - вызывайте пожарную службу по номеру 101.",
            "Шаг 5: Покиньте помещение, предупредив других."
        ]

        for step in steps:
            self.voice.speak(step)
            time.sleep(2)

        self.voice.speak("Сообщение о пожаре отправлено лаборанту и службе безопасности.")

    def spill_protocol(self, situation_description):
        """Протокол при разливе"""
        self.voice.speak("⚠️ ВНИМАНИЕ! ЗАПУЩЕН ПРОТОКОЛ ПРИ РАЗЛИВЕ ХИМИКАТОВ!")
        time.sleep(1)

        # Определяем возможное вещество с значениями по умолчанию
        situation = situation_description.lower()
        substance = "неизвестное вещество"
        neutralizer = "универсальный сорбент или песок"

        if "кислот" in situation:
            substance = "кислота"
            neutralizer = "содовый раствор (пищевая сода)"
        elif "щелоч" in situation:
            substance = "щелочь"
            neutralizer = "раствор уксуса или лимонной кислоты"
        elif "растворитель" in situation or "спирт" in situation or "ацетон" in situation:
            substance = "органический растворитель"
            neutralizer = "песок или специальный сорбент для органики"
        elif "ртут" in situation:
            substance = "ртуть"
            neutralizer = "демеркуризационный набор или сера"

        steps = [
            f"Предположительно разлито: {substance}",
            "Шаг 1: Немедленно покиньте зону разлива.",
            "Шаг 2: Предупредите окружающих об опасности.",
            f"Шаг 3: Для нейтрализации используйте {neutralizer}.",
            "Шаг 4: Соберите остатки с помощью сорбента в специальную тару.",
            "Шаг 5: Проветрите помещение и сообщите лаборанту."
        ]

        for step in steps:
            self.voice.speak(step)
            time.sleep(2)

        self.voice.speak("Протокол выполнен. Будьте осторожны!")

    def burn_protocol(self):
        """Протокол при ожоге"""
        self.voice.speak("⚠️ ЗАПУЩЕН ПРОТОКОЛ ПЕРВОЙ ПОМОЩИ ПРИ ОЖОГЕ!")
        time.sleep(1)

        steps = [
            "Шаг 1: Немедленно промойте место ожога холодной проточной водой в течение 15-20 минут.",
            "Шаг 2: Снимите украшения и одежду с обожженного участка.",
            "Шаг 3: НЕ наносите масла, кремы или лед на ожог.",
            "Шаг 4: Накройте ожог стерильной несинтетической тканью.",
            "Шаг 5: При сильном ожоге вызовите скорую помощь по номеру 103."
        ]

        for step in steps:
            self.voice.speak(step)
            time.sleep(2)

        self.voice.speak("Вызовите лаборанта для оказания дальнейшей помощи.")

    def cut_protocol(self):
        """Протокол при порезе"""
        self.voice.speak("⚠️ ЗАПУЩЕН ПРОТОКОЛ ПЕРВОЙ ПОМОЩИ ПРИ ПОРЕЗЕ!")
        time.sleep(1)

        steps = [
            "Шаг 1: Промойте рану водой с мылом.",
            "Шаг 2: Остановите кровотечение, прижав стерильную салфетку.",
            "Шаг 3: Обработайте края раны антисептиком.",
            "Шаг 4: Наложите стерильную повязку.",
            "Шаг 5: При глубоком порезе обратитесь к врачу."
        ]

        for step in steps:
            self.voice.speak(step)
            time.sleep(2)

        self.voice.speak("Обратитесь в медицинский пункт.")

    def general_emergency(self, situation):
        """Общий протокол"""
        self.voice.speak("Запущен общий протокол безопасности.")
        self.voice.speak("Пожалуйста, опишите ситуацию подробнее или вызовите лаборанта.")

        # Симуляция отправки сообщения
        self.voice.speak("Уведомление отправлено дежурному лаборанту.")
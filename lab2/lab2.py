class SystemError(Exception):
    pass


class StudentNeNaidenError(SystemError):
    pass


class DisciplinaNedostupnaError(SystemError):
    pass


class UzheZapisanError(SystemError):
    pass


class NeZapisanError(SystemError):
    pass


class NevernayaOcenkaError(SystemError):
    pass


class PerevodError(SystemError):
    pass


class NevernayaSpecialnostError(SystemError):
    pass


PROHODNOY_BALL = 4

SPECIALNOSTI = {
    "ПИ": "Прикладная информатика",
    "КБ": "Кибербезопасность",
    "РФ": "Радиофизика и информационные технологии",
    "ИнтЭЛ": "Интеллектуальная электроника",
}


class Disciplina:
    def __init__(self, nazvanie, vid_kontrolya, specialnosti):
        self.nazvanie = nazvanie
        self.vid_kontrolya = vid_kontrolya
        self.specialnosti = list(specialnosti)


class Kafedra:
    def __init__(self, nazvanie):
        self.nazvanie = nazvanie
        self.discipliny = []

    def dobavit_disciplinu(self, disciplina):
        if disciplina not in self.discipliny:
            self.discipliny.append(disciplina)


class Student:
    def __init__(self, student_id, fio, kod_spec):
        self.student_id = student_id
        self.fio = fio
        self.kod_spec = kod_spec
        self.semestr = 1
        self.tekushie_ocenki = {}     
        self.proshlye_semestry = {}   


class Fakultet:
    def __init__(self, nazvanie):
        self.nazvanie = nazvanie
        self.specialnosti = []
        self.kafedry = []
        self.discipliny = {}
        self.studenty = {}
        self._sleduyushiy_id = 1

    def nayti_studenta(self, student_id):
        if student_id not in self.studenty:
            raise StudentNeNaidenError(f"Студент с ID {student_id} не найден")
        return self.studenty[student_id]

    def nayti_kafedru(self, nazvanie_disc, kod_spec):
        disciplina = self.discipliny.get(nazvanie_disc)
        if disciplina is None or kod_spec not in disciplina.specialnosti:
            return None
        for kafedra in self.kafedry:
            if disciplina in kafedra.discipliny:
                return kafedra
        return None

    def dostupnye_discipliny(self, kod_spec):
        spisok = []
        for nazvanie, disciplina in self.discipliny.items():
            if kod_spec in disciplina.specialnosti:
                kafedra = self.nayti_kafedru(nazvanie, kod_spec)
                if kafedra is not None:
                    spisok.append(nazvanie)
        return spisok

    def zachislit_studenta(self, fio, kod_spec):
        if kod_spec not in self.specialnosti:
            raise NevernayaSpecialnostError("Указанная специальность не поддерживается на факультете")
        chistoe_fio = fio.strip()
        if not chistoe_fio:
            raise ValueError("ФИО не может быть пустым")
        noviy_id = self._sleduyushiy_id
        self._sleduyushiy_id += 1
        self.studenty[noviy_id] = Student(noviy_id, chistoe_fio, kod_spec)
        return noviy_id

    def otchislit_studenta(self, student_id):
        self.nayti_studenta(student_id)
        del self.studenty[student_id]

    def zapisat_na_disciplinu(self, student_id, nazvanie_disc):
        student = self.nayti_studenta(student_id)
        kafedra = self.nayti_kafedru(nazvanie_disc, student.kod_spec)
        if kafedra is None:
            raise DisciplinaNedostupnaError(
                f"Курс '{nazvanie_disc}' не ведётся для специальности {student.kod_spec}"
            )
        if nazvanie_disc in student.tekushie_ocenki:
            raise UzheZapisanError(f"Студент уже записан на '{nazvanie_disc}'")
        student.tekushie_ocenki[nazvanie_disc] = None
        return kafedra.nazvanie

    def ubrat_s_discipliny(self, student_id, nazvanie_disc):
        student = self.nayti_studenta(student_id)
        if nazvanie_disc not in student.tekushie_ocenki:
            raise NeZapisanError(f"Студент не числится на курсе '{nazvanie_disc}'")
        if student.tekushie_ocenki[nazvanie_disc] is not None:
            raise SystemError("Нельзя снять курс, по которому уже выставлена оценка")
        del student.tekushie_ocenki[nazvanie_disc]

    def postavit_ocenku(self, student_id, nazvanie_disc, ocenka):
        student = self.nayti_studenta(student_id)
        if nazvanie_disc not in student.tekushie_ocenki:
            raise NeZapisanError(f"Студент не записан на '{nazvanie_disc}'")
        if not isinstance(ocenka, int) or isinstance(ocenka, bool) or ocenka < 0 or ocenka > 10:
            raise NevernayaOcenkaError("Оценка должна быть целым числом от 0 до 10")
        student.tekushie_ocenki[nazvanie_disc] = ocenka

    def perevesti_studenta(self, student_id):
        student = self.nayti_studenta(student_id)
        if not student.tekushie_ocenki:
            raise PerevodError("У студента нет дисциплин в текущем семестре")
        for nazvanie, ocenka in student.tekushie_ocenki.items():
            if ocenka is None:
                raise PerevodError(f"Нет оценки по дисциплине '{nazvanie}'")
            if ocenka < PROHODNOY_BALL:
                raise PerevodError(f"Дисциплина '{nazvanie}' не сдана (оценка {ocenka})")
        student.proshlye_semestry[student.semestr] = dict(student.tekushie_ocenki)
        student.tekushie_ocenki = {}
        student.semestr += 1
        return student.semestr

    def _sobrat_vse_zapisi(self, student):
        stroki = []
        for nomer_sem in sorted(student.proshlye_semestry):
            for nazvanie, ocenka in student.proshlye_semestry[nomer_sem].items():
                stroki.append((nomer_sem, nazvanie, ocenka))
        for nazvanie, ocenka in student.tekushie_ocenki.items():
            stroki.append((student.semestr, nazvanie, ocenka))
        return stroki

    def _sredniy_ball(self, student):
        ocenki = [ocenka for _, _, ocenka in self._sobrat_vse_zapisi(student) if ocenka is not None]
        if not ocenki:
            return None
        return sum(ocenki) / len(ocenki)

    def sohranit_vedomost_studenta(self, student_id):
        student = self.nayti_studenta(student_id)
        imya_faila = f"vedomost_student_{student.student_id}.txt"
        with open(imya_faila, "w", encoding="utf-8") as fail:
            fail.write("Ведомость успеваемости студента\n")
            fail.write(f"ФИО: {student.fio} (ID: {student.student_id})\n")
            fail.write(f"Специальность: {SPECIALNOSTI[student.kod_spec]}\n")
            fail.write(f"Текущий семестр: {student.semestr}\n\n")
            fail.write("Дисциплины:\n")
            zapisi = self._sobrat_vse_zapisi(student)
            if not zapisi:
                fail.write("  записей пока нет\n")
            else:
                for nomer_sem, nazvanie, ocenka in zapisi:
                    kafedra = self.nayti_kafedru(nazvanie, student.kod_spec)
                    nazvanie_kaf = kafedra.nazvanie if kafedra else "кафедра не указана"
                    tekst_ocenki = "не выставлена" if ocenka is None else str(ocenka)
                    fail.write(f"  Семестр {nomer_sem} | {nazvanie} | {nazvanie_kaf} | {tekst_ocenki}\n")
            sredniy = self._sredniy_ball(student)
            if sredniy is None:
                fail.write("\nСредний балл: нет оценок\n")
            else:
                fail.write(f"\nСредний балл: {round(sredniy, 2)}\n")
        return imya_faila

    def sohranit_vedomost_discipliny(self, nazvanie_disc):
        disciplina = self.discipliny.get(nazvanie_disc)
        if disciplina is None:
            raise DisciplinaNedostupnaError(f"Дисциплина '{nazvanie_disc}' не найдена")

        nazvanie_kaf = "не закреплена"
        for kafedra in self.kafedry:
            if disciplina in kafedra.discipliny:
                nazvanie_kaf = kafedra.nazvanie
                break

        sdavshie = []
        for student in self.studenty.values():
            for _, nazvanie, ocenka in self._sobrat_vse_zapisi(student):
                if nazvanie == nazvanie_disc and ocenka is not None and ocenka >= PROHODNOY_BALL:
                    sdavshie.append((student.fio, ocenka))

        bezopasnoe_imya = nazvanie_disc.replace(" ", "_")
        imya_faila = f"vedomost_disciplina_{bezopasnoe_imya}.txt"
        with open(imya_faila, "w", encoding="utf-8") as fail:
            fail.write(f"Ведомость по дисциплине: {nazvanie_disc}\n")
            fail.write(f"Форма контроля: {disciplina.vid_kontrolya}\n")
            fail.write(f"Читающая кафедра: {nazvanie_kaf}\n\n")
            if not sdavshie:
                fail.write("Студенты, успешно изучившие курс, пока отсутствуют\n")
            else:
                fail.write("Изучили дисциплину:\n")
                summa = 0
                for fio, ocenka in sdavshie:
                    fail.write(f"  {fio} — {ocenka}\n")
                    summa += ocenka
                fail.write(f"\nСредний балл: {round(summa / len(sdavshie), 2)}\n")
        return imya_faila


def sozdat_fakultet():
    fakultet = Fakultet("Факультет радиофизики и компьютерных технологий")
    fakultet.specialnosti = list(SPECIALNOSTI.keys())

    kaf_mat = Kafedra("Кафедра высшей математики и математической физики")
    kaf_it = Kafedra("Кафедра информатики и компьютерных систем")
    kaf_kb = Kafedra("Кафедра кибербезопасности и информационных технологий")
    kaf_fiz = Kafedra("Кафедра физики и аэрокосмических технологий")
    fakultet.kafedry = [kaf_mat, kaf_it, kaf_kb, kaf_fiz]

    spisok_disciplin = [
        ("Математический анализ", "экзамен", ["ПИ", "КБ", "РФ", "ИнтЭЛ"], kaf_mat),
        ("Линейная алгебра", "экзамен", ["ПИ", "КБ", "РФ", "ИнтЭЛ"], kaf_mat),
        ("Программирование", "экзамен", ["ПИ", "ИнтЭЛ"], kaf_it),
        ("Базы данных", "зачёт", ["ПИ", "КБ"], kaf_it),
        ("Криптография", "экзамен", ["КБ"], kaf_kb),
        ("Физика", "зачёт", ["РФ", "ИнтЭЛ"], kaf_fiz),
    ]

    for nazvanie, vid, specs, kafedra in spisok_disciplin:
        d = Disciplina(nazvanie, vid, specs)
        fakultet.discipliny[nazvanie] = d
        kafedra.dobavit_disciplinu(d)

    fakultet.zachislit_studenta("Иванов Иван", "ПИ")
    fakultet.zachislit_studenta("Петров Пётр", "КБ")
    fakultet.zachislit_studenta("Сидорова Анна", "РФ")
    return fakultet


def menu_studenta(fakultet, student_id):
    student = fakultet.nayti_studenta(student_id)
    print(f"Карточка: {student.fio} | {SPECIALNOSTI[student.kod_spec]} | {student.semestr} семестр")
    while True:
        print("\n1. Записать на дисциплину")
        print("2. Удалить с дисциплины")
        print("3. Выставить оценку")
        print("4. Перевести в следующий семестр")
        print("5. Сформировать ведомость студента")
        print("6. Отчислить студента")
        print("0. Вернуться в главное меню")
        vibor = input("Выберите пункт: ").strip()
        try:
            if vibor == "1":
                dostupnye = fakultet.dostupnye_discipliny(student.kod_spec)
                print("Доступные дисциплины:")
                for item in dostupnye:
                    print(" ", item)
                nazvanie = input("Название дисциплины: ").strip()
                kaf_name = fakultet.zapisat_na_disciplinu(student_id, nazvanie)
                print(f"Записан на '{nazvanie}' (кафедра: {kaf_name})")
            elif vibor == "2":
                for nazvanie in student.tekushie_ocenki:
                    print(" ", nazvanie)
                nazvanie = input("Название дисциплины: ").strip()
                fakultet.ubrat_s_discipliny(student_id, nazvanie)
                print(f"Дисциплина '{nazvanie}' убрана")
            elif vibor == "3":
                for nazvanie, ocenka in student.tekushie_ocenki.items():
                    podpis = "оценки нет" if ocenka is None else str(ocenka)
                    print(f"  {nazvanie} — {podpis}")
                nazvanie = input("Название дисциплины: ").strip()
                ocenka = int(input("Оценка (0-10): ").strip())
                fakultet.postavit_ocenku(student_id, nazvanie, ocenka)
                print("Оценка сохранена")
            elif vibor == "4":
                noviy_sem = fakultet.perevesti_studenta(student_id)
                print(f"Студент переведён на {noviy_sem} семестр")
            elif vibor == "5":
                fail_path = fakultet.sohranit_vedomost_studenta(student_id)
                print(f"Файл сохранён: {fail_path}")
            elif vibor == "6":
                fakultet.otchislit_studenta(student_id)
                print("Студент отчислен")
                break
            elif vibor == "0":
                break
            else:
                print("Неизвестный пункт меню")
        except SystemError as err:
            print("Ошибка:", err)
        except ValueError:
            print("Ошибка: ожидалось корректное число")


def main():
    fakultet = sozdat_fakultet()
    while True:
        print(f"\n=== {fakultet.nazvanie} ===")
        print("1. Зачислить студента")
        print("2. Работа со студентом по ID")
        print("3. Ведомость по дисциплине")
        print("0. Выход")
        vibor = input("Выберите пункт: ").strip()
        try:
            if vibor == "1":
                fio = input("ФИО: ").strip()
                print("Специальности:")
                for kod, nazvanie in SPECIALNOSTI.items():
                    print(f"  {kod} — {nazvanie}")
                kod_spec = input("Код специальности: ").strip()
                noviy_id = fakultet.zachislit_studenta(fio, kod_spec)
                print(f"Студент зачислен, присвоен ID: {noviy_id}")
            elif vibor == "2":
                student_id = int(input("Введите ID студента: ").strip())
                menu_studenta(fakultet, student_id)
            elif vibor == "3":
                nazvanie_disc = input("Название дисциплины: ").strip()
                fail_path = fakultet.sohranit_vedomost_discipliny(nazvanie_disc)
                print(f"Файл сохранён: {fail_path}")
            elif vibor == "0":
                break
            else:
                print("Неизвестный пункт меню")
        except SystemError as err:
            print("Ошибка:", err)
        except ValueError:
            print("Ошибка: нужно ввести число")


main()
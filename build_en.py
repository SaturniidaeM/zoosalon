#!/usr/bin/env python3
# Собирает index-en.html из index.html: заменяет русские строки на английские
# и правит <html lang>, hreflang и переключатель языка.
# Запуск: python build_en.py (из папки проекта)

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src_path = ROOT / "index.html"
dst_path = ROOT / "index-en.html"

PAIRS = [
    # head
    ("ФЁН — зоосалон на Покровке: груминг собак и кошек",
     "FYON — grooming salon on Pokrovka: dogs and cats"),
    ("Зоосалон «ФЁН» на Покровке: гигиенический комплекс, модельная стрижка и экспресс-уход для собак и кошек. Без наркоза, цена до начала работы, запись онлайн.",
     "FYON grooming salon on Pokrovka: full grooming, styled haircuts and express care for dogs and cats. No sedation, the price before we start, online booking."),
    ("Перейти к содержанию", "Skip to content"),

    # шапка
    ("ФЁН, зоосалон — в начало страницы", "FYON grooming salon — back to top"),
    ("Основная навигация", "Main navigation"),
    ("Язык сайта", "Site language"),
    ("Позвонить", "Call us"),
    ("Меню", "Menu"),

    # первый экран
    ("Москва · Покровка, 27", "Moscow · Pokrovka 27"),
    ("вт–вс 10:00–21:00", "Tue–Sun 10:00–21:00"),
    ("Хвост держится <em>пистолетом</em>", "A tail that stands <em>at attention</em>"),
    ("Груминг для собак и кошек в маленьком салоне на Покровке. Три стола, два грумера и никакого конвейера: питомцу отдан весь его час. Без наркоза, без «потерпите, он у нас обычно спокойный».",
     "Grooming for dogs and cats in a small salon on Pokrovka. Three tables, two groomers and no conveyor belt: your pet gets their full hour. No sedation, no “he is usually fine with us”."),
    ("Записаться на груминг", "Book a grooming"),
    ("Услуги и цены", "Services & prices"),
    ("лет на Покровке", "years on Pokrovka"),
    ("грумера, 3 стола", "groomers, 3 tables"),
    ("недели ожидания", "weeks of wait"),
    ("джек-рассел · 2 ч 10 мин", "Jack Russell · 2 h 10 min"),
    ("Иллюстрация: голова джек-рассел-терьера Марго после стрижки, нарисована тушью",
     "Illustration: Margo the Jack Russell terrier after a haircut, drawn in ink"),
    ("ПЕРВЫЙ ВИЗИТ", "FIRST VISIT"),
    ("КОНСУЛЬТАЦИЯ", "CONSULTATION"),

    # бегущая строка
    ("ножницы, не машинка", "scissors, not clippers"),
    ("без наркоза", "no sedation"),
    ("без клетки", "no cages"),
    ("колтуны", "mats"),
    ("линька", "shedding"),
    ("когти", "nails"),
    ("собаки", "dogs"),
    ("кошки", "cats"),

    # услуги
    ("Три услуги,<br>без&nbsp;меню на&nbsp;сорок&nbsp;пунктов",
     "Three services,<br>not a&nbsp;forty-item&nbsp;menu"),
    ("Всё, что нужно городской собаке и кошке. Если случай сложнее — позвоните, назовём цену до записи и не будем придумывать позицию в прайсе на ходу.",
     "Everything a city dog or cat needs. If the case is trickier, call us: we name the price before you book and we will not invent a new line in the price list on the fly."),
    ("Гигиенический комплекс — от 2 900 ₽", "Full grooming package — from 2,900 ₽"),
    ("Модельная стрижка — от 4 400 ₽", "Styled haircut — from 4,400 ₽"),
    ("Экспресс-уход «Лапы и уши» — 1 200 ₽", "Express care “Paws & ears” — 1,200 ₽"),
    ("Пока не знаю, нужна консультация", "Not sure yet, I need advice"),
    ("Гигиенический комплекс", "Full grooming package"),
    ("Помыть, высушить, привести в порядок когти, уши и подушечки. Стрижка формы — только если сами попросите.",
     "Bath, dry, tidy up nails, ears and paw pads. Shaping the coat only if you ask for it."),
    ("1 ч 30 мин · собаки 3–25 кг, кошки", "1 h 30 min · dogs 3–25 kg, cats"),
    ("Модельная стрижка", "Styled haircut"),
    ("Форма по породе — или по вашей картинке. Работаем ножницами, три раза разворачиваем собаку к зеркалу и правим то, что видно.",
     "A shape by breed standard or by your photo. We work with scissors, turn the dog to the mirror three times and fix whatever shows."),
    ("2–3 ч · собаки от 5 кг", "2–3 h · dogs from 5 kg"),
    ("Экспресс-уход «Лапы и уши»", "Express care “Paws & ears”"),
    ("Двадцать пять минут, чтобы питомец перестал цокать когтями по паркету и снова слышал, что вы ему говорите.",
     "Twenty-five minutes so your pet stops clicking their nails on the parquet and hears you again."),
    ("25 мин · без записи в будни до 12:00", "25 min · walk-in on weekdays before 12:00"),
    ("от 2 900 ₽", "from 2,900 ₽"),
    ("от 4 400 ₽", "from 4,400 ₽"),
    ("1 200 ₽", "1,200 ₽"),
    ("Подробнее", "Details"),
    ("Кошки — отдельно", "Cats are separate"),
    ("В зале, где стригут собак, кошек не бывает вовсе. Свой тихий угол, свой стол, полотенца без запаха чужой собаки и грумер, который умеет ждать.",
     "There are never cats in the room where dogs are groomed. Their own quiet corner, their own table, towels without another dog's smell, and a groomer who knows how to wait."),
    ("Записать кошку", "Book a cat"),

    # визит
    ("Как проходит час у нас", "How the hour goes"),
    ("Знакомство, 10 минут", "Meeting, 10 minutes"),
    ("Без ножниц. Даём обнюхать стол, включаем компрессор в другой комнате, смотрим, как питомец реагирует на звук и на чужие руки.",
     "No scissors. We let them sniff the table, run the dryer in another room and watch how they react to the noise and to unfamiliar hands."),
    ("План и цена", "Plan and price"),
    ("Говорим, что получится из этой шерсти, а что не получится, и называем цену. После начала работы она не меняется.",
     "We say what this coat can and cannot become, and name the price. Once we start, it does not change."),
    ("Работа и паузы", "Work and breaks"),
    ("Если питомец устал — останавливаемся, даём воду и перерыв. Дважды звоним: когда начали и когда забирать.",
     "If the pet is tired, we stop, offer water and take a break. We call twice: when we start and when to pick up."),
    ("Фото и памятка", "Photo and notes"),
    ("Фотографии до и после, записка с датой следующего визита и честный список того, что нужно расчёсывать дома.",
     "Before and after photos, a note with the next visit date and an honest list of what to brush at home."),

    # работы
    ("Кого стригли на этой неделе", "Groomed this week"),
    ("Три карточки из журнала записи. Все иллюстрации нарисованы для этого проекта — по фотографиям из салона.",
     "Three cards from the appointment book. All illustrations were drawn for this project, from photos taken in the salon."),
    ("Иллюстрация: джек-рассел-терьер Марго в терракотовом цвете",
     "Illustration: Margo the Jack Russell terrier in terracotta"),
    ("джек-рассел-терьер · модельная стрижка · 2 ч 10 мин", "Jack Russell terrier · styled cut · 2 h 10 min"),
    ("Иллюстрация: миттельшнауцер Бим в зелёном цвете", "Illustration: Bim the schnauzer in green"),
    ("миттельшнауцер · комплекс + вычёсывание · 2 ч 40 мин", "schnauzer · full groom + brushing · 2 h 40 min"),
    ("Иллюстрация: кошка Мура в жёлтом цвете", "Illustration: Mura the cat in yellow"),
    ("кошка, метис · экспресс-уход в тихом зале · 40 мин", "cat, mixed breed · express care in the quiet room · 40 min"),
    ("Иллюстрация не загрузилась", "Illustration failed to load"),
    ("В журнале ещё 4 212 стрижек. Свою собаку мы снимем так же — на ту же стену у окна.",
     "There are 4,212 more haircuts in the book. We will photograph your dog the same way, against the same wall by the window."),

    # салон
    ("Двадцать семь метров в подвале на Покровке", "Twenty-seven square metres in a basement on Pokrovka"),
    ("«ФЁН» открылся в 2014 году: один стол, одна собака, одна грумерша Вера. Сейчас столов три, а правило то же — не больше трёх питомцев в салоне одновременно, чтобы никто никого не ждал в клетке.",
     "FYON opened in 2014: one table, one dog, one groomer, Vera. Now there are three tables, but the rule is the same: never more than three pets in the salon at once, so nobody waits in a cage."),
    ("Мне проще отказать в записи, чем сделать красиво на фотографии и плохо для собаки.",
     "I would rather turn down a booking than make a dog look good in a photo and feel bad in real life."),
    ("Вера Круглова", "Vera Kruglova"),
    ("грумер, 11 лет практики", "groomer, 11 years of practice"),
    ("Мы делаем", "What we do"),
    ("Стрижём без наркоза и без фиксации «в растяжку».", "We groom without sedation and without stretching a dog out."),
    ("Называем цену до работы и держим её до конца.", "We name the price before we start and hold it to the end."),
    ("Останавливаемся, если питомец устал, — и звоним вам.", "We stop if the pet is tired and call you."),
    ("Держим кошек отдельно: в зале с собаками их нет.", "We keep cats apart: no cats in the room with dogs."),
    ("Мы не делаем", "What we don't do"),
    ("Не стрижём «под машинку, чтобы быстрее».", "We don't clip everything off “to be quick”."),
    ("Не оставляем питомца на весь день.", "We don't keep a pet for the whole day."),
    ("Не красим шерсть и не клеим стразы.", "We don't dye coats or glue on rhinestones."),
    ("Не принимаем с необработанными блохами — сначала обработка дома.",
     "We don't take pets with untreated fleas: treat them at home first."),

    # контакты и форма
    ("Оставьте заявку", "Send a request"),
    ("Перезвоним в течение дня, спросим породу и вес — и подберём время. Обычно ближайшее окно через две недели, в будни утром быстрее.",
     "We call back during the day, ask about breed and weight, and find a time. The nearest slot is usually two weeks out; weekday mornings are faster."),
    ("Как вас зовут", "Your name"),
    ("Почта для ответа", "Email for the reply"),
    ("Например, Ника", "For example, Nicky"),
    ("Выберите услугу", "Choose a service"),
    ("Что важно знать о питомце", "What we should know about your pet"),
    ("Порода, вес, возраст, характер: боится фена, не даёт трогать уши…",
     "Breed, weight, age, temperament: afraid of the dryer, won't let us touch the ears…"),
    ("Поможет не тратить ваши 10 минут на знакомство.", "It saves you ten minutes of introductions."),
    ("Проверить заявку", "Check the request"),
    ("Это учебная форма: заявка не отправляется и не сохраняется. Поля проверяются в браузере — ни о какой серверной проверке речи нет.",
     "This is a study form: the request is not sent and not stored. Fields are checked in the browser — there is no server-side validation here."),
    ("Куда приезжать", "Where to come"),
    ("Москва, ул. Покровка, 27", "Moscow, 27 Pokrovka St"),
    ("Вход со двора, вторая арка. 5 минут от м. «Китай-город».",
     "Enter from the courtyard, second arch. 5 minutes from Kitay-Gorod metro."),
    ("Часы", "Hours"),
    ("Понедельник — выходной. 1 января не работаем, 31 декабря — до 18:00.",
     "Closed on Mondays. Closed on 1 January, open until 18:00 on 31 December."),
    ("Связаться", "Contact"),
    ("Telegram: @fen_zoo — пишем там же, где записываем.", "Telegram: @fen_zoo — we book there too."),
    ("Если питомец боится незнакомых мест — приходите за 10 минут до записи, посидите в холле. Никто не выгонит.",
     "If your pet is afraid of unfamiliar places, come 10 minutes early and sit in the waiting room. Nobody will chase you out."),
    ("вт–вс, 10:00–21:00", "Tue–Sun, 10:00–21:00"),
    ("обязательно", "required"),
    ("необязательно", "optional"),

    # подвал
    ("Сайт и иллюстрации — <strong>Лукаш Вероника</strong>",
     "Site and illustrations — <strong>Veronika Lukash</strong>"),
    ("зоосалон на Покровке", "grooming salon on Pokrovka"),
    ("Навигация в подвале", "Footer navigation"),
    ("Наверх ↑", "Back to top ↑"),
    ("© 2026 Зоосалон «ФЁН». Учебный проект: заявки не отправляются, оплата не принимается.",
     "© 2026 FYON grooming salon. Study project: requests are not sent, no payments are taken."),
    ("Иллюстрации нарисованы для проекта. Шрифты — системные, без внешних запросов.",
     "Illustrations were drawn for this project. Fonts are system fonts, no external requests."),
    ("Без JavaScript форма не проверится, а окна с описанием услуг не откроются. Включите его, если хотите пройти демо целиком.",
     "Without JavaScript the form cannot be checked and the service windows will not open. Enable it to walk through the whole demo."),
    ("Наверх, к началу страницы", "Back to top"),

    # диалоги
    ("Закрыть окно", "Close the window"),
    ("Услуга 01", "Service 01"),
    ("Услуга 02", "Service 02"),
    ("Услуга 03", "Service 03"),
    ("Базовый визит: помыть, высушить и привести в порядок всё, что мешает питомцу жить. Форма не меняется — только убираем лишнее.",
     "The basic visit: bath, dry and tidy everything that bothers your pet. The shape stays, we just remove what is in the way."),
    ("Длительность", "Duration"),
    ("Кому", "For"),
    ("Цена", "Price"),
    ("собаки 3–25 кг, кошки", "dogs 3–25 kg, cats"),
    ("собаки от 5 кг", "dogs from 5 kg"),
    ("любой питомец, кроме щенков до 4 мес.", "any pet except puppies under 4 months"),
    ("Что входит", "What's included"),
    ("Мытьё шампунем под тип шерсти, кондиционер.", "Bath with a shampoo matched to the coat, plus conditioner."),
    ("Сушка компрессором, без клетки и без «отсидки».", "Drying with a blower, no cage, no waiting it out."),
    ("Когти, уши, глаза, подушечки лап.", "Nails, ears, eyes, paw pads."),
    ("Вычёсывание и лёгкая коррекция морды, лап и хвоста.", "Brushing and a light tidy-up of the face, paws and tail."),
    ("Если шерсть в колтунах, разбор добавляется к времени и цене. Скажем сумму до начала работы — не после.",
     "If the coat is matted, dematting adds time and money. We tell you the sum before we start, not after."),
    ("Записаться на комплекс", "Book this package"),
    ("Форма по стандарту породы или по вашей картинке. Самый долгий визит и самый заметный результат.",
     "A shape by breed standard or by your picture. The longest visit and the most visible result."),
    ("2–3 ч", "2–3 h"),
    ("Всё из гигиенического комплекса.", "Everything from the full grooming package."),
    ("Форма ножницами и машинкой, пропорции по породе.", "Shape with scissors and clippers, proportions by breed."),
    ("Три разворота перед зеркалом и правки на ходу.", "Three turns in front of the mirror and fixes along the way."),
    ("Финальная проверка «на три ракурса» — как это будет на фото.",
     "A final check “from three angles” — how it will look in photos."),
    ("Приносите картинку. Скажем честно, что получится из этой шерсти, а что придётся отращивать два месяца.",
     "Bring a picture. We will tell you honestly what this coat can do and what would take two months to grow back."),
    ("Записаться на стрижку", "Book a haircut"),
    ("Короткий визит между стрижками: когти, уши, лапы. Для тех, кто забежал по пути с прогулки.",
     "A short visit between haircuts: nails, ears, paws. For those who drop in on the way home from a walk."),
    ("25 мин", "25 min"),
    ("Когти — подрезка и подпиливание.", "Nails: trim and file."),
    ("Уши — чистка и осмотр без инструментов.", "Ears: cleaning and a check, no tools."),
    ("Лапы и подушечки, крем от трещин.", "Paws and pads, cream for cracks."),
    ("Сухой шампунь и расчёска, если есть время.", "Dry shampoo and a brush if there is time."),
    ("В будни до 12:00 берём без записи, если стол свободен. Позвоните заранее — займёт один звонок.",
     "On weekdays before 12:00 we take walk-ins if a table is free. Call ahead — it takes one call."),
    ("Записаться на уход", "Book this care"),
    ("Закрыть", "Close"),

    # английские версии картинок с подписями внутри
    ('assets/img/margo.svg', 'assets/img/margo-en.svg'),
    ('assets/img/bim.svg', 'assets/img/bim-en.svg'),
    ('assets/img/mura.svg', 'assets/img/mura-en.svg'),

    # общие короткие слова (в конце, после длинных строк)
    ("Кошки в салоне", "Cats in the salon"),
    ("1 ч 30 мин", "1 h 30 min"),
    ("<!-- ============ ПЕРВЫЙ ЭКРАН ============ -->", "<!-- ============ HERO ============ -->"),
    ("<!-- ============ УСЛУГИ ============ -->", "<!-- ============ SERVICES ============ -->"),
    ("<!-- ============ КАК ПРОХОДИТ ВИЗИТ ============ -->", "<!-- ============ THE VISIT ============ -->"),
    ("<!-- ============ РАБОТЫ ============ -->", "<!-- ============ WORKS ============ -->"),
    ("<!-- ============ О САЛОНЕ ============ -->", "<!-- ============ ABOUT THE SALON ============ -->"),
    ("<!-- ============ КОНТАКТЫ И ФОРМА ============ -->", "<!-- ============ CONTACTS AND FORM ============ -->"),
    ("<!-- ============ ДИАЛОГИ УСЛУГ ============ -->", "<!-- ============ SERVICE DIALOGS ============ -->"),
    ("зоосалон", "grooming salon"),
    ("Услуги", "Services"),
    ("Работы", "Works"),
    ("Салон", "Salon"),
    ("Запись", "Booking"),
    ("Визит", "The visit"),
    ("Услуга", "Service"),
    ("Марго", "Margo"),
    ("Бим", "Bim"),
    ("Мура", "Mura"),
    ("ФЁН", "FYON"),
]

html = src_path.read_text(encoding="utf-8")


def phrase_pattern(phrase: str) -> str:
    """Пробелы в исходнике могут быть переносами строк — матчим как \s+."""
    parts = [re.escape(part) for part in phrase.split(" ")]
    return r"\s+".join(parts)


# длинные строки первыми, чтобы не портить вложенные совпадения
for ru, en in sorted(PAIRS, key=lambda p: len(p[0]), reverse=True):
    if ru == "Услуга":
        # только подпись поля формы, не «Услуга 01»
        html = re.sub(r'(<label class="field__label" for="f-service">)Услуга', r"\1Service", html)
        continue
    html = re.sub(phrase_pattern(ru), lambda m, text=en: text, html, flags=re.UNICODE)

html = html.replace('<html lang="ru">', '<html lang="en">', 1)
if 'hreflang="en"' not in html:
    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        '<link rel="alternate" hreflang="ru" href="index.html">\n'
        '  <link rel="alternate" hreflang="en" href="index-en.html">\n'
        '  <link rel="stylesheet" href="style.css">',
        1,
    )
html = html.replace(
    '<div class="lang-switch" role="group" aria-label="Site language">\n'
    '        <a href="index.html" hreflang="ru" lang="ru" aria-current="true">RU</a>\n'
    '        <span class="lang-switch__sep" aria-hidden="true">/</span>\n'
    '        <a href="index-en.html" hreflang="en" lang="en">EN</a>\n'
    '      </div>',
    '<div class="lang-switch" role="group" aria-label="Site language">\n'
    '        <a href="index.html" hreflang="ru" lang="ru">RU</a>\n'
    '        <span class="lang-switch__sep" aria-hidden="true">/</span>\n'
    '        <a href="index-en.html" hreflang="en" lang="en" aria-current="true">EN</a>\n'
    '      </div>',
    1,
)

dst_path.write_text(html, encoding="utf-8")

# --- отчёт ---
left = [
    (i + 1, line.strip())
    for i, line in enumerate(html.splitlines())
    if re.search(r"[А-Яа-яЁё]", line)
]
report = [f"index-en.html: {len(html.splitlines())} строк, кириллических строк: {len(left)}"]
for num, line in left[:40]:
    report.append(f"  {num}: {line[:160]}")
(ROOT / "_report.txt").write_text("\n".join(report), encoding="utf-8")
print(f"ready: {len(left)} cyrillic lines left")
sys.exit(0)



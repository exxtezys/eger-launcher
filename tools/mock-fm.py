#!/usr/bin/env python3
"""Render 1:1 previews of every FancyMenu layout on top of the real background."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "src/main/resources/config/fancymenu/assets")
OUTDIR = os.path.join(ROOT, "build/fm-mocks")
os.makedirs(OUTDIR, exist_ok=True)

W, H = 427, 240
SCALE = 3
SW, SH = W*SCALE, H*SCALE

def load_font(size, bold=False):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf', size)
    except Exception:
        return ImageFont.load_default()

def R(x, y, w, h):
    return (x*SCALE, y*SCALE, (x+w)*SCALE, (y+h)*SCALE)

def T(x, y):
    return (x*SCALE, y*SCALE)

def fade(img, opacity):
    img = img.copy()
    img.putalpha(img.getchannel('A').point(lambda v: int(v*opacity)))
    return img

def blend_rect(img, rect, fill, radius=0):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, 'RGBA')
    if radius > 0:
        ld.rounded_rectangle(rect, radius=radius, fill=fill)
    else:
        ld.rectangle(rect, fill=fill)
    return Image.alpha_composite(img, layer)

def blend_text(img, pos, text, fill, font):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, 'RGBA')
    ld.text(pos, text, fill=fill, font=font)
    return Image.alpha_composite(img, layer)

bg = Image.open(os.path.join(ASSETS, 'anim_bg.gif')).convert('RGBA').resize((SW, SH), Image.LANCZOS)
paper_tex = Image.open(os.path.join(ASSETS, 'paper.png')).convert('RGBA')
paper_dark_tex = Image.open(os.path.join(ASSETS, 'paper_dark.png')).convert('RGBA')
stamp = Image.open(os.path.join(ASSETS, 'stamp_eger.png')).convert('RGBA')
brass = Image.open(os.path.join(ASSETS, 'brass_strip.png')).convert('RGBA')
btn_n = Image.open(os.path.join(ASSETS, 'btn_normal.png')).convert('RGBA')

# (name, headline, subhead, form_no, status, body, note, buttons, mode)
SCREENS = [
    ('ege-title', 'ДОСТУПНЫЕ РЕЖИМЫ', 'Объявление отдела майонеза', 'Ф-01', 'ОЖИДАЕТ НАЗНАЧЕНИЯ',
     ['Объект: дегустационная станция №7', 'Партия: майонез «Егерь», серия 1939', 'К допуску: уполномоченные сотрудники'],
     '', ['Играть', 'Сервер', 'Настройки', 'Выйти'], 'full'),
    ('ege-loading', 'ДЕГУСТАЦИЯ', 'Майонез maturity phase', 'Ф-07', 'ИДЁТ ПРОВЕРКА ПАРТИИ',
     ['Подготовка образцов...', 'Проверка герметичности тары', 'Ожидайте завершения процедуры'],
     'Ожидайте завершения процедуры', [], 'header'),
    ('ege-connect', 'ПОДКЛЮЧЕНИЕ', 'Установка связи со станцией', 'Ф-12', 'РАДИОКАНАЛ ОТКРЫТ',
     ['Вызов удалённой станции...', 'Согласование протокола передачи', 'Не отключайте радиолинию'],
     'Установка связи...', [], 'header'),
    ('ege-receiving', 'ПРИЁМ ДАННЫХ', 'Загрузка сохранения партии', 'Ф-14', 'ПЕРЕДАЧА ДОКУМЕНТОВ',
     ['Получение архива партии...', 'Сверка контрольных сумм', 'Целостность документов проверяется'],
     'Приём документов...', [], 'header'),
    ('ege-pause', 'ПАУЗА', 'Перерыв в дегустации', 'Ф-03', 'СЕАНС ПРИОСТАНОВЛЕН',
     ['Дегустация временно приостановлена', 'Материалы партии сохранены на столе', 'Возобновите при готовности'],
     '', ['Вернуться', 'Настройки', 'Выйти'], 'full'),
    ('ege-stations', 'СТАНЦИИ', 'Доступные дегустационные точки', 'Ф-11', 'РЕЕСТР СТАНЦИЙ',
     ['Выберите станцию из реестра', 'Проверьте статус соединения', 'Допуск только по пропуску НКПП'],
     'Выберите станцию в списке', [], 'header'),
    ('ege-options', 'НАСТРОЙКИ', 'Параметры дегустационной станции', 'Ф-09', 'РЕГУЛИРОВКА ОБОРУДОВАНИЯ',
     ['Отрегулируйте параметры станции', 'Изменения вступают немедленно', 'Храните бланк в архиве'],
     'Настройте параметры станции', [], 'header'),
    ('ege-newworld', 'НОВАЯ СТАНЦИЯ', 'Создание дегустационной точки', 'Ф-02', 'РЕГИСТРАЦИЯ ОБЪЕКТА',
     ['Заполните бланк регистрации', 'Укажите параметры новой станции', 'Объект будет занесён в архив НКПП'],
     'Заполните бланк регистрации', [], 'header'),
    ('ege-death', 'АКТ ПОТЕРИ', 'Дегустационная комиссия фиксирует', 'Ф-99', 'ПАРТИЯ УТРАЧЕНА',
     ['Зафиксирована потеря образца', 'Комиссия рекомендует повторный допуск', 'Материалы направлены в архив'],
     '', ['Возродиться', 'В меню'], 'full'),
    ('ege-disconnected', 'СВЯЗЬ ПОТЕРЯНА', 'Станция временно недоступна', 'Ф-13', 'КАНАЛ РАЗОРВАН',
     ['Радиоканал со станцией прерван', 'Проверьте линию связи', 'Повторите попытку подключения'],
     'Проверьте соединение', [], 'header'),
]

FOOTER = '© 1944 Опытная дегустационная станция · Архив НКПП'

def text_size(font, s):
    tmp = Image.new('RGBA', (1, 1))
    td = ImageDraw.Draw(tmp)
    bb = td.textbbox((0, 0), s, font=font)
    return bb[2]-bb[0], bb[3]-bb[1]

def render(screen, bg_frame):
    name, headline, subhead, form_no, status, body, note, buttons, mode = screen
    img = bg_frame.copy()
    ov = 0.32 if name == 'ege-death' else 0.20
    img = blend_rect(img, R(0, 0, 427, 240), (26, 20, 16, int(255*ov)))

    f_title = load_font(22*SCALE, True)
    f_sub = load_font(6*SCALE)
    f_head = load_font(int(12*SCALE*(0.64 if mode == 'header' else 1.0)), True)
    f_shead = load_font(int(7*SCALE*0.65))
    f_small = load_font(6*SCALE)
    f_body = load_font(int(6*SCALE*0.62))
    f_btn = load_font(7*SCALE, True)
    f_status = load_font(int(6*SCALE*(0.50 if mode == 'header' else 0.52)))
    f_footer = load_font(5*SCALE)

    if mode == 'header':
        img = blend_rect(img, R(8, 8, 250, 52), (196, 180, 138, 115), radius=5*SCALE)
        img = blend_rect(img, R(6, 6, 250, 52), (245, 232, 198, 230), radius=5*SCALE)
        pt = paper_tex.resize((250*SCALE, 52*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(pt, 0.14), T(6, 6))
        bt = brass.resize((250*SCALE, 3*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(bt, 0.60), T(6, 6))
        img.alpha_composite(fade(brass.resize((250*SCALE, 3*SCALE), Image.LANCZOS), 0.35), T(6, 55))
        img = blend_text(img, T(14, 12), 'ЕГЕРЬ', (139, 46, 34, 255), f_title)
        img = blend_rect(img, R(14, 30, 48, 1), (139, 46, 34, 230))
        img = blend_text(img, T(14, 33), 'НАРКОМАТ ПИЩЕВОЙ ПРОМЫШЛЕННОСТИ · 1939', (138, 120, 96, 255), load_font(5*SCALE))
        img = blend_text(img, T(14, 42), headline, (139, 46, 34, 255), f_head)
        img = blend_text(img, T(210, 12), form_no, (138, 114, 72, 255), f_small)
        img = blend_text(img, T(140, 43), status, (138, 120, 96, 255), f_status)
        img = blend_rect(img, R(340, 8, 80, 24), (230, 213, 176, 230), radius=4*SCALE)
        img.alpha_composite(fade(paper_dark_tex.resize((80*SCALE, 24*SCALE), Image.LANCZOS), 0.15), T(340, 8))
        img = blend_text(img, T(346, 12), 'НКПП', (139, 46, 34, 255), load_font(6*SCALE, True))
        img = blend_text(img, T(346, 20), '1939', (138, 120, 96, 255), load_font(5*SCALE))
    else:
        img = blend_rect(img, R(12, 12, 266, 218), (196, 180, 138, 140), radius=6*SCALE)
        img = blend_rect(img, R(10, 10, 266, 218), (245, 232, 198, 237), radius=6*SCALE)
        pt = paper_tex.resize((266*SCALE, 218*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(pt, 0.18), T(10, 10))
        bt = brass.resize((266*SCALE, 4*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(bt, 0.55), T(10, 10))
        for rx, ry, rw, rh in [(14, 14, 258, 1), (14, 223, 258, 1), (14, 14, 1, 210), (271, 14, 1, 210)]:
            img = blend_rect(img, R(rx, ry, rw, rh), (138, 114, 72, 77))
        img = blend_rect(img, R(282, 12, 135, 218), (26, 20, 16, 71), radius=6*SCALE)
        img = blend_rect(img, R(280, 10, 137, 218), (230, 213, 176, 204), radius=6*SCALE)
        tt = paper_dark_tex.resize((137*SCALE, 218*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(tt, 0.08), T(280, 10))
        img = blend_rect(img, R(280, 10, 137, 218), (26, 20, 16, 26), radius=6*SCALE)
        bt2 = brass.resize((137*SCALE, 6*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(bt2, 0.95), T(280, 10))
        img.alpha_composite(fade(bt2, 0.95), T(280, 222))
        st = stamp.resize((44*SCALE, 44*SCALE), Image.LANCZOS)
        img.alpha_composite(fade(st, 0.85), T(220, 14))
        img = blend_text(img, T(20, 18), 'ЕГЕРЬ', (26, 20, 16, 255), f_title)
        img = blend_text(img, T(18, 16), 'ЕГЕРЬ', (139, 46, 34, 255), f_title)
        img = blend_rect(img, R(18, 44, 72, 2), (139, 46, 34, 242))
        img = blend_rect(img, R(18, 47, 52, 1), (201, 169, 110, 217))
        img = blend_text(img, T(18, 50), 'НАРКОМАТ ПИЩЕВОЙ ПРОМЫШЛЕННОСТИ · 1939', (138, 120, 96, 255), f_sub)
        img = blend_text(img, T(18, 64), form_no, (138, 114, 72, 255), f_small)
        img = blend_text(img, T(52, 64), status, (138, 120, 96, 255), f_status)
        img = blend_rect(img, R(18, 74, 244, 1), (138, 114, 72, 89))
        img = blend_text(img, T(18, 80), headline, (139, 46, 34, 255), f_head)
        img = blend_text(img, T(18, 94), subhead, (138, 120, 96, 255), f_shead)
        for i, line in enumerate(body[:4]):
            yy = 112 + i*13
            img = blend_rect(img, R(18, yy+3, 2, 2), (139, 46, 34, 140), radius=SCALE)
            img = blend_text(img, T(24, yy), line, (33, 24, 18, 255), f_body)
        img = blend_rect(img, R(18, 196, 90, 1), (138, 114, 72, 89))
        img = blend_text(img, T(18, 198), 'Подпись ответственного', (168, 152, 120, 255), load_font(4*SCALE))
        img = blend_rect(img, R(160, 196, 60, 1), (138, 114, 72, 89))
        img = blend_text(img, T(160, 198), 'Дата', (168, 152, 120, 255), load_font(4*SCALE))
        img = blend_text(img, T(230, 198), 'Лист 1 / 1', (168, 152, 120, 255), load_font(4*SCALE))
        img = blend_text(img, T(287, 21), 'ПАНЕЛЬ УПРАВЛЕНИЯ', (26, 20, 16, 255), f_small)
        img = blend_rect(img, R(286, 30, 125, 1), (138, 114, 72, 89))
        img = blend_text(img, T(287, 35), form_no, (138, 114, 72, 255), f_small)
        img = blend_rect(img, R(286, 48, 125, 1), (138, 114, 72, 64))
        img = blend_text(img, T(286, 52), 'СЕКТОР 7 · АРХИВ 1939', (138, 120, 96, 255), load_font(int(6*SCALE*0.42)))
        if buttons:
            btn_w, btn_h, gap = 121, 20, 4
            total_h = len(buttons)*btn_h + (len(buttons)-1)*gap
            start_y = 218-10-total_h
            bx = 288
            for i, lab in enumerate(buttons):
                by = start_y + i*(btn_h+gap)
                bimg = btn_n.resize((btn_w*SCALE, btn_h*SCALE), Image.LANCZOS)
                img.alpha_composite(bimg, T(bx, by))
                tw, th = text_size(f_btn, lab)
                tx = (bx+btn_w/2)*SCALE-tw/2
                ty = (by+btn_h/2)*SCALE-th/2-SCALE
                img = blend_text(img, (int(tx+1), int(ty+1)), lab, (30, 20, 15, 180), f_btn)
                img = blend_text(img, (int(tx), int(ty)), lab, (245, 235, 211, 255), f_btn)
        else:
            ny = 168
            img = blend_rect(img, R(286, 162, 40, 1), (138, 114, 72, 89))
            for i, nl in enumerate([l for l in note.split('\n') if l.strip()][:4]):
                img = blend_text(img, T(286, ny+i*11), nl, (138, 120, 96, 255), f_body)

    fw, fh = text_size(f_footer, FOOTER)
    img = blend_text(img, (int((SW-fw)/2)+1, int((240-10)*SCALE)+1), FOOTER, (26, 20, 16, 150), f_footer)
    img = blend_text(img, (int((SW-fw)/2), int((240-10)*SCALE)), FOOTER, (216, 196, 154, 255), f_footer)
    return img

for screen in SCREENS:
    img = render(screen, bg)
    img.convert('RGB').save(os.path.join(OUTDIR, screen[0]+'.png'))
    print('ok', screen[0])

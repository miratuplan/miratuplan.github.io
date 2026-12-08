import sys
from reel import *

X = 90
def wl(*t):  # línea blanca simple
    return [(x if isinstance(x, tuple) else (x, WHITE)) for x in t]
def il(*t):
    return [(x if isinstance(x, tuple) else (x, INK)) for x in t]

def reel1():
    sc = []
    els = [El(chip_img('ASESORÍA DE SALUD', GREEN, INK, 40), X, 380, 0.0, 'left')]
    a, y = lines([wl('¿Tu plan de'), wl('isapre sube'), wl('cada año…')], X, 500, 0.15, size=120)
    b, _ = lines([wl('y ', ('nunca', GREEN), ' lo has'), wl('revisado?')], X, y + 30, 1.2, size=120)
    sc.append(Scene(3.4, BLUE, els + a + b, make_deco(WHITE)))
    big = text_img([('3', GREEN)], '800', 400)
    els = [El(big, X - 10, 330, 0.0, 'pop', 0.55)]
    a, _ = lines([il('señales de que'), il('podrías estar'), il(('pagando de más', BLUE))], X, 860, 0.35, size=108)
    sc.append(Scene(3.0, WHITE, els + a, make_deco(BLUE, 16)))
    items = [
        (['Contrataste tu', 'plan hace más', 'de 5 años'], 'Las condiciones cambian; tu plan quizás no.'),
        (['Pagas coberturas', 'que ya no usas'], 'Tu vida cambió, tu plan debería acompañarla.'),
        (['Nunca comparaste', 'con otras', 'alternativas'], 'Sin comparar, no sabes si hay algo mejor.'),
    ]
    for i, (ls, sub) in enumerate(items, 1):
        els = [El(circle_num(i, GREEN, INK, 160), X, 400, 0.0, 'pop', 0.5)]
        a, y = lines([wl(l) for l in ls], X, 620, 0.2, size=104)
        s2 = El(text_img([(sub, SOFT, '300')], '300', 58), X, y + 30, 0.2 + len(ls) * 0.22 + 0.2)
        sc.append(Scene(3.3, BLUE, els + a + [s2], make_deco(WHITE)))
    sc.append(end_card('PLAN'))
    return sc

def reel2():
    sc = []
    els = [El(chip_img('ISAPRES SIN LETRA CHICA', GREEN, INK, 40), X, 380, 0.0, 'left')]
    a, _ = lines([wl('3 mitos'), wl('de las isapres'), wl('que te cuestan'), wl(('plata', GREEN))], X, 500, 0.15, size=120)
    sc.append(Scene(3.2, BLUE, els + a, make_deco(WHITE)))
    mitos = [
        (['El plan más caro', 'es el mejor'], ['El mejor es el que', 'calza con cómo', 'usas tu salud']),
        (['Revisar mi plan es', 'un trámite eterno'], ['Con un asesor,', 'son 15 minutos']),
        (['Un asesor me va a', 'obligar a cambiarme'], ['Si tu plan te conviene,', 'te lo digo y', 'te quedas igual']),
    ]
    for i, (m, r) in enumerate(mitos, 1):
        tr = 2.1
        els = [El(chip_img(f'MITO {i}', AMBER, INK, 42), X, 380, 0.0, 'pop', 0.45, dim=(tr, 0.4))]
        ml = []
        y = 490
        for j, l in enumerate(m):
            im = text_img(il(l), '700', 92)
            ml.append(El(im, X, y, 0.2 + j * 0.2, dim=(tr, 0.35)))
            y += im.height + 14
        els += ml
        els.append(El(chip_img('REALIDAD', GREEN, INK, 42), X, y + 60, tr, 'pop', 0.45))
        b, _ = lines([[(l, BLUE)] for l in r], X, y + 170, tr + 0.25, size=96)
        sc.append(Scene(5.0, WHITE, els + b, make_deco(BLUE, 16)))
    sc.append(end_card('PLAN'))
    return sc

def reel3():
    sc = []
    els = [El(chip_img('DUEÑOS DE PYME', GREEN, INK, 40), X, 380, 0.0, 'left')]
    a, _ = lines([wl('¿Tu equipo tiene'), wl('un beneficio'), wl(('de salud?', GREEN))], X, 500, 0.15, size=120)
    sc.append(Scene(3.2, BLUE, els + a, make_deco(WHITE)))
    a, y = lines([il('Cuando compites'), il('por buena gente,')], X, 420, 0.1, size=100)
    b, _ = lines([[('un buen beneficio', BLUE)], [('de salud marca', BLUE)], [('la diferencia', BLUE)]], X, y + 40, 0.9, size=100)
    sc.append(Scene(3.6, WHITE, a + b, make_deco(BLUE, 16)))
    els = [El(chip_img('GRATIS', GREEN, INK, 44), X, 380, 0.0, 'pop', 0.45)]
    a, _ = lines([wl('Te armo una'), wl('comparación de'), wl(('2 o 3 alternativas', GREEN)), wl('para tu equipo')], X, 500, 0.2, size=104)
    sc.append(Scene(3.6, BLUE, els + a, make_deco(WHITE)))
    els = [El(text_img(il('Así funciona:'), '800', 104), X, 420, 0.0)]
    y = 640
    for k, t in enumerate(['Me dices cuántas personas son', 'Te envío un PDF de una página', 'Listo esta semana, sin compromiso']):
        im = chip_img(f'{k+1}  ·  {t}', BLUE, WHITE, 52, '500', 40, 30)
        els.append(El(im, X, y, 0.35 + k * 0.35, 'left'))
        y += im.height + 34
    sc.append(Scene(3.6, WHITE, els, make_deco(BLUE, 16)))
    sc.append(end_card('EQUIPO', [('Comparación ', WHITE, '500'), ('gratis', GREEN, '800'), (' para tu equipo', WHITE, '500')], 'Lista esta semana · sin compromiso'))
    return sc

REELS = {'reel1_senales': reel1, 'reel2_mitos': reel2, 'reel3_pymes': reel3}

if __name__ == '__main__':
    mode = sys.argv[1]
    import os
    os.makedirs('stills', exist_ok=True)
    for name, fn in REELS.items():
        scenes = fn()
        if mode == 'stills':
            for i, s in enumerate(scenes):
                s.still(s.dur - 0.05, f'stills/{name}_{i}.png')
        else:
            print(build(name, scenes, 'out'))

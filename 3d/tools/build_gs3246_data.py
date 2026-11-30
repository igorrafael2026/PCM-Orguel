"""Gera 3d/gs3246-parts.json a partir do manual Genie 97384GT já extraído.

Uso: python3 build_gs3246_data.py <p97pt.json> <saida.json>
(p97pt.json vem de parse97384.py + traduz.py)
"""
import json, sys

# seção -> (nome PT, componente 3D, onde fica)
SECTIONS = {
 '119.1': ('Adesivos com texto (América do Norte)', 'decals', 'Nas laterais do chassi, nas bandejas, na escada e nos guarda-corpos. Veja o desenho para a posição exata de cada adesivo.'),
 '120.1': ('Adesivos com símbolos (Ásia e América do Sul)', 'decals', 'Nas laterais do chassi, nas bandejas, na escada e nos guarda-corpos. É o jogo usado nas máquinas do Brasil.'),
 '202.2': ('Direção e rodas dianteiras', 'steer', 'Na frente do chassi (lado oposto à escada): garfos de direção, barra de direção, rodas com motores de tração hidráulicos.'),
 '203.6': ('Eixo traseiro (sem direção)', 'axleR', 'Na traseira do chassi, do lado da escada de acesso: eixo fixo, rodas e freios hidráulicos.'),
 '204.3': ('Controle de solo e sensores no chassi', 'sensors', 'Em cima do chassi, embaixo da tesoura: sensor de inclinação, chaves limite do pothole, alarme e cabo de descida de emergência.'),
 '206.2': ('Proteção contra buracos (pothole)', 'pothole', 'Embaixo do chassi, entre as rodas, dos dois lados. As barras descem quando a plataforma sobe.'),
 '207.4': ('Bandeja de baterias', 'batt', 'Bandeja lateral basculante (lado das baterias). Abre pelo trinco: 4 baterias de 6 V, fusível principal e carregador.'),
 '208.1': ('Carregador de baterias', 'charger', 'Dentro da bandeja de baterias, na ponta da bandeja.'),
 '209.4': ('Bandeja de módulos (unidade de força)', 'module', 'Bandeja lateral basculante do lado oposto às baterias: ECU, relé, controlador do motor, tanque, filtro e motor-bomba.'),
 '210.5': ('Controles de solo e portas laterais', 'gctrl', 'Na lateral do chassi, junto da roda traseira, atrás da porta lateral: chave de ignição, botão de emergência, horímetro, disjuntor e chave alavanca.'),
 '211.18': ('Chicotes e cabos (sem contator)', 'wiring', 'Percorrem o chassi entre as bandejas, o controle de solo e a ponte de cabos da tesoura até a plataforma.'),
 '211.37': ('Chicotes e cabos (com contator)', 'wiring', 'Percorrem o chassi entre as bandejas, o controle de solo e a ponte de cabos da tesoura até a plataforma.'),
 '214.2': ('Acumulador do manifold de funções', 'manifold', 'Junto ao manifold de funções, no centro do chassi.'),
 '301.6': ('Instalação da tesoura', 'scissor', 'Fixação da tesoura no chassi e na plataforma: suportes, deslizadores e patins.'),
 '306.2': ('Tesoura GS-3246 (braços e pinos)', 'scissor', 'Entre o chassi e a plataforma: 5 níveis de braços internos e externos, pinos, buchas e pontes de cabos.'),
 '403.5': ('Plataforma GS-3246', 'deck', 'Em cima da tesoura: deck principal, deck de extensão, guarda-corpos, portão de entrada e escada.'),
 '405.1': ('Energia para a plataforma (tomada)', 'outlet', 'Tomada na plataforma, perto da caixa de controle, com cabo que desce pela tesoura.'),
 '406.1': ('Caixa de controle da plataforma (Gen 5)', 'pctrl', 'Pendurada no guarda-corpo da plataforma. Dentro: placa de circuito, alarme, botão de emergência e joystick.'),
 '407.1': ('Joystick', 'pctrl', 'Na caixa de controle da plataforma: manopla, gatilho de habilitação, chave de direção (polegar) e conector.'),
 '501.3': ('Componentes hidráulicos (visão geral)', 'hyd', 'Visão geral: cilindros de elevação, pressostato, manifold de liberação do freio, freios e filtro.'),
 '503.1': ('Manifold de funções', 'manifold', 'No chassi, atrás da porta do manifold: válvulas solenoides de direção, tração e elevação, válvulas de alívio e niple de diagnóstico.'),
 '504.1': ('Manifold da bomba manual de liberação do freio', 'manifold', 'No chassi, perto do manifold de funções: bomba manual para liberar os freios (reboque).'),
 '505.1': ('Unidade de força hidráulica (motor e bomba)', 'hpu', 'Na bandeja de módulos: motor elétrico 24 V com bomba de engrenagem acoplada.'),
 '506.12': ('Cilindros de elevação GS-3246', 'cyl', 'Dentro da tesoura: cilindro inferior (níveis 1–2) e cilindro superior (níveis 3–4), com válvula de descida e bobina.'),
 '508.3': ('Mangueiras e conexões hidráulicas', 'hyd', 'Da bomba ao manifold, do manifold aos motores de tração, cilindro de direção, freios e cilindros de elevação.'),
 '601.2': ('Alarme, buzina e giroflex', 'beacon', 'Giroflex e alarme no chassi; buzina embaixo do chassi.'),
 '602.5': ('Linha de ar até a plataforma (opcional)', 'deck', 'Mangueira de ar que sobe pela tesoura até um engate rápido na plataforma.'),
 '603.5': ('Farol de trabalho (opcional)', 'deck', 'Farol fixado no guarda-corpo da plataforma, com cabo espiral.'),
 '605.1': ('Inversor de tensão (opcional)', 'outlet', 'Inversor 24 V DC → 110/230 V AC no chassi, alimentando a tomada da plataforma.'),
 '606.1': ('Porta-tubos (opcional)', 'deck', 'Suportes no guarda-corpo para transportar tubos.'),
 '702.3': ('Sobrecarga da plataforma e chave de limite de elevação', 'overload', 'No cilindro inferior (pressostato) e na tesoura (chave limite de elevação e ponteiro).'),
}

def main(src, dst):
    d = json.load(open(src))
    parts = []
    for o in d:
        if not o['ok']:
            continue
        p = {'s': o['section'], 'i': o['item'], 'pn': o['pn'], 'en': o['desc'].replace('*', '').strip(), 'pt': o['pt'], 'q': o['qty']}
        if o.get('sub'): p['sub'] = 1
        if o.get('note'): p['n'] = o['note']; p['npt'] = o.get('note_pt', '')
        parts.append(p)
    figs = {}
    for o in d:
        figs.setdefault(o['section'], set()).add(o['fig'])
    secs = {s: {'pt': v[0], 'c': v[1], 'onde': v[2], 'fig': sorted(figs.get(s, []))} for s, v in SECTIONS.items()}
    out = {
        'modelo': 'Genie GS-3246',
        'serie': 'GS4608-94179',
        'manual': 'Genie Parts Manual 97384GT Rev J6 (abr/2025) – faixa GS4605-75438 a GS4611A-109999',
        'secoes': secs,
        'pecas': parts,
    }
    json.dump(out, open(dst, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(parts), 'peças', len({p["pn"] for p in parts if p["pn"]}), 'PNs')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

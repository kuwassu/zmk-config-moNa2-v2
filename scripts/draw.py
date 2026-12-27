"""Generate the offline manual and README diagram from the moNa2 keymap."""
from pathlib import Path
from html import escape
import json
import re

root = Path(__file__).resolve().parents[1]
src = (root/'config/mona2.keymap').read_text()
coords = json.loads((root/'config/mona2.json').read_text())['layouts']['default_layout']['layout']
names = 'Windows Mac 接続管理 タブ移動 記号・Win 記号・Mac 数字・Win 数字・Mac Fn・Win Fn・Mac メディア・Win メディア・Mac'.split()
tips = ['Q + W', 'Q + W + E', 'J + K + L + Enter', '左親指 Shift ＋ ボール'] + [s for s in ['Bspc 長押し','Space 長押し','Space 右隣を長押し','Enter 長押し'] for _ in range(2)]
labels = dict(LEFT_SHIFT='Shift', RIGHT_SHIFT='Shift', LEFT_GUI='Win', LGUI='Win', LALT='Alt',
              LEFT_ALT='Alt', LCTRL='Ctrl', RCTRL='R Ctrl', RIGHT_CONTROL='R Ctrl', FSLH='/', SLASH='/',
              PERIOD='.', DOT='.', COMMA=',', MINUS='-', LEFT='←', RIGHT='→', UP='↑', DOWN='↓',
              PRINTSCREEN='PrtSc', C_BRI_UP='明るさ＋', C_BRI_DN='明るさ−', C_MUTE='消音',
              C_VOL_UP='音量＋', C_VOL_DN='音量−', C_PLAY_PAUSE='再生/停止', LANGUAGE_1='かな', LANG2='英数',
              LCLK='左クリック', RCLK='右クリック', MCLK='中クリック', MB4='戻る', MB5='進む',
              **{'LS('+k+')':v for k,v in zip('N1 N2 N3 N4 N5 N6 N7 N8 N9 SEMI SEMICOLON APOS FSLH RIGHT_BRACKET BSLH'.split(),'!"#$%&\'()+ +*?{}'.replace(' ',''))})
labels.update(RIGHT_BRACKET='[', BSLH=']', LBKT='@', SEMI=';', APOS=':', EQUAL='^', INT3='¥')
labels.update({'LS(INT1)':'_', 'LS(EQUAL)':'~'})
mac = {1,5,7,9,11}

def key(code, layer):
    if layer in mac and code in ['LEFT_GUI','LGUI','LEFT_ALT','LALT']:
        return 'Cmd' if 'GUI' in code else 'Option'
    if re.fullmatch('N[0-9]',code):
        return code[1:]
    if code in labels:
        return labels[code]
    if '(' in code:
        mod, base = code[:-1].split('(',1)
        return dict(RC='RC',LC='Ctrl',LS='S',LG='Cmd' if layer in mac else 'Win',LA='Opt' if layer in mac else 'Alt')[mod]+'+'+key(base,layer)
    return code.title() if len(code)>1 else code

def decode(raw, layer):
    op, *args = raw.split()
    if op in ['lt','space_lt','mt','z_mt','slash_mt']:
        hold = 'L'+args[0] if op.endswith('lt') else key(args[0],layer)
        return {'t':key(args[1],layer),'h':hold}
    if op in ('kp','mkp'):
        return key(args[0],layer)
    if op == 'thumb_shift':
        return {'t':'Shift','h':'L3'}
    if op == 'bt':
        if args[0]=='BT_DISC':
            return '切断 '+args[1]
        return {'BT_CLR':'現在の登録を削除','BT_CLR_ALL':'全登録を削除'}[args[0]]
    if op == 'rmacro':
        idx = int(args[0])-1
        return 'Studio' if idx<0 else ('Win ' if idx%2==0 else 'Mac ')+str(idx)
    if op == 'tog':
        return '戻る' if layer==2 else '接続管理'
    if op == 'scroll_mode':
        return ['自由','縦','横'][int(args[0])]
    return {'trans':'▽','none':'—','to':'配列 L'+args[0] if args else ''}[op]

layers = {}
cards = []
for num, body in re.findall(r'L(\d+)_\w+\s*\{\s*bindings\s*=\s*<([^>]+)>',src):
    i = int(num)
    assert i == len(cards)
    keys = body.split('&')[1:]
    assert len(keys)==len(coords)==42
    layer = [decode(k,i) for k in keys]
    layers['L'+num+' '+names[i]] = layer
    color = '#08695e' if i in mac else '#3056a0'
    card = [f'<rect width="1080" height="346" rx="18" fill="#f1f5f8"/>']
    def label(x,y,s,size,fill,anchor='middle'):
        card.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}">{escape(s)}</text>')
    label(25,40,f'L{num}   /   {names[i]}',24,color,'start')
    label(1054,39,tips[i],19,'#34475a','end')
    for j,(k,pos) in enumerate(zip(layer,coords)):
        x,y = 21+80*pos['x'], 60+64*(pos['y']-1)
        hold = isinstance(k,dict)
        tap = k['t'] if hold else k
        bg,fg = ('#e2eaf1','#667787') if tap in ['▽','—'] else (color,'white') if hold or (i==2 and j==36) else ('white','#162b43')
        card.append(f'<g><title>{escape("&"+keys[j].strip())}</title><rect x="{x}" y="{y}" width="75" height="58" rx="9" fill="{bg}" stroke="#d6dfe7"/>')
        label(x+37,y+(24 if hold else 36),tap,min(19, int(106/max(1,len(tap))),15 if not tap.isascii() and len(tap)>3 else 19),fg)
        if hold:
            label(x+37,y+45,k['h'],14,fg)
        card.append('</g>')
    label(858,290,'●   TRACKBALL',16,color)
    label(24,331,'上段  タップ     /     下段  長押し      ·      ▽  下の層を使用      ·      —  無効      ·      S  Shift      ·      RC  右Ctrl',14,'#42566c','start')
    cards.append(''.join(card))
assert len(cards)==12
svg = '<svg xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif" font-weight="600" viewBox="0 0 1080 '
out = root/'keymap-drawer'
(out/'mona2.svg').write_text(svg+'4320">'+ '\n'.join(f'<g transform="translate(0 {360*i})">{card}</g>' for i,card in enumerate(cards))+'</svg>\n')
(out/'mona2.yaml').write_text(json.dumps(dict(layout=dict(zmk_keyboard='mona2'),layers=layers),ensure_ascii=False,indent=2)+'\n')
physical = [k['t'] if isinstance(k,dict) else k for k in next(iter(layers.values()))]
physical[32]='／'
physical[33:36]=['左下1','左下2','左下3']
rows = []
for body in re.findall(r'\w+\s*\{([^{}]*key-positions[^{}]*)\}',src):
    def prop(k):
        return re.search(k+r'\s*=\s*<([^>]+)>',body)[1]
    ids = list(map(int,prop('layers').split()))
    combo = ' + '.join(physical[int(n)] for n in prop('key-positions').split())
    result = decode(prop('bindings')[1:],ids[0])
    rows.append('<tr><td>'+' / '.join('L'+str(n) for n in ids)+'</td><td>'+escape(combo)+'</td><td>'+escape(result)+'</td></tr>')
assert len(rows)==35
template = (root/'scripts/manual.html').read_text()
buttons = ''.join(f'<button data-id="{i}">L{i} {name}</button>' for i,name in enumerate(names))
diagrams = '\n'.join(svg+'346">'+card+'</svg>' for card in cards)
(root/'docs/index.html').write_text(template.replace('<!--buttons-->',buttons).replace('<!--cards-->',diagrams).replace('<!--rows-->','\n'.join(rows)))

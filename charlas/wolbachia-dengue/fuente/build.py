"""Ensambla presentacion.html (Wolbachia y dengue) sobre la plantilla presentacion-estilo-manim.

Uso:  python -I fuente/build.py   (desde charlas/wolbachia-dengue)
- Inglés por defecto; botón EN/ES o tecla L para español (se recuerda; también ?lang=es).
- Tema claro (papel) por defecto; botón ☾ o tecla T para oscuro (noche).
- Las imágenes quedan como archivos en img/; el grafo (img/grafo.svg) va incrustado.
- KaTeX 0.16.11 (MIT) se toma de charlas/espacios-moldeados/funcion-discreta.html y se guarda en vendor/.
"""
import os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
REPO = os.path.dirname(os.path.dirname(RAIZ))
TPL = os.path.expanduser('~/.claude/skills/presentacion-estilo-manim/template.html')

L = open(TPL, encoding='utf-8').read().split('\n')
def linea(pat, desde=0):
    for i in range(desde, len(L)):
        if pat in L[i]:
            return i
    raise SystemExit('no encontré: ' + pat)

fin_head = linea('<div id="viewport"><div id="stage">')
ini_cl_css = linea('Láminas de clase (2026-11-09): fondo papel o noche') - 1
fin_cl_css = linea('</style>', ini_cl_css)
ini_bar = linea('<div id="bar">'); fin_bar = linea('</div>', ini_bar + 7)
ini_motor = linea('Motor de beats') - 1; fin_motor = linea('</script>', ini_motor)
ini_m3 = linea('M3: escena 3D en canvas 2D') - 1; fin_m3 = linea('</script>', ini_m3)
ini_cl = linea('Láminas de clase (2026-11-09): tema papel / noche') - 1
fin_cl = linea('ELIMINACI', ini_cl) - 2

TITULO = 'Wolbachia and dengue in Medellín · Semillero de Matemáticas EAFIT'
head = re.sub(r'<title>.*?</title>', '<title>' + TITULO + '</title>', '\n'.join(L[:fin_head]), count=1)
head = head.replace('<html lang="es">', '<html lang="en">')
cl_css = '\n'.join(L[ini_cl_css:fin_cl_css + 1])
bar = '\n'.join(L[ini_bar:fin_bar + 1])
motor = '\n'.join(L[ini_motor:fin_motor + 1])
m3 = '\n'.join(L[ini_m3:fin_m3 + 1])
cl_js = '\n'.join(L[ini_cl:fin_cl])
SECS_EN = "['Context','Problem','Objectives','Method','Results','Closing']"
SECS_ES = "['Contexto','Problema','Objetivos','Método','Resultados','Cierre']"
cl_js = re.sub(r"var SECS=\[[^\]]*\];", "var SECS=document.documentElement.lang==='es'?" + SECS_ES + ":" + SECS_EN + ";", cl_js)
assert 'Cierre' in cl_js and 'requestAnimationFrame(frame);' in cl_js

# botón de idioma en la barra, antes de pantalla completa
bar = bar.replace('<button class="btn" id="full"',
                  '<button class="btn lang" id="lang" title="English / Español (L)">ES</button>\n  <button class="btn" id="full"', 1)
assert 'id="lang"' in bar

# KaTeX: se extrae una vez de otra charla del sitio y queda en vendor/
VK = os.path.join(RAIZ, 'vendor')
if not (os.path.exists(os.path.join(VK, 'katex.css')) and os.path.exists(os.path.join(VK, 'katex.js'))):
    src = open(os.path.join(REPO, 'charlas', 'espacios-moldeados', 'funcion-discreta.html'), encoding='utf-8').read()
    m_css = re.search(r'<!-- KaTeX 0\.16\.11[^>]*-->\s*<style>(.*?)</style>', src, re.S)
    m_js = re.search(r'</style>\s*<script>(!function\(e,t\)\{"object"==typeof exports.*?)</script>', src[m_css.end() - 8:], re.S)
    assert m_css and m_js and 'katex' in m_js.group(1)
    os.makedirs(VK, exist_ok=True)
    open(os.path.join(VK, 'katex.css'), 'w', encoding='utf-8').write('/* KaTeX 0.16.11 (MIT) */\n' + m_css.group(1))
    open(os.path.join(VK, 'katex.js'), 'w', encoding='utf-8').write('/* KaTeX 0.16.11 (MIT) */\n' + m_js.group(1))

css = open(os.path.join(AQUI, 'deck.css'), encoding='utf-8').read()
laminas = open(os.path.join(AQUI, 'laminas.html'), encoding='utf-8').read()
def svg(m):
    s = open(os.path.join(RAIZ, 'img', m.group(1)), encoding='utf-8').read()
    return s[s.index('<svg'):].strip()
laminas = re.sub(r'@SVG:([\w.-]+)', svg, laminas)
for img in re.findall(r'src="(img/[^"]+)"', laminas):
    assert os.path.exists(os.path.join(RAIZ, img)), 'falta ' + img

# Antes del motor: idioma (borra el que no se muestra), etiquetas y fórmulas.
PRE = r'''<script>
/* ===== Idioma y fórmulas (antes del motor, que parte el texto en unidades animables) ===== */
(function(){
  var lang='en';
  try{ lang=localStorage.getItem('wb-lang')||'en'; }catch(e){}
  var q=/[?&]lang=(en|es)/.exec(location.search); if(q) lang=q[1];
  document.documentElement.lang=lang;
  document.querySelectorAll('[data-l]').forEach(function(n){ if(n.getAttribute('data-l')!==lang) n.remove(); });
  if(lang==='es'){
    document.title='Wolbachia y dengue en Medellín · Semillero de Matemáticas EAFIT';
    document.querySelectorAll('[data-label-es]').forEach(function(s){ s.setAttribute('data-label',s.getAttribute('data-label-es')); });
  }
  window.WB_LANG=lang;
})();
</script>'''

POST = r'''<script>
/* ===== Fórmulas KaTeX (después del motor, así no las parte en letras) ===== */
(function(){
  var M={'\\Fe':'\\text{♀}','\\Fx':'\\cancel{\\text{♀}}','\\Ma':'\\text{♂}'};
  document.querySelectorAll('.tex').forEach(function(d){
    var b=document.createElement('span'); b.className='kx';
    try{ katex.render(d.getAttribute('data-tex'),b,{displayMode:true,throwOnError:false,strict:false,macros:M}); }
    catch(e){ b.textContent=d.getAttribute('data-tex'); }
    d.appendChild(b);
  });
})();
/* ===== Ver figura en pantalla completa: botón discreto en cada figura ===== */
(function(){
  var es=window.WB_LANG==='es';
  var ov=document.createElement('div'); ov.id='zoom-ov';
  ov.innerHTML='<button class="zx" title="'+(es?'Cerrar (Esc)':'Close (Esc)')+'">×</button><div class="zc"></div>';
  document.body.appendChild(ov);
  var zc=ov.querySelector('.zc');
  function abrir(fig){
    zc.innerHTML='';
    var c=fig.tagName==='IMG'?fig.cloneNode(false):(fig.querySelector('img')||fig).cloneNode(true);
    c.removeAttribute('style'); c.classList.remove('el','m-fade','keep','on');
    zc.appendChild(c); ov.classList.add('on');
  }
  function cerrar(){ ov.classList.remove('on'); zc.innerHTML=''; }
  ov.addEventListener('click',function(e){ e.stopPropagation(); if(e.target===ov||e.target.classList.contains('zx')||e.target===zc) cerrar(); });
  window.addEventListener('keydown',function(e){
    if(!ov.classList.contains('on')) return;
    e.stopImmediatePropagation(); e.stopPropagation(); e.preventDefault();
    if(e.key==='Escape') cerrar();
  },true);
  var figs=document.querySelectorAll('#stage img.fig, #stage .fig.grafo, #stage svg.fig');
  figs.forEach(function(fig){
    var w=document.createElement('span'); w.className='zoom-w';
    fig.parentNode.insertBefore(w,fig); w.appendChild(fig);
    var b=document.createElement('button'); b.className='zoom-b';
    b.title=es?'Ver en pantalla completa':'View full screen';
    b.innerHTML='<svg viewBox="0 0 24 24" width="16" height="16"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    w.appendChild(b);
    function ubicar(){ b.style.left=(fig.offsetLeft+fig.offsetWidth-38)+'px'; b.style.top=(fig.offsetTop+8)+'px'; }
    w.addEventListener('mouseenter',ubicar); ubicar(); setTimeout(ubicar,400);
    window.addEventListener('resize',ubicar);
    document.addEventListener('wb-beat',ubicar);
    b.addEventListener('click',function(e){ e.stopPropagation(); e.preventDefault(); abrir(fig); });
    b.addEventListener('keydown',function(e){ e.stopPropagation(); });
  });
  window.addEventListener('hashchange',function(){ setTimeout(function(){ document.querySelectorAll('.zoom-w').forEach(function(w){ var f=w.firstChild,b=w.querySelector('.zoom-b'); b.style.left=(f.offsetLeft+f.offsetWidth-38)+'px'; b.style.top=(f.offsetTop+8)+'px'; }); },60); });
})();
/* ===== Botón de idioma: guarda la elección y recarga en la misma lámina ===== */
(function(){
  var b=document.getElementById('lang'); if(!b) return;
  b.textContent=window.WB_LANG==='es'?'EN':'ES';
  b.title=window.WB_LANG==='es'?'Switch to English (L)':'Cambiar a español (L)';
  function cambiar(){
    var nuevo=window.WB_LANG==='es'?'en':'es';
    try{ localStorage.setItem('wb-lang',nuevo); }catch(e){}
    if(/[?&]lang=/.test(location.search)){
      location.replace(location.pathname+location.search.replace(/([?&])lang=(en|es)&?/,'$1').replace(/[?&]$/,'')+location.hash);
    } else location.reload();
  }
  b.addEventListener('click',function(e){ e.stopPropagation(); cambiar(); });
  document.addEventListener('keydown',function(e){ if(/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return; if(e.key==='l'||e.key==='L') cambiar(); });
})();
</script>'''

VOLVER = ('<a id="volver" href="../../index.html#presentaciones" title="Semillero de Matemáticas">'
          '← <span data-l="en">Back to the Semillero</span><span data-l="es">Volver al Semillero</span></a>')

out = '\n'.join([
    head.replace('</style>\n</head>', cl_css.replace('<style>', '').replace('</style>', '') + '\n' + css
                 + '\n</style>\n<link rel="stylesheet" href="vendor/katex.css">\n<script src="vendor/katex.js"></script>\n</head>', 1),
    VOLVER,
    '<div id="viewport"><div id="stage">', laminas, '</div></div>',
    PRE, bar, motor, m3, cl_js, '})();', '</script>', POST, '</body>', '</html>',
])
dst = os.path.join(RAIZ, 'presentacion.html')
open(dst, 'w', encoding='utf-8').write(out)
print('ok', dst, round(len(out) / 1024), 'KB')

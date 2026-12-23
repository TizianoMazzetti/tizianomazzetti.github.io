// Particelle di sfondo e cervello, in WebGL senza librerie.
(function () {
  var fermo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var radice = document.documentElement;

  function nuvola(canvas, dati, opz) {
    var gl = canvas.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true });
    if (!gl) return;
    function shader(tipo, src) { var s = gl.createShader(tipo); gl.shaderSource(s, src); gl.compileShader(s); return s; }
    var p = gl.createProgram();
    gl.attachShader(p, shader(gl.VERTEX_SHADER,
      'attribute vec4 a;uniform vec2 rot;uniform vec2 scala;uniform float dist;uniform float punto;varying float tipo;varying float luce;' +
      'void main(){float c=cos(rot.x),s=sin(rot.x);vec3 v=vec3(a.x*c+a.z*s,a.y,a.z*c-a.x*s);' +
      'c=cos(rot.y);s=sin(rot.y);v=vec3(v.x,v.y*c-v.z*s,v.y*s+v.z*c);float z=dist-v.z;' +
      'gl_Position=z<0.1?vec4(2.,2.,2.,1.):vec4(v.xy*scala/z,0.,1.);gl_PointSize=clamp(punto/z,1.,9.);tipo=a.w;luce=clamp(1.25-(z-dist+1.)*.42,.3,1.);}'));
    gl.attachShader(p, shader(gl.FRAGMENT_SHADER,
      'precision mediump float;uniform vec3 uno;uniform vec3 due;uniform float opaco;uniform float somma;varying float tipo;varying float luce;' +
      'void main(){float d=length(gl_PointCoord-.5);float k=smoothstep(.5,.2,d)*luce*opaco;gl_FragColor=vec4(mix(due,uno,tipo)*k,k*somma);}'));
    gl.linkProgram(p); gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, dati, gl.STATIC_DRAW);
    var a = gl.getAttribLocation(p, 'a');
    gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 4, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    var u = {}; ['rot', 'scala', 'dist', 'punto', 'uno', 'due', 'opaco', 'somma'].forEach(function (n) { u[n] = gl.getUniformLocation(p, n); });

    var w = 0, h = 0, visibile = true, richiesta = 0, dpr = Math.min(devicePixelRatio || 1, 2);
    function misura() {
      w = canvas.clientWidth; h = canvas.clientHeight;
      canvas.width = w * dpr; canvas.height = h * dpr;
      gl.viewport(0, 0, canvas.width, canvas.height);
    }
    function disegna(t) {
      richiesta = 0;
      if (!w || !h) return;
      var chiaro = radice.classList.contains('light'), f = opz.fuoco * Math.min(1, w / h / opz.largo);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform2f(u.rot, opz.giro * t / 1000 + opz.inizio, opz.inclina);
      gl.uniform2f(u.scala, f * h / w, f);
      gl.uniform1f(u.dist, opz.dist);
      gl.uniform1f(u.punto, opz.punto * f * h * dpr);
      gl.uniform3fv(u.uno, chiaro ? [0.03, 0.42, 0.47] : [0.12, 0.88, 0.94]);
      gl.uniform3fv(u.due, chiaro ? [0.62, 0.05, 0.48] : [0.95, 0.2, 0.8]);
      gl.uniform1f(u.opaco, opz.opaco); gl.uniform1f(u.somma, chiaro ? 1 : 0.35);
      gl.drawArrays(gl.POINTS, 0, dati.length / 4);
      if (!fermo && visibile) richiesta = requestAnimationFrame(disegna);
    }
    function chiedi() { if (!richiesta) richiesta = requestAnimationFrame(disegna); }
    new ResizeObserver(function () { misura(); chiedi(); }).observe(canvas);
    new IntersectionObserver(function (v) { visibile = v[0].isIntersecting; if (visibile) chiedi(); }).observe(canvas);
    addEventListener('tema', chiedi);
  }

  var sfondo = document.getElementById('sfondo');
  if (sfondo) {
    var n = innerWidth < 720 ? 350 : 900, s = new Float32Array(n * 4);
    for (var i = 0; i < n; i++) { for (var k = 0; k < 3; k++) s[i * 4 + k] = (Math.random() - 0.5) * 5; s[i * 4 + 3] = 1; }
    nuvola(sfondo, s, { fuoco: 1.6, largo: 0.1, dist: 2.2, punto: 0.004, giro: 0.02, inizio: 0, inclina: 0.1, opaco: 0.75 });
  }

  var cervello = document.getElementById('cervello');
  if (cervello) fetch('img/cervello.bin').then(function (r) { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(function (b) {
    var q = new Int16Array(b), d = new Float32Array(q.length);
    for (var i = 0; i < q.length; i++) d[i] = i % 4 === 3 ? q[i] : q[i] / 32000;
    nuvola(cervello, d, { fuoco: 3.1, largo: 1.08, dist: 3.6, punto: 0.0085, giro: 0.25, inizio: 1.5, inclina: 0.12, opaco: 0.9 });
  }).catch(function () {});

  var tema = document.getElementById('tema');
  function segnaTema() {
    var chiaro = radice.classList.contains('light');
    if (tema) tema.setAttribute('aria-pressed', String(chiaro));
    document.querySelector('meta[name=theme-color]').content = chiaro ? '#f4f0e8' : '#0d0c0b';
  }
  segnaTema();
  if (tema) tema.addEventListener('click', function () {
    var chiaro = radice.classList.toggle('light');
    try { localStorage.tema = chiaro ? 'light' : 'dark'; } catch (e) {}
    segnaTema();
    dispatchEvent(new Event('tema'));
  });

  document.querySelectorAll('[data-lingua]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('[data-lingua]').forEach(function (x) {
        x.setAttribute('aria-pressed', String(x === b));
        document.getElementById('arena-' + x.dataset.lingua).hidden = x !== b;
      });
    });
  });

  var copia = document.getElementById('copia');
  if (copia) copia.addEventListener('click', function () {
    var prima = 'Copia l’indirizzo', aiuto = 'Tieni premuto l’indirizzo per copiarlo';
    function dopo(t) { copia.textContent = t; setTimeout(function () { copia.textContent = prima; }, 1800); }
    if (!navigator.clipboard) return dopo(aiuto);
    navigator.clipboard.writeText('tizianomazzetti@gmail.com').then(function () { dopo('Copiato'); }, function () { dopo(aiuto); });
  });
})();

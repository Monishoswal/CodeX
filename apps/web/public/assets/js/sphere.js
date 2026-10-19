/* =========================================================
   ai common — sphere（呼吸する球体：ブラウンゴールド）
   WebGL1 / 依存ライブラリなし
   - ファーストビューからスクロールすると、球体にパララックス（本文よりゆっくり上へ）
   - カーソル（タッチ）が光源になる
   - 画面外・タブ非表示のときは描画を止める
   - prefers-reduced-motion では静止画1枚
   ========================================================= */
(() => {
  const canvas = document.getElementById('sphere');
  if (!canvas) return;
  const doc = document.documentElement;
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance' });
  if (!gl) { doc.classList.add('no-webgl'); canvas.style.display = 'none'; return; }

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hero = canvas.closest('.hero') || document.querySelector('.hero');

  const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  const FS = `
precision highp float;
uniform vec2 r; uniform float t; uniform vec2 m;
uniform vec4 s;   // x,y: 中心（-1〜1）, z: 大きさ, w: ファーストビュー度（1=ヒーロー）
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}

// palette（Website 01 のクリーム／ブラウン系から）
const vec3 BROWN  = vec3(.231,.141,.086);   // #3b2416
const vec3 COPPER = vec3(.557,.353,.212);   // #8e5a36
const vec3 GOLD   = vec3(.886,.773,.557);   // #e2c58e
const vec3 CHAMP  = vec3(.922,.851,.722);   // #ebd9b8
const vec3 CREAM  = vec3(.949,.918,.875);   // #f2eadf
const vec3 SITE   = vec3(.039,.039,.035);   // #0a0a09（ページの背景色）
const vec3 HERO   = vec3(.016,.014,.012);

float sd(vec3 p){
  float T=t*.55;
  float R=.62*(1.+.018*sin(t*.9));               // 呼吸
  float d=length(p)-R;
  d+=.03*sin(3.1*p.x+T)*sin(3.3*p.y+T*1.3)*sin(2.9*p.z+T*.7);
  d+=.012*sin(7.*p.y-T*1.7+p.x*3.);
  return d;
}
vec3 nor(vec3 p){vec2 e=vec2(.001,0);return normalize(vec3(sd(p+e.xyy)-sd(p-e.xyy),sd(p+e.yxy)-sd(p-e.yxy),sd(p+e.yyx)-sd(p-e.yyx)));}

vec3 env(vec3 R){
  float y=R.y*.5+.5;
  vec3 c=mix(vec3(.03,.02,.012),BROWN*1.3,smoothstep(.15,.95,y));
  c+=CHAMP*smoothstep(.965,.995,sin(R.y*3.1+R.x*.9+t*.12)*.5+.5)*.55;      // 反射の帯（ソフトボックス）
  c+=GOLD*pow(max(dot(R,normalize(vec3(-.55,.75,.45))),0.),18.)*.9;
  return c;
}

vec3 render(vec2 frag, out float edge){
  edge=0.;
  float base=min(r.x*(r.x<r.y?.8:1.),r.y*1.05);
  vec2 cen=.5*r+vec2(s.x,-s.y)*.5*r;               // 球の中心（px）
  vec2 p=(frag-cen)/(base*s.z);
  p.y-=.02;
  vec3 ro=vec3(0,0,3.2),rd=normalize(vec3(p,-1.6));

  // 背景：ヒーローでは暗いグラデーション、それ以外はページの背景色
  vec2 q=frag/r;
  float glow=smoothstep(.95,.0,length((frag-cen)/min(r.x,r.y)*.9/max(s.z,.25)));   // 縦長画面でも短辺基準（茶色が広がりすぎない）
  vec3 bg=mix(SITE,HERO,s.w)+BROWN*glow*mix(.14,.35,s.w);
  bg+=(h(frag+fract(t*7.))-.5)*mix(.016,.028,s.w);

  vec3 col=bg;
  // 外接球で早期判定（当たらない画素は計算しない）
  float b=dot(ro,rd),c=dot(ro,ro)-.72*.72;
  if(b*b-c>0.){
    float d0=max(0.,-b-sqrt(b*b-c));bool hit=false;float nearest=1.;
    for(int i=0;i<96;i++){vec3 x=ro+rd*d0;float d=sd(x);nearest=min(nearest,d);if(d<.00015){hit=true;break;}d0+=d*.9;if(d0>6.)break;}
    edge=1.-step(.004,nearest);
    if(hit){
      vec3 x=ro+rd*d0; vec3 N=nor(x);edge=1.-step(.22,abs(dot(N,-rd)));
      vec3 L=normalize(vec3((m.x-.5)*5.-1.2,(m.y-.5)*5.+1.6,2.2));
      float fr=pow(1.-max(dot(N,-rd),0.),2.6);
      vec3 R=reflect(rd,N);
      float dif=max(dot(N,L),0.);
      float spec=pow(max(dot(reflect(-L,N),-rd),0.),70.);
      vec3 tint=mix(COPPER*.9,GOLD,clamp(fr*1.2+dif*.35,0.,1.));   // 金属の色味
      vec3 sc=BROWN*.18*(.3+dif)+env(R)*tint*1.25+GOLD*fr*.35+CREAM*spec*mix(.35,.85,s.w);
      col=sc*.92*mix(.55,1.,s.w);                                   // 本文の後ろでは控えめに
    }
  }
  // ほんのりビネット（ヒーローのみ）
  col*=mix(1.,mix(.82,1.,smoothstep(1.2,.3,length(q-.5)*1.4)),s.w);
  return col;
}
void main(){
  float edge;vec3 col=render(gl_FragCoord.xy,edge);
  if(edge>.5){
    float unused;
    col=(render(gl_FragCoord.xy+vec2(-.25,-.25),unused)+render(gl_FragCoord.xy+vec2(.25,-.25),unused)+render(gl_FragCoord.xy+vec2(-.25,.25),unused)+render(gl_FragCoord.xy+vec2(.25,.25),unused))*.25;
  }
  gl_FragColor=vec4(col,1.);
}`;

  function sh(type, src) { const o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(o)); } return o; }
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS));
  gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { doc.classList.add('no-webgl'); canvas.style.display = 'none'; return; }
  gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const a = gl.getAttribLocation(prog, 'a');
  gl.enableVertexAttribArray(a);
  gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  const uR = gl.getUniformLocation(prog, 'r'), uT = gl.getUniformLocation(prog, 't'), uM = gl.getUniformLocation(prog, 'm'), uS = gl.getUniformLocation(prog, 's');

  const ease = x => x * x * (3 - 2 * x);
  const PARALLAX = .45;                                      // 本文に対して球体が動く速さ（0=固定、1=本文と同じ）
  const target = { x: .5, y: .55 }, cur = { x: .5, y: .55 };
  const P = { x: 0, y: 0, z: 1, w: 1 };
  let running = false, raf = 0, last = performance.now(), time = 8;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const mobile = rect.width < 800;
    let scale = Math.min((window.devicePixelRatio || 1) * (window.visualViewport?.scale || 1), 3);
    const MAX_PX = 8e6;                                   // 大画面でも描画ピクセル数に上限
    const px = rect.width * rect.height * scale * scale;
    if (px > MAX_PX) scale *= Math.sqrt(MAX_PX / px);
    canvas.width = Math.max(1, Math.round(rect.width * scale));
    canvas.height = Math.max(1, Math.round(rect.height * scale));
    gl.viewport(0, 0, canvas.width, canvas.height);
    if (!running) draw(true);
  }
  function draw(snap) {
    cur.x += (target.x - cur.x) * .045; cur.y += (target.y - cur.y) * .045;
    if (!reduce) {
      // スクロールで少しだけ暗く・奥へ（位置はCSSのパララックスで動かす）
      const w0 = 1 - Math.min(1, Math.max(0, window.scrollY / (window.innerHeight * .9)));
      const k = snap ? 1 : .12;
      P.w += (ease(w0) - P.w) * k;
    }
    gl.uniform2f(uR, canvas.width, canvas.height);
    gl.uniform1f(uT, time);
    gl.uniform2f(uM, cur.x, cur.y);
    gl.uniform4f(uS, P.x, P.y, P.z, P.w);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function loop(now) {
    if (!running) return;
    time += Math.min(50, now - last) / 1000; last = now;
    draw(false);
    raf = requestAnimationFrame(loop);
  }
  let visible = true;
  function start() { if (reduce || running || !visible || document.hidden) return; running = true; last = performance.now(); raf = requestAnimationFrame(loop); }
  function stop() { running = false; cancelAnimationFrame(raf); }

  const pt = e => { target.x = e.clientX / window.innerWidth; target.y = 1 - e.clientY / window.innerHeight; };
  window.addEventListener('pointermove', pt, { passive: true });
  window.addEventListener('pointerdown', pt, { passive: true });
  document.addEventListener('pointerleave', () => { target.x = .5; target.y = .55; });

  /* ---- パララックス ---- */
  let ticking = false;
  const para = () => {
    ticking = false;
    const y = Math.max(0, window.scrollY);
    if (hero && y > hero.offsetHeight * 1.2) return;
    canvas.style.transform = `translate3d(0,${(y * PARALLAX).toFixed(1)}px,0)`;
  };
  if (!reduce) window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(para); } }, { passive: true });

  new ResizeObserver(resize).observe(canvas);
  window.addEventListener("resize", resize, {passive:true});
  window.visualViewport?.addEventListener("resize", resize, {passive:true});
  if (hero) new IntersectionObserver(([en]) => { visible = en.isIntersecting; visible ? start() : stop(); }, { threshold: 0 }).observe(hero);
  document.addEventListener('visibilitychange', () => { document.hidden ? stop() : start(); });

  resize();
  para();
  draw(true);
  start();
})();

'use strict';
const get = id => document.getElementById(id);
const loop = get('loop'), toggle = get('toggle'), both = get('both'), film = get('tutorial');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
let allowLoop = !reduced;
function paintToggle() {
  const paused = loop.paused;
  toggle.querySelector('use').setAttribute('href', paused ? '#play' : '#pause');
  toggle.setAttribute('aria-label', paused ? '播放动画' : '暂停动画');
}
function play(v) { v.play().catch(() => paintToggle()); }
loop.addEventListener('play', paintToggle);
loop.addEventListener('pause', paintToggle);
if (reduced) { loop.autoplay = false; loop.pause(); }
toggle.onclick = () => {
  allowLoop = loop.paused;
  if (allowLoop) play(loop); else loop.pause();
};
paintToggle();
let follow = !reduced;
const observer = new IntersectionObserver(entries => {
  for (const e of entries) {
    if (!e.isIntersecting) e.target.pause();
    else if (e.target === loop ? allowLoop : follow) play(e.target);
  }
}, {threshold: 0.05});
observer.observe(loop);
observer.observe(both);
both.addEventListener('play', () => {follow = true;});
get('freeze').onclick = () => {
  follow = false;
  both.pause(); both.currentTime = 45 / 30;
};
document.querySelector('.start').onclick = () => play(film);
const chapters = [...document.querySelectorAll('button[data-seek]')];
for (const b of chapters) b.onclick = () => {
  film.currentTime = Number(b.dataset.seek);
  play(film);
  if (matchMedia('(max-width:760px)').matches) film.scrollIntoView({block:'center'});
};
function highlight() {
  let chosen = chapters[0];
  for (const b of chapters) if (film.currentTime >= Number(b.dataset.seek)) chosen = b;
  for (const b of chapters) {
    b.classList.toggle('active', b === chosen);
    if (b === chosen) b.setAttribute('aria-current','step'); else b.removeAttribute('aria-current');
  }
}
film.addEventListener('timeupdate',highlight);
highlight();
const prompts = [
  "Based on the reference image, generate a strictly pixel-aligned grayscale monocular depth map. Preserve the exact framing, aspect ratio, silhouettes, and object proportions. White represents the closest foreground, gray represents intermediate depth, and black represents the farthest background. Keep the playing card and hand in front of the character, with the diamond-patterned background behind her. Use smooth geometric depth gradients. No ink outlines, original colors, lighting, or cast shadows.",
  "Based on the reference image, generate a strictly pixel-aligned front-view RGB normal map. Preserve every silhouette, facial feature, hair strand, garment fold, and decorative element. Encode surface normals with positive X pointing right, positive Y pointing up, and positive Z pointing toward the viewer. Flat front-facing surfaces must be RGB (128, 128, 255). Create smooth, believable surface curvature. No original colors, ink outlines, ambient occlusion, lighting, or cast shadows.",
  "Based on the reference image, generate a strictly pixel-aligned grayscale PBR roughness map. Preserve the original composition, proportions, and material boundaries. Black represents a perfectly smooth glossy surface, while white represents a fully rough matte surface. Use dark gray for gemstones, eyes, and polished gold, medium gray for silky hair and gloves, lighter gray for skin, and near-white for matte fabric and paper. No baked lighting, reflections, shadows, or original colors."
];
const layers = [
  ['original','原画 · 152729589','849 × 1200','以 sRGB 读取，保留签名、画面色彩与线条。三次生成都引用这张图，先检查菱格边框、人物眼睛与手牌的位置。'],
  ['depth','深度贴图','3392 × 4794','白近黑远。将灰度换算成顶点的高度，让人物和手牌从菱格背景中浮出来。'],
  ['normal','法线贴图','3392 × 4794','以非彩色读取，使用物体空间。红色通道向右，绿色向上，蓝色朝向镜头。强度设为 0.93，观察发丝随光线明暗交替。'],
  ['roughness','粗糙度贴图','2544 × 3184','暗部反光集中，亮部反光分散。原图右侧留白较多，单独校准横向采样范围，再用 1.30 的灰度指数调节高光。']
];
const tabs = [...document.querySelectorAll('[data-layer]')];
let timer;
function change(i) {
  const [slug,label,size,note] = layers[i];
  const uri = slug === 'original' ? 'original/152729589.jpg' : 'maps/'+slug+'.jpg';
  get('artwork').src = 'images/'+slug+'.jpg';
  get('artwork').alt = label;
  get('label').textContent = label;
  get('dims').textContent = size;
  get('note').textContent = note;
  get('source').href = 'https://github.com/ling99LL/hearts-and-moons-blender/blob/main/assets/'+uri;
  get('promptbox').hidden = !i;
  get('prompt').textContent = prompts[i-1] || '';
  clearTimeout(timer);
  get('copyBtn').querySelector('span').textContent = '复制提示词';
  tabs.forEach((b,n) => b.setAttribute('aria-pressed',String(n === i)));
}
tabs.forEach((b,i) => b.onclick = () => change(i));
const cp = get('copyBtn');
cp.onclick = async () => {
  let ok = false;
  try { await navigator.clipboard.writeText(get('prompt').textContent); ok = true; }
  catch {
    const range = document.createRange();
    range.selectNodeContents(get('prompt'));
    const sel = getSelection();
    sel.removeAllRanges();sel.addRange(range);
    try { ok = document.execCommand('copy'); } catch {}
    if (ok) sel.removeAllRanges();
  }
  const label = cp.querySelector('span');
  label.textContent = ok ? '已复制' : '请复制选中文字';
  clearTimeout(timer);
  timer = setTimeout(() => label.textContent = '复制提示词', 2100);
};

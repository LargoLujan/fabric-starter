// Night scene of manuellujanvilchez.onrender.com: data runs through the pipes, the windows and the stars flicker.
// The pixels that move are in scene-data.js.
(function () {
  const here = document.currentScript.src;
  const canvas = document.getElementById("scene");
  const D = window.SCENE_DATA;
  if (!canvas || !D) return;
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const back = new Image();
  let visible = true;
  let last = 0;

  const pipes = [];
  for (let i = 0; i < D.pipes.length; i += 2) pipes.push([D.pipes[i], D.pipes[i + 1]]);
  const lights = [];
  for (let i = 0; i < D.windows.length; i += 2) lights.push([D.windows[i], D.windows[i + 1]]);
  const stars = [];
  for (let i = 0; i < D.stars.length; i += 2) stars.push([D.stars[i], D.stars[i + 1], Math.random() * 6.28]);
  // Windows flicker by groups: one house, several windows close together
  const house = lights.map(([x, y]) => Math.floor(x / 14) * 7 + Math.floor(y / 20));

  function paint(t) {
    ctx.drawImage(back, 0, 0);
    if (calm.matches) return;
    const s = t / 1000;
    // Stars
    for (const [x, y, f] of stars) {
      const a = 0.25 + 0.75 * Math.max(0, Math.sin(s * 1.7 + f));
      ctx.fillStyle = `rgba(235,245,255,${a.toFixed(2)})`;
      ctx.fillRect(x, y, 1, 1);
    }
    // Data: three waves from left to right
    for (const [x, y] of pipes) {
      const mirror = y > 165;
      let glow = 0;
      for (let k = 0; k < 3; k++) {
        const pos = ((s * 55 + k * 160) % 520) - 20;
        const d = Math.abs(x - pos);
        if (d < 9) glow = Math.max(glow, 1 - d / 9);
      }
      if (glow > 0.05) {
        ctx.fillStyle = `rgba(190,255,230,${(glow * (mirror ? 0.35 : 0.9)).toFixed(2)})`;
        ctx.fillRect(x, y, 1, 1);
      }
    }
    // Now and then, one house goes dim
    const off = Math.floor(s / 3.2) % 11;
    for (let i = 0; i < lights.length; i++) {
      if (house[i] % 11 === off) {
        ctx.fillStyle = "rgba(20,24,40,0.35)";
        ctx.fillRect(lights[i][0], lights[i][1], 1, 1);
      }
    }
  }

  function loop(t) {
    requestAnimationFrame(loop);
    if (!visible || document.hidden || calm.matches) return;
    if (t - last < 50) return; // 20 frames a second are enough for pixel art
    last = t;
    paint(t);
  }

  back.onload = () => {
    paint(0);
    requestAnimationFrame(loop);
  };
  back.src = new URL("scene.webp", here);
  calm.addEventListener?.("change", () => paint(performance.now()));
  if ("IntersectionObserver" in window) {
    new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(canvas);
  }
})();

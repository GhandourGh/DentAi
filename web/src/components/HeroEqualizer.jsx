import { useEffect, useRef } from 'react';

const ROWS = 11;

export function HeroEqualizer() {
  const ref = useRef(null);
  useEffect(() => {
    const canvas = ref.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const accent = getComputedStyle(canvas).getPropertyValue('--accent').trim() || '#25D366';
    const palette = Array.from({ length: ROWS }, (_, row) => {
      const strength = Math.min(1, 0.46 + row * 0.09);
      return Array.from({ length: 3 }, (_, channel) => {
        const offset = 1 + channel * 2;
        return Math.round(Number.parseInt(accent.slice(offset, offset + 2), 16) * strength);
      });
    }).map((channels) => `rgb(${channels.join(', ')})`);

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    let columns = [];
    let width = 0;
    let height = 0;
    let visible = false;
    let frame = 0;

    function draw(now) {
      ctx.clearRect(0, 0, width, height);
      if (!columns.length) return;
      const pitch = width / columns.length;
      const block = Math.min(pitch * 0.65, height / 23);
      const step = block * 1.37;
      const baseline = height * 0.68;
      const time = reduced.matches ? 0 : now / 1000;

      for (let i = 0; i < columns.length; i++) {
        const { base, phase, speed, fade } = columns[i];
        const speech = Math.sin(time * speed + phase) * 2.4
          + Math.sin(time * speed * 0.46 + phase * 2) * 1.4
          + Math.sin(time * 2.6 - i * 0.33) * 0.7;
        const level = Math.max(1.2, Math.min(ROWS, base + speech));
        const x = (i + 0.5) * pitch - block / 2;
        for (let row = 0; row < Math.ceil(level); row++) {
          const opacity = fade * Math.min(1, level - row);
          ctx.fillStyle = palette[row];
          ctx.globalAlpha = opacity * 0.12;
          ctx.fillRect(x - 1, baseline - (row + 1) * step - 1, block + 2, block + 2);
          ctx.globalAlpha = opacity;
          ctx.fillRect(x, baseline - (row + 1) * step, block, block);
          const reflectionY = baseline + 2 + row * step;
          const reflectionFade = Math.max(0, (height - reflectionY - block) / (height - baseline));
          ctx.globalAlpha = opacity * 0.31 * reflectionFade ** 2;
          ctx.fillRect(x, reflectionY, block, block);
        }
      }
      ctx.globalAlpha = 1;
    }

    function tick(now) {
      draw(now);
      frame = requestAnimationFrame(tick);
    }

    function updateAnimation() {
      cancelAnimationFrame(frame);
      draw(performance.now());
      if (visible && !document.hidden && !reduced.matches) frame = requestAnimationFrame(tick);
    }

    const resize = new ResizeObserver(([entry]) => {
      ({ width, height } = entry.contentRect);
      const ratio = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      const count = Math.max(28, Math.min(76, Math.round(width / 13)));
      if (columns.length !== count) {
        columns = Array.from({ length: count }, (_, i) => {
          const position = (i + 0.5) / count;
          const edge = Math.min(1, Math.min(position, 1 - position) / 0.13);
          return {
            base: 4 + Math.random() * 4 + Math.sin(i * 0.68) * 0.85,
            phase: Math.random() * Math.PI * 2,
            speed: 1.7 + Math.random() * 3.2,
            fade: edge ** 1.5,
          };
        });
      }
      updateAnimation();
    });
    const intersection = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      updateAnimation();
    });
    resize.observe(canvas);
    intersection.observe(canvas);
    reduced.addEventListener('change', updateAnimation);
    document.addEventListener('visibilitychange', updateAnimation);
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      intersection.disconnect();
      reduced.removeEventListener('change', updateAnimation);
      document.removeEventListener('visibilitychange', updateAnimation);
    };
  }, []);

  return <canvas ref={ref} className="service-equalizer" aria-hidden="true" />;
}

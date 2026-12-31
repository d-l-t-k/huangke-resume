/* =========================================================
   黄科个人简历网站交互脚本
   原生 JavaScript 实现：导航、滚动动画、数据计数、证书筛选、
   证书弹窗、表单校验、主题切换、复制邮箱和粒子背景。
   ========================================================= */

(function () {
  'use strict';

  const $ = (selector, parent = document) => parent.querySelector(selector);
  const $$ = (selector, parent = document) => Array.from(parent.querySelectorAll(selector));

  /* ---------- 主题切换 ---------- */
  const themeToggle = $('#themeToggle');
  const savedTheme = localStorage.getItem('hk-theme');
  if (savedTheme === 'light' || savedTheme === 'dark') {
    document.documentElement.setAttribute('data-theme', savedTheme);
  }

  themeToggle?.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('hk-theme', next);
    showToast(next === 'dark' ? '已切换到深色模式' : '已切换到浅色模式');
  });

  /* ---------- 年份 ---------- */
  const yearEl = $('#year');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ---------- 移动端菜单 ---------- */
  const menuBtn = $('#menuBtn');
  const mobileMenu = $('#mobileMenu');

  function closeMobileMenu() {
    if (!mobileMenu || !menuBtn) return;
    mobileMenu.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('menu-open');
  }

  menuBtn?.addEventListener('click', () => {
    const isOpen = mobileMenu.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', String(isOpen));
    document.body.classList.toggle('menu-open', isOpen);
  });

  $$('.mobile-menu a').forEach((link) => link.addEventListener('click', closeMobileMenu));

  /* ---------- 顶部导航滚动状态与返回顶部 ---------- */
  const header = $('#siteHeader');
  const backTop = $('#backTop');

  function handleScroll() {
    const y = window.scrollY;
    header?.classList.toggle('scrolled', y > 18);
    backTop?.classList.toggle('show', y > 560);
  }

  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();

  backTop?.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  /* ---------- 打印 ---------- */
  function printPage() {
    closeMobileMenu();
    window.print();
  }

  $('#printBtn')?.addEventListener('click', printPage);
  $('#heroPrintBtn')?.addEventListener('click', printPage);

  /* ---------- 滚动显现 ---------- */
  const revealEls = $$('.reveal');
  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('visible'));
  }

  /* ---------- 数字增长 ---------- */
  function animateCounter(el) {
    const target = Number(el.dataset.target || 0);
    const duration = 1100;
    const startTime = performance.now();

    function tick(now) {
      const progress = Math.min((now - startTime) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = String(Math.round(target * eased));
      if (progress < 1) requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
  }

  const counters = $$('.counter');
  if ('IntersectionObserver' in window) {
    const counterObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.6 });

    counters.forEach((el) => counterObserver.observe(el));
  } else {
    counters.forEach((el) => { el.textContent = el.dataset.target; });
  }

  /* ---------- 技能进度条 ---------- */
  const bars = $$('.progress-bar');
  if ('IntersectionObserver' in window) {
    const barObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const bar = entry.target;
          bar.style.width = `${bar.dataset.level || 0}%`;
          observer.unobserve(bar);
        }
      });
    }, { threshold: 0.45 });

    bars.forEach((bar) => barObserver.observe(bar));
  } else {
    bars.forEach((bar) => { bar.style.width = `${bar.dataset.level || 0}%`; });
  }

  /* ---------- 导航当前模块高亮 ---------- */
  const sections = $$('main section[id]');
  const navLinks = $$('.main-nav .nav-link');

  if ('IntersectionObserver' in window) {
    const spyObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const id = entry.target.id;
        navLinks.forEach((link) => {
          link.classList.toggle('active', link.getAttribute('href') === `#${id}`);
        });
      });
    }, { rootMargin: '-42% 0px -52% 0px' });

    sections.forEach((section) => spyObserver.observe(section));
  }

  /* ---------- 首屏打字效果 ---------- */
  const typedEl = $('#typedText');
  const phrases = [
    '数据科学与大数据技术专业学生',
    '数学建模与数据分析实践者',
    '希望用数据解决真实问题',
    '持续学习 Python、SQL 与数据可视化'
  ];

  const isShotMode = new URLSearchParams(window.location.search).get('shot') === '1';
  if (typedEl && !window.matchMedia('(prefers-reduced-motion: reduce)').matches && !isShotMode) {
    let phraseIndex = 0;
    let charIndex = phrases[0].length;
    let deleting = true;

    function typeLoop() {
      const phrase = phrases[phraseIndex];

      if (deleting) {
        charIndex -= 1;
        typedEl.textContent = phrase.slice(0, charIndex);
        if (charIndex <= 0) {
          deleting = false;
          phraseIndex = (phraseIndex + 1) % phrases.length;
        }
      } else {
        charIndex += 1;
        typedEl.textContent = phrases[phraseIndex].slice(0, charIndex);
        if (charIndex >= phrases[phraseIndex].length) {
          deleting = true;
          setTimeout(typeLoop, 1800);
          return;
        }
      }

      setTimeout(typeLoop, deleting ? 42 : 82);
    }

    setTimeout(typeLoop, 1600);
  }

  /* ---------- 证书分类筛选 ---------- */
  const filterBtns = $$('.filter-btn');
  const awardCards = $$('.award-card');

  filterBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      const filter = btn.dataset.filter;
      filterBtns.forEach((b) => b.classList.toggle('active', b === btn));

      awardCards.forEach((card) => {
        const category = card.dataset.category;
        const visible = filter === 'all' || category === filter;
        card.classList.toggle('hidden', !visible);
      });
    });
  });

  /* ---------- 证书大图弹窗 ---------- */
  const modal = $('#awardModal');
  const modalImage = $('#modalImage');
  const modalTitle = $('#modalTitle');
  const modalMeta = $('#modalMeta');
  let lastFocusedCard = null;

  function openModal(card) {
    if (!modal) return;
    lastFocusedCard = document.activeElement;
    modalImage.src = card.dataset.image;
    modalImage.alt = `${card.dataset.title}证书大图`;
    modalTitle.textContent = card.dataset.title;
    modalMeta.textContent = card.dataset.meta;
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    $('.modal-close', modal)?.focus();
  }

  function closeModal() {
    if (!modal) return;
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    if (lastFocusedCard) lastFocusedCard.focus();
  }

  awardCards.forEach((card) => card.addEventListener('click', () => openModal(card)));

  $$('[data-close-modal]').forEach((el) => el.addEventListener('click', closeModal));

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && modal?.classList.contains('open')) closeModal();
  });

  /* ---------- 复制邮箱 ---------- */
  const copyBtn = $('#copyEmail');
  copyBtn?.addEventListener('click', async () => {
    const email = copyBtn.dataset.email;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(email);
      } else {
        const input = document.createElement('input');
        input.value = email;
        document.body.appendChild(input);
        input.select();
        document.execCommand('copy');
        input.remove();
      }
      showToast('邮箱已复制到剪贴板');
    } catch (error) {
      showToast('复制失败，请手动选择邮箱复制');
    }
  });

  /* ---------- 轻提示 ---------- */
  const toast = $('#toast');
  let toastTimer = null;

  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2200);
  }

  /* ---------- 留言表单校验 ---------- */
  const form = $('#contactForm');
  const formStatus = $('#formStatus');

  function setError(fieldName, message) {
    const input = $(`#${fieldName}`);
    const error = $(`[data-error-for="${fieldName}"]`);
    const row = input?.closest('.form-row');
    if (error) error.textContent = message || '';
    row?.classList.toggle('invalid', Boolean(message));
  }

  function validateForm(data) {
    let valid = true;
    const name = data.get('userName').trim();
    const email = data.get('userEmail').trim();
    const subject = data.get('messageSubject').trim();
    const message = data.get('userMessage').trim();
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (name.length < 2) {
      setError('userName', '请输入至少2个字符的姓名');
      valid = false;
    } else {
      setError('userName', '');
    }

    if (!emailPattern.test(email)) {
      setError('userEmail', '请输入正确的邮箱地址');
      valid = false;
    } else {
      setError('userEmail', '');
    }

    if (subject.length < 2) {
      setError('messageSubject', '请输入留言主题');
      valid = false;
    } else {
      setError('messageSubject', '');
    }

    if (message.length < 10) {
      setError('userMessage', '留言内容至少需要10个字符');
      valid = false;
    } else {
      setError('userMessage', '');
    }

    return valid;
  }

  form?.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!form || !formStatus) return;

    const data = new FormData(form);
    formStatus.textContent = '';

    if (!validateForm(data)) {
      formStatus.style.color = 'var(--red)';
      formStatus.textContent = '请检查表单中标红的内容后重新提交。';
      return;
    }

    formStatus.style.color = 'var(--green)';
    formStatus.textContent = '校验通过。当前为静态演示页面，留言未上传服务器，可通过邮箱与我联系。';
    form.reset();
    showToast('表单校验通过');
  });

  /* ---------- 首屏轻量粒子网络 ---------- */
  const canvas = $('#particleCanvas');
  const ctx = canvas?.getContext('2d');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (canvas && ctx && !reduceMotion) {
    let width = 0;
    let height = 0;
    let particles = [];
    let animationId = null;
    const mouse = { x: -999, y: -999 };

    function resizeCanvas() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const count = Math.min(72, Math.floor(width / 18));
      particles = Array.from({ length: count }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - .5) * .35,
        vy: (Math.random() - .5) * .35,
        r: Math.random() * 1.8 + .8
      }));
    }

    function draw() {
      ctx.clearRect(0, 0, width, height);
      const isLight = document.documentElement.getAttribute('data-theme') === 'light';
      const dotColor = isLight ? 'rgba(2, 132, 199, .42)' : 'rgba(125, 211, 252, .58)';
      const lineColor = isLight ? 'rgba(2, 132, 199, .13)' : 'rgba(56, 189, 248, .16)';

      particles.forEach((p) => {
        p.x += p.vx;
        p.y += p.vy;

        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        const dxMouse = p.x - mouse.x;
        const dyMouse = p.y - mouse.y;
        const mouseDistance = Math.hypot(dxMouse, dyMouse);
        if (mouseDistance < 120) {
          p.x += dxMouse / mouseDistance * .45;
          p.y += dyMouse / mouseDistance * .45;
        }

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = dotColor;
        ctx.fill();
      });

      for (let i = 0; i < particles.length; i += 1) {
        for (let j = i + 1; j < particles.length; j += 1) {
          const a = particles[i];
          const b = particles[j];
          const distance = Math.hypot(a.x - b.x, a.y - b.y);
          if (distance < 118) {
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.strokeStyle = lineColor;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      }

      animationId = requestAnimationFrame(draw);
    }

    canvas.parentElement.addEventListener('mousemove', (event) => {
      const rect = canvas.getBoundingClientRect();
      mouse.x = event.clientX - rect.left;
      mouse.y = event.clientY - rect.top;
    });

    canvas.parentElement.addEventListener('mouseleave', () => {
      mouse.x = -999;
      mouse.y = -999;
    });

    window.addEventListener('resize', () => {
      cancelAnimationFrame(animationId);
      resizeCanvas();
      draw();
    }, { passive: true });

    resizeCanvas();
    draw();
  }

  /* ---------- 自动化截图模式 ---------- */
  if (new URLSearchParams(window.location.search).get('shot') === '1') {
    document.documentElement.classList.add('shot-mode');
    revealEls.forEach((el) => el.classList.add('visible'));
    counters.forEach((el) => { el.textContent = el.dataset.target; });
    bars.forEach((bar) => { bar.style.width = `${bar.dataset.level || 0}%`; });
    if (typedEl) typedEl.textContent = '数据科学与大数据技术专业学生';

    const jumpToHash = () => {
      if (window.location.hash) {
        const target = document.querySelector(window.location.hash);
        if (target) {
          const top = target.getBoundingClientRect().top + window.scrollY - 86;
          window.scrollTo(0, Math.max(top, 0));
        }
      } else {
        window.scrollTo(0, 0);
      }
    };

    $$('img').forEach((img) => { img.loading = 'eager'; });
    const imageReady = $$('img').map((img) => (
      img.complete ? Promise.resolve() : img.decode().catch(() => {})
    ));
    Promise.all(imageReady).then(() => {
      jumpToHash();
      setTimeout(jumpToHash, 300);
    });
    window.addEventListener('load', () => setTimeout(jumpToHash, 300));
  }
})();

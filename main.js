/* =========================================================
   ФЁН — зоосалон на Покровке
   Скрипт: меню, диалоги услуг, проверка учебной формы,
   запасные варианты для галереи и плавный переход.
   Без сборки, без внешних библиотек.
   ========================================================= */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  function scrollBehavior() {
    return reduceMotion.matches ? 'auto' : 'smooth';
  }

  /* ---------------------------------------------------------
     0. Тексты интерфейса: страница сама сообщает язык в <html lang>
     --------------------------------------------------------- */
  var isEnglish = (document.documentElement.lang || 'ru').toLowerCase().indexOf('en') === 0;

  var TEXT = {
    ru: {
      nameEmpty: 'Напишите имя — будем знать, к кому обращаться.',
      nameShort: 'Слишком коротко: нужно хотя бы две буквы.',
      nameLetters: 'В имени должны быть буквы, а не только цифры.',
      emailEmpty: 'Без почты не получится ответить.',
      emailInvalid: 'Похоже на опечатку. Нужен адрес вида you@example.ru',
      serviceEmpty: 'Выберите услугу из списка.',
      services: {
        gigiena: 'Гигиенический комплекс',
        model: 'Модельная стрижка',
        express: 'Экспресс-уход «Лапы и уши»',
        konsult: 'Консультация'
      },
      successTitle: 'Данные проверены. Это учебное демо: заявка не отправлена.',
      summary: function (name, email, service, message) {
        return 'Вот что ушло бы в салон: ' + name + ' · ' + email + ' · ' + service +
          (message ? ' · «' + message + '»' : '') +
          '. В реальной версии здесь был бы ответ «перезвоним сегодня».';
      },
      galleryEmpty: 'Журнал пока пуст: в галерее нет ни одной работы. Приходите со своей собакой — начнём с неё.'
    },
    en: {
      nameEmpty: 'Please write your name, so we know who we are talking to.',
      nameShort: 'Too short: at least two letters.',
      nameLetters: 'The name should contain letters, not just digits.',
      emailEmpty: 'We cannot reply without an email.',
      emailInvalid: 'Looks like a typo. Use the format you@example.ru',
      serviceEmpty: 'Pick a service from the list.',
      services: {
        gigiena: 'Full grooming package',
        model: 'Styled haircut',
        express: 'Express paws & ears',
        konsult: 'Consultation'
      },
      successTitle: 'Data checked. This is a study demo: the request was not sent.',
      summary: function (name, email, service, message) {
        return 'This is what would reach the salon: ' + name + ' · ' + email + ' · ' + service +
          (message ? ' · "' + message + '"' : '') +
          '. In a live version you would see “we will call you back today”.';
      },
      galleryEmpty: 'The journal is empty: there are no works in the gallery yet. Bring your dog — we will start with them.'
    }
  };

  var T = isEnglish ? TEXT.en : TEXT.ru;

  /* ---------------------------------------------------------
     1. Мобильное меню
     --------------------------------------------------------- */
  var header = document.querySelector('.site-header');
  var navToggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');

  function setNav(open) {
    if (!header || !navToggle) return;
    header.setAttribute('data-nav-open', open ? 'true' : 'false');
    navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  function isNavOpen() {
    return header && header.getAttribute('data-nav-open') === 'true';
  }

  if (navToggle && nav) {
    navToggle.addEventListener('click', function () {
      setNav(!isNavOpen());
    });

    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) setNav(false);
    });

    document.addEventListener('click', function (event) {
      if (!isNavOpen()) return;
      if (!header.contains(event.target)) setNav(false);
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && isNavOpen()) {
        setNav(false);
        navToggle.focus();
      }
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth >= 900 && isNavOpen()) setNav(false);
    });
  }

  /* ---------------------------------------------------------
     2. Диалоги услуг
     --------------------------------------------------------- */
  var dialogs = Array.prototype.slice.call(document.querySelectorAll('dialog.modal'));
  var lastTrigger = null;
  var skipFocusRestore = false;

  function openDialog(dialog, trigger) {
    if (!dialog) return;
    lastTrigger = trigger || null;
    skipFocusRestore = false;

    if (typeof dialog.showModal === 'function') {
      dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }

    var inner = dialog.querySelector('.modal__inner');
    if (inner) inner.scrollTop = 0;

    // фокус уходит на заголовок внутри окна — так удобнее с клавиатуры
    var title = dialog.querySelector('.modal__title');
    if (title) {
      title.setAttribute('tabindex', '-1');
      title.focus({ preventScroll: true });
    }
  }

  // пока диалог в top layer, фокус наружу не уходит: пробуем на следующих тиках
  function restoreFocus(dialog, trigger) {
    if (!trigger || !document.contains(trigger)) return;

    function tryFocus() {
      var active = document.activeElement;
      var unowned = !active || active === document.body || active === document.documentElement ||
        (dialog && dialog.contains(active));

      if (unowned) trigger.focus({ preventScroll: true });
    }

    tryFocus();
    window.setTimeout(tryFocus, 40);
    window.setTimeout(tryFocus, 200);
  }

  function closeDialog(dialog) {
    if (!dialog) return;

    var trigger = lastTrigger;
    var restore = !skipFocusRestore;

    skipFocusRestore = false;
    lastTrigger = null;

    if (typeof dialog.close === 'function' && dialog.open) {
      dialog.close();
    } else {
      dialog.removeAttribute('open');
    }

    if (restore) restoreFocus(dialog, trigger);
  }

  dialogs.forEach(function (dialog) {
    dialog.addEventListener('click', function (event) {
      if (event.target === dialog) closeDialog(dialog);
    });

    dialog.addEventListener('close', function () {
      // от клавиши Escape диалог закрывается сам: страхуем возврат фокуса
      if (!lastTrigger) return;

      var trigger = lastTrigger;
      lastTrigger = null;
      window.setTimeout(function () {
        var active = document.activeElement;
        if (!active || active === document.body) trigger.focus({ preventScroll: true });
      }, 40);
    });

    dialog.querySelectorAll('[data-close]').forEach(function (button) {
      button.addEventListener('click', function () {
        closeDialog(dialog);
      });
    });
  });

  document.addEventListener('click', function (event) {
    var trigger = event.target.closest('[data-dialog]');
    if (trigger) {
      var dialog = document.getElementById(trigger.getAttribute('data-dialog'));
      openDialog(dialog, trigger);
    }
  });

  /* ---------------------------------------------------------
     3. Форма: поля, проверка, сообщение
     --------------------------------------------------------- */
  var form = document.getElementById('booking-form');
  var status = document.getElementById('form-status');

  if (form) {
    var nameInput = form.querySelector('#f-name');
    var emailInput = form.querySelector('#f-email');
    var serviceInput = form.querySelector('#f-service');
    var messageInput = form.querySelector('#f-message');

    var serviceNames = T.services;

    var rules = [
      {
        input: nameInput,
        error: document.getElementById('f-name-error'),
        check: function (value) {
          var text = value.trim();
          if (!text) return T.nameEmpty;
          if (text.length < 2) return T.nameShort;
          if (!/[A-Za-zА-Яа-яЁё]/.test(text)) return T.nameLetters;
          return '';
        }
      },
      {
        input: emailInput,
        error: document.getElementById('f-email-error'),
        check: function (value) {
          var text = value.trim();
          if (!text) return T.emailEmpty;
          if (!/^[^\s@]+@[^\s@]+\.[A-Za-zА-Яа-яЁё]{2,}$/.test(text)) {
            return T.emailInvalid;
          }
          return '';
        }
      },
      {
        input: serviceInput,
        error: document.getElementById('f-service-error'),
        check: function (value) {
          if (!value) return T.serviceEmpty;
          return '';
        }
      }
    ];

    function setError(rule, message) {
      if (!rule.input) return;
      var field = rule.input.closest('.field');
      if (rule.error) rule.error.textContent = message;
      if (field) field.classList.toggle('has-error', Boolean(message));
      rule.input.setAttribute('aria-invalid', message ? 'true' : 'false');
    }

    function validateField(rule) {
      var message = rule.check(rule.input.value);
      setError(rule, message);
      return message === '';
    }

    function hideStatus() {
      if (status && !status.hidden) {
        status.hidden = true;
        status.textContent = '';
      }
    }

    rules.forEach(function (rule) {
      if (!rule.input) return;

      rule.input.addEventListener('blur', function () {
        validateField(rule);
      });

      rule.input.addEventListener('input', function () {
        hideStatus();
        if (rule.input.getAttribute('aria-invalid') === 'true' && validateField(rule)) {
          // ошибка снята — поле больше не подсвечиваем
        }
      });

      if (rule.input.tagName === 'SELECT') {
        rule.input.addEventListener('change', function () {
          validateField(rule);
        });
      }
    });

    if (messageInput) {
      messageInput.addEventListener('input', hideStatus);
    }

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      hideStatus();

      var firstInvalid = null;

      rules.forEach(function (rule) {
        if (!rule.input) return;
        var valid = validateField(rule);
        if (!valid && !firstInvalid) firstInvalid = rule.input;
      });

      if (firstInvalid) {
        firstInvalid.focus();
        return;
      }

      showStatus();
    });

    function showStatus() {
      if (!status) return;

      var name = nameInput.value.trim();
      var email = emailInput.value.trim();
      var service = serviceNames[serviceInput.value] || (isEnglish ? 'not chosen' : 'Не выбрана');
      var message = messageInput ? messageInput.value.trim() : '';

      var summary = document.createElement('p');
      summary.textContent = T.summary(name, email, service, message);

      var headline = document.createElement('strong');
      headline.textContent = T.successTitle;

      status.textContent = '';
      status.appendChild(headline);
      status.appendChild(summary);
      status.hidden = false;

      requestAnimationFrame(function () {
        status.focus({ preventScroll: true });
        status.scrollIntoView({ behavior: scrollBehavior(), block: 'nearest' });
      });
    }
  }

  /* ---------------------------------------------------------
     4. Кнопка «Записаться» из диалога услуги
     --------------------------------------------------------- */
  document.addEventListener('click', function (event) {
    var bookButton = event.target.closest('[data-book]');
    if (!bookButton) return;

    var dialog = bookButton.closest('dialog');
    var code = bookButton.getAttribute('data-book');
    var select = document.getElementById('f-service');
    var target = document.getElementById('zapis');

    if (!select || !target) return;

    event.preventDefault();

    var optionExists = Array.prototype.some.call(select.options, function (option) {
      return option.value === code;
    });

    if (optionExists) {
      select.value = code;
      select.dispatchEvent(new Event('change', { bubbles: true }));
    }

    skipFocusRestore = true;
    closeDialog(dialog);

    var nameInput = document.getElementById('f-name');

    requestAnimationFrame(function () {
      target.scrollIntoView({ behavior: scrollBehavior(), block: 'start' });
      if (nameInput) {
        window.setTimeout(function () {
          nameInput.focus({ preventScroll: true });
        }, reduceMotion.matches ? 0 : 420);
      }
    });
  });

  /* ---------------------------------------------------------
     5. Галерея: пустое состояние и битая картинка
     --------------------------------------------------------- */
  var gallery = document.getElementById('gallery');

  if (gallery) {
    var works = gallery.querySelectorAll('.work');

    if (works.length === 0) {
      var empty = document.createElement('p');
      empty.className = 'gallery__empty';
      empty.textContent = T.galleryEmpty;
      gallery.appendChild(empty);
    }

    gallery.querySelectorAll('.work img').forEach(function (img) {
      var figure = img.closest('.work');

      function markBroken() {
        if (figure) figure.classList.add('is-broken');
      }

      img.addEventListener('error', markBroken, { once: true });

      if (img.complete && img.naturalWidth === 0) markBroken();
    });
  }

  /* ---------------------------------------------------------
     6. Подсветка текущего раздела в меню
     --------------------------------------------------------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.site-nav__link'));
  var sections = navLinks
    .map(function (link) {
      var id = link.getAttribute('href').slice(1);
      return document.getElementById(id);
    })
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    var linkById = {};
    navLinks.forEach(function (link) {
      linkById[link.getAttribute('href').slice(1)] = link;
    });

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          navLinks.forEach(function (link) {
            link.removeAttribute('aria-current');
          });
          var active = linkById[entry.target.id];
          if (active) active.setAttribute('aria-current', 'true');
        });
      },
      { rootMargin: '-45% 0px -50% 0px', threshold: 0 }
    );

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }

  /* ---------------------------------------------------------
     7. Мобильная кнопка прячется у формы
     --------------------------------------------------------- */
  var mobileCta = document.getElementById('mobile-cta');
  var formSection = document.getElementById('zapis');

  if (mobileCta && formSection && 'IntersectionObserver' in window) {
    var ctaObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          mobileCta.classList.toggle('is-hidden', entry.isIntersecting);
        });
      },
      { threshold: 0.15 }
    );

    ctaObserver.observe(formSection);
  }

  /* ---------------------------------------------------------
     8. Кнопка «наверх»
     --------------------------------------------------------- */
  var toTop = document.getElementById('to-top');

  if (toTop) {
    var updateToTop = function () {
      toTop.classList.toggle('is-visible', window.scrollY > 600);
    };

    updateToTop();
    window.addEventListener('scroll', updateToTop, { passive: true });
    window.addEventListener('resize', updateToTop);

    toTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: scrollBehavior() });

      // клавиатурному пользователю возвращаем фокус в начало страницы
      var logo = document.querySelector('.logo');
      if (logo) logo.focus({ preventScroll: true });
    });
  }
})();

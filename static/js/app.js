(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Preserve the original English text so switching languages never compounds translations.
  // New content loaded by interactive cards is translated when it is displayed.
  const originalText = new WeakMap();
  const originalAttributes = new WeakMap();
  const langButtons = [...document.querySelectorAll('[data-language]')];
  const chatRefreshers = [];
  const dictionary = window.SCHOOL_LINK_SW || {};
  // Necessary storage is independent of optional persistent preferences.
  const consentKey = 'school-link-consent-v1';
  const preferenceKeys = ['school-link-language', 'school-link-billing-cycle'];
  const readStorage = (storage, key) => { try { return window[storage].getItem(key); } catch (_) { return null; } };
  const writeStorage = (storage, key, value) => { try { window[storage].setItem(key, value); } catch (_) {} };
  const removeStorage = (storage, key) => { try { window[storage].removeItem(key); } catch (_) {} };
  let consent = readStorage('localStorage', consentKey);
  if (!['necessary', 'preferences'].includes(consent)) consent = null;
  if (consent !== 'preferences') preferenceKeys.forEach(key => removeStorage('localStorage', key));
  const savedLanguage = (readStorage('sessionStorage', 'school-link-language') ||
    (consent === 'preferences' && readStorage('localStorage', 'school-link-language'))) === 'sw' ? 'sw' : 'en';
  let activeLanguage = savedLanguage;
  // The public website is light-only. Discard obsolete theme preferences.
  removeStorage('localStorage', 'school-link-theme');
  removeStorage('sessionStorage', 'school-link-theme');
  const hideFailedPhoto = img => img.parentElement.classList.add('photo-unavailable');
  document.querySelectorAll('[data-editorial-photo]').forEach(img => {
    img.addEventListener('error', () => hideFailedPhoto(img));
    if (img.complete && !img.naturalWidth) hideFailedPhoto(img);
  });

  const translatePage = () => {
    document.documentElement.lang = activeLanguage;
    langButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.language === activeLanguage)));
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent || parent.closest('script,style,noscript,svg,[data-no-translate],textarea')) continue;
      if (!originalText.has(node)) originalText.set(node, node.nodeValue);
      const english = originalText.get(node);
      const key = english.trim();
      if (!key) continue;
      const match = dictionary[key];
      node.nodeValue = activeLanguage === 'sw' && match
        ? english.replace(key, match)
        : english;
    }
    document.querySelectorAll('input[placeholder],textarea[placeholder],button[title]').forEach(element => {
      if (!originalAttributes.has(element)) originalAttributes.set(element, { placeholder: element.getAttribute('placeholder'), title: element.getAttribute('title') });
      const original = originalAttributes.get(element);
      ['placeholder', 'title'].forEach(attribute => {
        const value = original[attribute];
        if (value !== null) element.setAttribute(attribute, activeLanguage === 'sw' ? (dictionary[value] || value) : value);
      });
    });
    chatRefreshers.forEach(refresh => refresh(activeLanguage));
  };
  window.schoolLinkApplyLanguage = translatePage;
  langButtons.forEach(button => button.addEventListener('click', () => {
    activeLanguage = button.dataset.language === 'sw' ? 'sw' : 'en';
    writeStorage('sessionStorage', 'school-link-language', activeLanguage);
    if (consent === 'preferences') writeStorage('localStorage', 'school-link-language', activeLanguage);
    translatePage();
  }));

  // Accessible billing switch. Changes presentation only; never changes a
  // subscription, charges a parent, or writes to the school's database.
  document.querySelectorAll('[data-plan-pricing]').forEach(pricing => {
    const switches = [...pricing.querySelectorAll('[data-plan-cycle]')];
    const applyCycle = cycle => {
      const selected = cycle === 'annual' ? 'annual' : 'monthly';
      pricing.dataset.selectedCycle = selected;
      switches.forEach(button => {
        const active = button.dataset.planCycle === selected;
        button.classList.toggle('is-active', active);
        button.setAttribute('aria-pressed', String(active));
      });
    };
    switches.forEach(button => button.addEventListener('click', () => {
      applyCycle(button.dataset.planCycle);
      if (consent === 'preferences') writeStorage('localStorage', 'school-link-billing-cycle', button.dataset.planCycle);
    }));
    let savedCycle = 'monthly';
    if (consent === 'preferences') savedCycle = readStorage('localStorage', 'school-link-billing-cycle') || 'monthly';
    applyCycle(savedCycle);
  });
  // Non-modal privacy panel: choices are equally prominent and reversible.
  const cookiePanel = document.querySelector('[data-cookie-panel]');
  if (cookiePanel) {
    const options = cookiePanel.querySelector('[data-cookie-options]');
    const customize = cookiePanel.querySelector('[data-cookie-custom]');
    const prefs = cookiePanel.querySelector('[data-cookie-preferences]');
    let returnFocus = null;
    const sizePanel = () => document.documentElement.style.setProperty('--cookie-space', cookiePanel.hidden ? '0px' : `${cookiePanel.offsetHeight + 24}px`);
    const showPanel = (custom = false, trigger = null) => {
      returnFocus = trigger;
      cookiePanel.hidden = false;
      options.hidden = !custom;
      customize.setAttribute('aria-expanded', String(custom));
      prefs.checked = consent === 'preferences';
      sizePanel();
      if (trigger) customize.focus();
    };
    const saveChoice = choice => {
      consent = choice === 'all' || (choice === 'custom' && prefs.checked) ? 'preferences' : 'necessary';
      writeStorage('localStorage', consentKey, consent);
      if (consent === 'preferences') {
        writeStorage('localStorage', 'school-link-language', activeLanguage);
        const pricing = document.querySelector('[data-plan-pricing]');
        if (pricing) writeStorage('localStorage', 'school-link-billing-cycle', pricing.dataset.selectedCycle || 'monthly');
      } else preferenceKeys.forEach(key => removeStorage('localStorage', key));
      const wasFocused = cookiePanel.contains(document.activeElement);
      cookiePanel.hidden = true;
      sizePanel();
      if (returnFocus) returnFocus.focus();
      else if (wasFocused) document.querySelector('.site-header .brand')?.focus({preventScroll:true});
    };
    customize.addEventListener('click', () => {
      options.hidden = !options.hidden;
      customize.setAttribute('aria-expanded', String(!options.hidden));
      sizePanel();
    });
    cookiePanel.querySelectorAll('[data-cookie-choice]').forEach(button => button.addEventListener('click', () => saveChoice(button.dataset.cookieChoice)));
    document.querySelectorAll('[data-cookie-settings]').forEach(button => button.addEventListener('click', () => showPanel(true, button)));
    if ('ResizeObserver' in window) new ResizeObserver(sizePanel).observe(cookiePanel);
    window.addEventListener('resize', sizePanel);
    if (!consent) showPanel();
  }
  if ('IntersectionObserver' in window && !reduceMotion) {
    document.documentElement.classList.add('js-motion');
  }

  const header = document.querySelector('.site-header');
  if (header) {
    const setHeaderState = () => {
      header.classList.toggle('is-scrolled', window.scrollY > 10);
      const backToTop = document.querySelector('[data-back-to-top]');
      if (backToTop) backToTop.classList.toggle('is-visible', window.scrollY > 340);
    };
    setHeaderState();
    window.addEventListener('scroll', setHeaderState, { passive: true });
  }
  document.querySelector('[data-back-to-top]')?.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
  });

  const menu = document.querySelector('[data-menu-toggle]');
  const navigation = document.querySelector('[data-navigation]');
  if (menu && navigation) {
    document.documentElement.classList.add('nav-ready');
    const isMobileNavigation = () => window.matchMedia('(max-width: 1180px)').matches;
    const setNavigationOpen = (open) => {
      const shouldOpen = Boolean(open && isMobileNavigation());
      menu.setAttribute('aria-expanded', String(shouldOpen));
      navigation.classList.toggle('is-open', shouldOpen);
      document.body.classList.toggle('sl-mobile-nav-open', shouldOpen);
      if (!shouldOpen) navigation.querySelectorAll('details[open]').forEach(details => { details.open = false; });
    };
    menu.addEventListener('click', () => {
      const opened = menu.getAttribute('aria-expanded') === 'true';
      setNavigationOpen(!opened);
    });
    navigation.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
      setNavigationOpen(false);
    }));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        setNavigationOpen(false);
        menu.focus();
      }
    });
    document.addEventListener('click', event => {
      if (menu.getAttribute('aria-expanded') === 'true' &&
          !navigation.contains(event.target) && !menu.contains(event.target)) {
        setNavigationOpen(false);
      }
    });
    window.addEventListener('resize', () => {
      if (!isMobileNavigation()) setNavigationOpen(false);
    });
  }

  // Keep primary dropdowns focused: only one may be expanded at a time.
  const navDropdowns = [...document.querySelectorAll('.site-nav .nav-dropdown, [data-school-portal-menu]')];
  navDropdowns.forEach(current => current.addEventListener('toggle', () => {
    if (!current.open) return;
    navDropdowns.forEach(other => { if (other !== current) other.open = false; });
  }));
  document.addEventListener('click', event => {
    navDropdowns.forEach(dropdown => {
      if (dropdown.open && !dropdown.contains(event.target)) dropdown.open = false;
    });
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    navDropdowns.forEach(dropdown => { dropdown.open = false; });
  });

  document.querySelectorAll('[data-portal-link]').forEach(btn => {
    btn.addEventListener('click', event => {
      event.preventDefault();
      const dialog = document.querySelector('#portal-dialog');
      if (dialog?.showModal) dialog.showModal();
    });
  });
  document.querySelectorAll('[data-close-dialog]').forEach(btn => {
    btn.addEventListener('click', () => btn.closest('dialog')?.close());
  });

  // Interactive *local-only* parent messaging preview. No network requests,
  // stored student information, third-party messaging APIs or real recipients.
  const sampleChats = {
    neema: {
      name: 'Neema M.', photo: 'chat-photo-neema', category: 'results', time: '09:41',
      last: { en: 'Term results ready', sw: 'Matokeo ya muhula tayari' },
      messages: [
        { sent: true, time: '09:41', en: "School Link Academy: Your child's Term 2 results are ready. Please sign in to the authorised school portal to view them securely.", sw: 'School Link Academy: Matokeo ya muhula wa pili ya mtoto wako yako tayari. Tafadhali ingia kwenye mfumo rasmi wa shule kuyaona kwa usalama.' },
        { sent: false, time: '09:43', en: 'Thank you. I will check the school portal this evening.', sw: 'Asante. Nitaangalia kwenye mfumo wa shule jioni.' }
      ]
    },
    juma: {
      name: 'Juma K.', photo: 'chat-photo-juma', category: 'notices', time: '08:15',
      last: { en: 'Meeting reminder', sw: 'Kumbusho la kikao' },
      messages: [
        { sent: true, time: '08:15', en: 'A reminder that the parents meeting is on Friday at 10:00 AM. We look forward to seeing you.', sw: 'Tunakukumbusha kikao cha wazazi ni Ijumaa saa 4 asubuhi. Karibu sana.' },
        { sent: false, time: '08:27', en: 'Thank you for the reminder. I will attend.', sw: 'Asante kwa kunikumbusha. Nitahudhuria.' }
      ]
    },
    formtwo: {
      name: 'Form Two Parents', photo: 'chat-photo-group', category: 'notices', time: 'Mon',
      last: { en: 'Exam schedule update', sw: 'Ratiba mpya ya mitihani' },
      messages: [
        { sent: true, time: '10:20', en: 'School notice: The Form Two examination timetable is now available through the school office. Please review the important dates.', sw: 'Taarifa ya shule: Ratiba ya mitihani ya Kidato cha Pili inapatikana ofisini. Tafadhali angalia tarehe muhimu.' },
        { sent: true, time: '10:22', en: 'Please contact the school office if you have a question about the schedule.', sw: 'Ukiwa na swali kuhusu ratiba, wasiliana na ofisi ya shule.' }
      ]
    },
    amina: {
      name: 'Amina S.', photo: 'chat-photo-amina', category: 'results', time: 'Fri',
      last: { en: 'Attendance update', sw: 'Taarifa ya mahudhurio' },
      messages: [
        { sent: true, time: '11:05', en: 'School Link Academy: Your guardian dashboard has an updated attendance summary. Please sign in to view the details.', sw: 'School Link Academy: Taarifa za mahudhurio zimesasishwa kwenye mfumo wa mzazi. Tafadhali ingia kuziona.' },
        { sent: false, time: '11:16', en: 'Okay, thank you for keeping us informed.', sw: 'Sawa, asante kwa kutupa taarifa.' }
      ]
    }
  };

  document.querySelectorAll('[data-chat-demo]').forEach(demo => {
    const search = demo.querySelector('[data-chat-search]');
    const list = demo.querySelector('[data-chat-contacts]');
    const empty = demo.querySelector('[data-chat-empty]');
    const conversation = demo.querySelector('[data-chat-messages]');
    const heading = demo.querySelector('[data-chat-active-name]');
    const subtitle = demo.querySelector('[data-chat-active-subtitle]');
    const avatar = demo.querySelector('[data-chat-active-avatar]');
    const composer = demo.querySelector('[data-chat-compose]');
    const input = demo.querySelector('[data-chat-input]');
    const filterButtons = [...demo.querySelectorAll('[data-chat-filter]')];
    const addedMessages = Object.fromEntries(Object.keys(sampleChats).map(id => [id, []]));
    let selected = 'neema';
    let filter = 'all';
    const languageText = (en, sw) => activeLanguage === 'sw' ? sw : en;

    const renderContacts = () => {
      const query = search.value.trim().toLocaleLowerCase();
      const visible = Object.entries(sampleChats).filter(([, chat]) =>
        (filter === 'all' || chat.category === filter) &&
        (chat.name.toLocaleLowerCase().includes(query) || chat.last.en.toLocaleLowerCase().includes(query) || chat.last.sw.toLocaleLowerCase().includes(query))
      );
      list.replaceChildren();
      visible.forEach(([id, chat]) => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = `chat-contact${id === selected ? ' is-selected' : ''}`;
        button.setAttribute('aria-pressed', String(id === selected));
        button.setAttribute('aria-label', `${languageText('Open conversation with', 'Fungua mazungumzo na')} ${chat.name}`);
        const badge = document.createElement('span');
        badge.className = `chat-avatar ${chat.photo}`;
        badge.setAttribute('role', 'img');
        badge.setAttribute('aria-label', languageText('Illustrative portrait', 'Picha ya mfano'));
        const details = document.createElement('span');
        details.className = 'chat-contact-detail';
        const name = document.createElement('strong');
        name.textContent = chat.name;
        const last = document.createElement('small');
        last.textContent = chat.last[activeLanguage];
        details.append(name, last);
        const time = document.createElement('span');
        time.className = 'chat-contact-time';
        time.textContent = chat.time;
        button.append(badge, details, time);
        button.addEventListener('click', () => { selected = id; renderContacts(); renderConversation(); });
        list.append(button);
      });
      empty.hidden = visible.length !== 0;
      empty.textContent = languageText('No matching contacts. Try another name.', 'Hakuna jina lililopatikana. Jaribu tena.');
      filterButtons.forEach(button => {
        const active = button.dataset.chatFilter === filter;
        button.classList.toggle('is-active', active);
        button.setAttribute('aria-pressed', String(active));
      });
    };

    const renderConversation = () => {
      const chat = sampleChats[selected];
      heading.textContent = chat.name;
      subtitle.textContent = languageText('Parent / guardian · Example conversation', 'Mzazi / mlezi · Mazungumzo ya mfano');
      avatar.textContent = '';
      avatar.className = `chat-avatar ${chat.photo}`;
      avatar.setAttribute('aria-label', languageText('Illustrative portrait', 'Picha ya mfano'));
      conversation.replaceChildren();
      const date = document.createElement('span');
      date.className = 'chat-day-label';
      date.textContent = languageText('Conversation example', 'Mfano wa mazungumzo');
      conversation.append(date);
      [...chat.messages, ...addedMessages[selected]].forEach(message => {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${message.sent ? 'chat-bubble-sent' : 'chat-bubble-received'}`;
        const text = document.createElement('p');
        text.textContent = message.custom || message[activeLanguage];
        const timestamp = document.createElement('small');
        timestamp.textContent = message.custom ? languageText('Preview only · Not sent', 'Mfano tu · Haujatuma') : message.time;
        bubble.append(text, timestamp);
        conversation.append(bubble);
      });
      conversation.scrollTop = conversation.scrollHeight;
    };

    search.addEventListener('input', renderContacts);
    filterButtons.forEach(button => button.addEventListener('click', () => { filter = button.dataset.chatFilter; renderContacts(); }));
    composer.addEventListener('submit', event => {
      event.preventDefault();
      const message = input.value.trim().slice(0, 180);
      if (!message) return;
      addedMessages[selected].push({ sent: true, custom: message });
      input.value = '';
      renderConversation();
      input.focus();
    });
    chatRefreshers.push(() => { renderContacts(); renderConversation(); });
  });

  const roles = document.querySelectorAll('[data-role]');
  const rolePanel = document.querySelector('[data-role-panel]');
  const rolePreview = document.querySelector('.role-preview');
  const roleData = {
    leaders: {
      kicker: 'FOR SCHOOL LEADERS', title: 'The whole school, in perspective.',
      desc: 'Get a clear view of admissions, academic activities, fees and the decisions that keep your school moving.',
      pills: ['School overview', 'Financial reports', 'Staff activity'],
      previewKicker: 'SCHOOL MANAGEMENT', previewTitle: 'School overview', listTitle: 'School workflows',
      metrics: [['Student register', 'Admissions and records'], ['Academics', 'Classes and reports'], ['School finance', 'Invoices and receipts']],
      tasks: [['Enrolment and class lists', 'Keep student information together', 'ORGANISE'], ['Academic reports', 'Review term performance', 'REVIEW'], ['Parent communication', 'Plan school updates', 'PREPARE']]
    },
    teachers: {
      kicker: 'FOR TEACHERS', title: 'More classroom. Less paperwork.',
      desc: 'Keep subjects, attendance, homework and examination records within a consistent daily workflow.',
      pills: ['Marks entry', 'Class register', 'Homework'],
      previewKicker: 'CLASSROOM TOOLS', previewTitle: 'Teacher workspace', listTitle: 'Teaching workflows',
      metrics: [['Class register', 'Student attendance'], ['Assessments', 'Scores and grading'], ['Lessons', 'Subjects and work']],
      tasks: [['Take class attendance', 'Keep a daily register', 'RECORD'], ['Enter assessment marks', 'Organise subject scores', 'UPDATE'], ['Prepare student reports', 'Review academic progress', 'REVIEW']]
    },
    parents: {
      kicker: 'FOR PARENTS', title: 'A closer connection to learning.',
      desc: 'Give parents a familiar place to review their child’s results, attendance and school-fee information.',
      pills: ['Results', 'Attendance', 'Fee statements'],
      previewKicker: 'FAMILY ACCESS', previewTitle: 'Parent workspace', listTitle: 'Parent information',
      metrics: [['Results', 'Term reports'], ['Attendance', 'Daily progress'], ['Fee statements', 'Payments and balances']],
      tasks: [['Read academic results', 'See progress by subject', 'VIEW'], ['Review attendance', 'Follow the school term', 'CHECK'], ['Read school notices', 'Get important updates', 'READ']]
    }
  };
  roles.forEach(button => button.addEventListener('click', () => {
    roles.forEach(other => { other.classList.toggle('is-active', other === button); other.setAttribute('aria-selected', String(other === button)); });
    const data = roleData[button.dataset.role];
    if (!data || !rolePanel) return;
    rolePanel.querySelector('[data-role-kicker]').textContent = data.kicker;
    rolePanel.querySelector('[data-role-title]').textContent = data.title;
    rolePanel.querySelector('[data-role-description]').textContent = data.desc;
    rolePanel.querySelector('[data-role-pills]').innerHTML = data.pills.map(p => `<span>${p}</span>`).join('');
    if (rolePreview) {
      rolePreview.querySelector('[data-role-preview-kicker]').textContent = data.previewKicker;
      rolePreview.querySelector('[data-role-preview-title]').textContent = data.previewTitle;
      rolePreview.querySelector('[data-role-list-title]').textContent = data.listTitle;
      const metricContainer = rolePreview.querySelector('[data-role-metrics]');
      metricContainer.replaceChildren();
      data.metrics.forEach(([label, detail], index) => {
        const item = document.createElement('div');
        item.className = 'product-metric';
        const number = document.createElement('span');
        number.className = 'product-metric-icon';
        const paths = ['M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-8 9v-3a8 8 0 0 1 16 0v3', 'M4 5h8a4 4 0 0 1 4 4v12H8a4 4 0 0 0-4 0V5Zm16 0h-8a4 4 0 0 0-4 4', 'M3 8h18M5 4h14v16H5V4Zm4 8h6'];
        number.innerHTML = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[index]}"/></svg>`;
        const title = document.createElement('strong');
        title.textContent = label;
        const sub = document.createElement('small');
        sub.textContent = detail;
        item.append(number, title, sub);
        metricContainer.append(item);
      });
      data.tasks.forEach(([task, detail, status], index) => {
        const suffix = ['one', 'two', 'three'][index];
        rolePreview.querySelector(`[data-role-task-${suffix}]`).textContent = task;
        rolePreview.querySelector(`[data-role-task-${suffix}-detail]`).textContent = detail;
        rolePreview.querySelector(`[data-role-status-${suffix}]`).textContent = status;
      });
    }
    translatePage();
  }));

  // Filtering enhances the CMS feature cards; without JavaScript all cards remain visible.
  const filters = document.querySelector('[data-feature-filters]');
  const featureCards = [...document.querySelectorAll('[data-feature-category]')];
  const filterStatus = document.querySelector('[data-filter-status]');
  if (filters && featureCards.length) {
    filters.hidden = false;
    const buttons = [...filters.querySelectorAll('[data-filter]')];
    const applyFilter = (category) => {
      let count = 0;
      featureCards.forEach(card => {
        const show = category === 'all' || card.dataset.featureCategory === category;
        card.hidden = !show;
        if (show) {
          card.classList.add('is-visible');
          count += 1;
        }
      });
      buttons.forEach(button => {
        const selected = button.dataset.filter === category;
        button.classList.toggle('is-active', selected);
        button.setAttribute('aria-pressed', String(selected));
      });
      if (filterStatus) filterStatus.textContent = activeLanguage === 'sw' ? `Inaonyesha huduma ${count}` : `Showing ${count} ${count === 1 ? 'feature' : 'features'}`;
    };
    buttons.forEach(button => button.addEventListener('click', () => applyFilter(button.dataset.filter)));
    applyFilter('all');
  }

  const revealElements = [...document.querySelectorAll('.reveal')];
  if ('IntersectionObserver' in window && !reduceMotion) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); }
      });
    }, { threshold: 0.1 });
    revealElements.forEach(el => observer.observe(el));
  } else revealElements.forEach(el => el.classList.add('is-visible'));
  translatePage();
})();

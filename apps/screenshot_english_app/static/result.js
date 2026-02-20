(function () {
  var toolbar = document.getElementById('select-toolbar');
  var speakBtn = document.getElementById('toolbar-speak');
  var addBtn = document.getElementById('toolbar-add');
  var voiceSelect = document.getElementById('voice-select');
  var analysisEl = document.getElementById('analysis-data');
  var analysis = { sentences: [], vocab_items: [] };
  var selectedWord = '';
  var selectedSentence = '';
  var preferredVoiceName = localStorage.getItem('preferred_voice_name') || '';
  var currentVoice = null;

  if (analysisEl) {
    try {
      analysis = JSON.parse(analysisEl.textContent || '{}');
    } catch (e) {
      analysis = { sentences: [], vocab_items: [] };
    }
  }

  function isEnglishVoice(v) {
    var lang = (v.lang || '').toLowerCase();
    return lang.indexOf('en') === 0;
  }

  function voicePriority(v) {
    var n = (v.name || '').toLowerCase();
    var score = 0;
    if (n.indexOf('samantha') >= 0) score += 200;
    if (n.indexOf('google us english') >= 0) score += 190;
    if (n.indexOf('ava') >= 0) score += 180;
    if (n.indexOf('allison') >= 0) score += 170;
    if (n.indexOf('karen') >= 0) score += 160;
    if (n.indexOf('serena') >= 0) score += 150;
    if (n.indexOf('enhanced') >= 0 || n.indexOf('premium') >= 0 || n.indexOf('neural') >= 0) score += 40;
    if (n.indexOf('female') >= 0) score += 10;
    if (n.indexOf('male') >= 0) score -= 5;
    return score;
  }

  function getAvailableVoices() {
    if (!window.speechSynthesis) return [];
    var voices = window.speechSynthesis.getVoices() || [];
    var english = voices.filter(isEnglishVoice);
    return english.length ? english : voices;
  }

  function pickBestVoice(voices) {
    if (!voices.length) return null;
    var sorted = voices.slice().sort(function (a, b) {
      return voicePriority(b) - voicePriority(a);
    });
    return sorted[0];
  }

  function getVoiceByName(name, voices) {
    if (!name) return null;
    for (var i = 0; i < voices.length; i += 1) {
      if (voices[i].name === name) return voices[i];
    }
    return null;
  }

  function setupVoicePicker() {
    if (!voiceSelect) return;
    var voices = getAvailableVoices();
    voiceSelect.innerHTML = '';
    if (!voices.length) {
      var fallbackOption = document.createElement('option');
      fallbackOption.value = '';
      fallbackOption.textContent = '系统默认';
      voiceSelect.appendChild(fallbackOption);
      currentVoice = null;
      return;
    }

    var preferred = getVoiceByName(preferredVoiceName, voices);
    var best = preferred || pickBestVoice(voices);
    currentVoice = best;

    for (var i = 0; i < voices.length; i += 1) {
      var v = voices[i];
      var option = document.createElement('option');
      option.value = v.name;
      option.textContent = v.name + ' (' + (v.lang || '') + ')';
      if (best && v.name === best.name) option.selected = true;
      voiceSelect.appendChild(option);
    }

    if (best) {
      preferredVoiceName = best.name;
      localStorage.setItem('preferred_voice_name', best.name);
    }

    voiceSelect.onchange = function () {
      preferredVoiceName = voiceSelect.value || '';
      localStorage.setItem('preferred_voice_name', preferredVoiceName);
      currentVoice = getVoiceByName(preferredVoiceName, getAvailableVoices());
    };
  }

  function speak(text) {
    if (!text || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    var utter = new SpeechSynthesisUtterance(text);
    var v = currentVoice || pickBestVoice(getAvailableVoices());
    if (v) utter.voice = v;
    utter.lang = v && v.lang ? v.lang : 'en-US';
    utter.rate = 0.92;
    utter.pitch = 1.02;
    window.speechSynthesis.speak(utter);
  }

  function flashButton(btn, label) {
    var old = btn.textContent;
    btn.textContent = label;
    setTimeout(function () {
      btn.textContent = old;
    }, 1000);
  }

  function normalizeWord(text) {
    return (text || '')
      .replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, '')
      .trim();
  }

  function cleanSelectionText(text) {
    return (text || '')
      .replace(/[^A-Za-z\-\s']/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function findVocabMeta(word) {
    var target = (word || '').toLowerCase();
    var items = analysis.vocab_items || [];
    for (var i = 0; i < items.length; i += 1) {
      var item = items[i] || {};
      var w = (item.word || '').toLowerCase();
      var l = (item.lemma || '').toLowerCase();
      if (target === w || target === l) {
        return item;
      }
    }
    return null;
  }

  function hideToolbar() {
    if (toolbar) toolbar.classList.remove('show');
  }

  function showToolbar(x, y) {
    if (!toolbar) return;
    toolbar.style.left = Math.max(8, x - 120) + 'px';
    toolbar.style.top = Math.max(8, y - 52) + 'px';
    toolbar.classList.add('show');
  }

  function captureSelection() {
    var sel = window.getSelection();
    if (!sel || sel.rangeCount === 0) {
      hideToolbar();
      return;
    }

    var text = cleanSelectionText(sel.toString());
    if (!text || text.length > 40) {
      hideToolbar();
      return;
    }

    var range = sel.getRangeAt(0);
    var rect = range.getBoundingClientRect();
    var node = sel.anchorNode;
    var parent = node && node.nodeType === 3 ? node.parentElement : node;
    var sentenceEl = parent && parent.closest ? parent.closest('.selectable-en') : null;
    if (!sentenceEl) {
      hideToolbar();
      return;
    }

    selectedWord = normalizeWord(text);
    if (!selectedWord) {
      hideToolbar();
      return;
    }
    selectedSentence = sentenceEl.getAttribute('data-sentence') || sentenceEl.textContent || '';
    showToolbar(rect.left + rect.width / 2 + window.scrollX, rect.top + window.scrollY);
  }

  function bindSpeakButtons() {
    var buttons = document.querySelectorAll('[data-speak]');
    for (var i = 0; i < buttons.length; i += 1) {
      buttons[i].addEventListener('click', function () {
        speak(this.getAttribute('data-speak') || '');
      });
    }
  }

  async function quickAddSelectedWord() {
    if (!selectedWord) return;
    var meta = findVocabMeta(selectedWord) || {};

    var payload = {
      word: selectedWord,
      lemma: (meta.lemma || selectedWord).toLowerCase(),
      pos: meta.pos || '',
      meaning_zh: meta.meaning_zh || '待补充释义',
      source_sentence: selectedSentence,
      example: meta.example || ''
    };

    try {
      var resp = await fetch('/vocab/quick-add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      var data = await resp.json();
      if (!resp.ok || !data.ok) throw new Error(data.error || '请求失败');
      flashButton(addBtn, data.inserted ? '已加入' : '已存在');
    } catch (e) {
      flashButton(addBtn, '失败');
    }
  }

  bindSpeakButtons();

  document.addEventListener('selectionchange', function () {
    setTimeout(captureSelection, 0);
  });

  document.addEventListener('click', function (e) {
    if (!toolbar) return;
    if (toolbar.contains(e.target)) return;
    if (e.target.closest && e.target.closest('.selectable-en')) return;
    hideToolbar();
  });

  if (speakBtn) {
    speakBtn.addEventListener('click', function () {
      speak(selectedWord);
    });
  }

  if (addBtn) {
    addBtn.addEventListener('click', function () {
      quickAddSelectedWord();
    });
  }

  if (window.speechSynthesis) {
    setupVoicePicker();
    window.speechSynthesis.onvoiceschanged = function () {
      setupVoicePicker();
    };
  }
})();

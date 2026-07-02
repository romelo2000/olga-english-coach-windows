"""User manual for Olga English Coach — shown in-app as a scrollable window."""

MANUAL_HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { font-family: -apple-system, 'Segoe UI', sans-serif; font-size: 14px; line-height: 1.6; color: #333; max-width: 700px; margin: 0 auto; padding: 20px; }
h1 { color: #4A90D9; border-bottom: 2px solid #4A90D9; padding-bottom: 8px; }
h2 { color: #2C5282; margin-top: 24px; }
h3 { color: #4A90D9; }
code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-family: 'SF Mono', Consolas, monospace; }
.tip { background: #E6F3FF; border-left: 4px solid #4A90D9; padding: 12px 16px; margin: 12px 0; border-radius: 4px; }
.warn { background: #FFF3E0; border-left: 4px solid #FF9800; padding: 12px 16px; margin: 12px 0; border-radius: 4px; }
ol, ul { padding-left: 24px; }
li { margin-bottom: 6px; }
</style>
</head>
<body>

<h1>Olga English Coach — Руководство пользователя</h1>

<p><strong>Ольга</strong> — ваш персональный AI-наставник для английского языка. Работает полностью офлайн через локальную AI-модель Ollama.</p>

<h2>Содержание</h2>
<ol>
<li><a href="#start">Первый запуск</a></li>
<li><a href="#chat">Чат с Ольгой</a></li>
<li><a href="#voice">Голосовой ввод и озвучка</a></li>
<li><a href="#srs">SRS-повторение слов</a></li>
<li><a href="#stories">AI-рассказы</a></li>
<li><a href="#games">Игры</a></li>
<li><a href="#dictation">Диктант</a></li>
<li><a href="#settings">Настройки</a></li>
<li><a href="#license">Лицензия</a></li>
<li><a href="#backup">Резервное копирование</a></li>
<li><a href="#update">Обновление</a></li>
<li><a href="#troubleshooting">Решение проблем</a></li>
</ol>

<h2 id="start">1. Первый запуск</h2>
<ol>
<li>При первом запуске откроется мастер установки. Он автоматически:
  <ul>
    <li>Скачает и установит <strong>Ollama</strong> (~250 МБ)</li>
    <li>Предложит выбрать и скачать <strong>AI-модель</strong> (2–9 ГБ)</li>
  </ul>
</li>
<li>После установки модели напишите <code>/start</code> в чате</li>
<li>Ольга подберёт задание под ваш уровень</li>
</ol>
<div class="tip">💡 Если у вас медленный интернет, выберите модель <strong>Qwen 2.5 3B</strong> (2 ГБ). Её можно сменить позже.</div>

<h2 id="chat">2. Чат с Ольгой</h2>
<ul>
<li>Напишите сообщение на английском — Ольга ответит и исправит ошибки</li>
<li>Команда <code>/start</code> — начать новую сессию</li>
<li>Правый клик по слову в чате:
  <ul>
    <li><strong>Произнести</strong> — озвучить слово</li>
    <li><strong>Перевести</strong> — показать перевод</li>
    <li><strong>В повторение</strong> — добавить в SRS</li>
  </ul>
</li>
<li>Режимы: Свободный диалог, Грамматика, Лексика, Произношение, Дебаты</li>
<li>Тема — можно задать тему разговора (например, "travel", "business")</li>
</ul>

<h2 id="voice">3. Голосовой ввод и озвучка</h2>
<ul>
<li><strong>Озвучивать</strong> — Ольга говорит вслух свои ответы</li>
<li><strong>Голос</strong> — выбор голоса (Samantha, Daniel, Karen, Milena)</li>
<li>Русский текст всегда озвучивается голосом Milena</li>
<li>Английский — выбранным голосом (по умолчанию Samantha)</li>
<li>На macOS: голосовой ввод через микрофон (нажмите 🎤)</li>
<li>На Windows: голосовой ввод через текстовый ввод</li>
</ul>

<h2 id="srs">4. SRS-повторение слов</h2>
<p>Интервальное повторение (Spaced Repetition System) — запоминание слов по алгоритму.</p>
<ul>
<li>Добавляйте слова из чата (правый клик → «В повторение»)</li>
<li>Вкладка «Учить» → SRS повторение</li>
<li>Слова повторяются через увеличивающиеся интервалы</li>
<li>Ольга включает ваши SRS-слова в рассказы и упражнения</li>
</ul>

<h2 id="stories">5. AI-рассказы</h2>
<ul>
<li>Вкладка «Рассказы» → «Сгенерировать»</li>
<li>Ольга пишет короткий рассказ (150–250 слов) из ваших SRS-слов</li>
<li>Каждый раз — новая случайная тема</li>
<li>Можно задать вопрос по рассказу</li>
<li>Можно озвучить рассказ</li>
</ul>

<h2 id="games">6. Игры</h2>
<ul>
<li><strong>Detective</strong> — расследование дела, задавайте вопросы свидетелям</li>
<li><strong>Contexto</strong> — угадайте слово по контексту</li>
<li><strong>Taboo</strong> — объясните слово, не используя запрещённые</li>
<li><strong>Word Battle</strong> — переведите слово быстрее таймера</li>
</ul>

<h2 id="dictation">7. Диктант</h2>
<ul>
<li>Ольга диктует предложение голосом</li>
<li>Вы печатаете то, что услышали</li>
<li>Автоматическая проверка ошибок</li>
<li>Уровень сложности зависит от вашего CEFR</li>
</ul>

<h2 id="settings">8. Настройки</h2>
<ul>
<li><strong>Модель</strong> — смена AI-модели</li>
<li><strong>Уровень</strong> — CEFR уровень (B1, B2, C1, C2)</li>
<li><strong>Цель</strong> — дневная цель (7, 30, 90 дней)</li>
<li><strong>Тема</strong> — тёмная / светлая</li>
<li><strong>CSV / PDF</strong> — экспорт прогресса</li>
</ul>

<h2 id="license">9. Лицензия</h2>
<ul>
<li>Пробный период: <strong>7 дней</strong> бесплатно</li>
<li>После — активируйте лицензионный ключ (Настройки → «Активировать»)</li>
<li>Ключ формата: <code>OLGA-XXXX-XXXX-XXXX-XXXX</code></li>
<li>Лицензия привязывается к вашему устройству</li>
</ul>

<h2 id="backup">10. Резервное копирование</h2>
<ul>
<li>Настройки → «Резервная копия» — сохранит все данные в ZIP</li>
<li>Настройки → «Восстановить» — восстановит из ZIP на новом ПК</li>
<li>Включает: прогресс, SRS-слова, историю чата, лицензию</li>
</ul>

<h2 id="update">11. Обновление</h2>
<ul>
<li>Приложение автоматически проверяет обновления при запуске</li>
<li>Если есть новая версия — появится диалог «Обновить»</li>
<li>Обновление скачивается и устанавливается автоматически</li>
</ul>

<h2 id="troubleshooting">12. Решение проблем</h2>

<h3>Ольга не отвечает</h3>
<ul>
<li>Проверьте, что Ollama запущена (статус-бар внизу)</li>
<li>Перезапустите приложение</li>
<li>Проверьте, что модель загружена (Настройки → Модель)</li>
</ul>

<h3>Голос не работает</h3>
<ul>
<li>macOS: проверьте доступ к микрофону в Системных настройках</li>
<li>Windows: проверьте, что установлен PowerShell</li>
</ul>

<h3>Приложение тормозит</h3>
<ul>
<li>Используйте модель поменьше (Qwen 2.5 3B вместо 7B)</li>
<li>Закройте другие тяжёлые приложения</li>
</ul>

<h3>Лог-файлы</h3>
<ul>
<li>macOS: <code>~/Library/Application Support/OlgaEnglishCoach/</code></li>
<li>Windows: <code>%USERPROFILE%\.OlgaEnglishCoach\</code></li>
</ul>

<div class="warn">⚠️ Если приложение не запускается, проверьте, что установлен Python 3.12+ с поддержкой Tk.</div>

<h2>Поддержка</h2>
<p>Email: support@olga-english-coach.com</p>

</body>
</html>
"""


def show_manual(parent) -> None:
    """Show the user manual in a new window with an embedded HTML viewer."""
    import tkinter as tk
    from tkinter import ttk
    try:
        from ui_theme import BG, TEXT_PRIMARY, ACCENT, FONT_HEADING
    except Exception:
        BG = "#1e1e2e"
        TEXT_PRIMARY = "#cdd6f4"
        ACCENT = "#89b4fa"
        FONT_HEADING = ("SF Pro Display", 16, "bold")

    win = tk.Toplevel(parent)
    win.title("Руководство пользователя")
    win.geometry("760x640")
    win.transient(parent)

    # Try to use a webview if available, otherwise fallback to Text widget
    try:
        import webview
        webview.create_window("Руководство", html=MANUAL_HTML, width=760, height=640)
        webview.start()
        return
    except ImportError:
        pass

    # Fallback: render as plain text in a scrollable Text widget
    win.configure(bg=BG)
    tk.Label(win, text="📖 Руководство пользователя", bg=BG, fg=ACCENT,
             font=FONT_HEADING).pack(pady=(12, 8))

    text_widget = tk.Text(win, wrap="word", bg=BG, fg=TEXT_PRIMARY,
                          font=("Segoe UI", 13), padx=16, pady=12,
                          relief="flat", borderwidth=0)
    scrollbar = ttk.Scrollbar(win, orient="vertical", command=text_widget.yview)
    text_widget.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    text_widget.pack(fill="both", expand=True, padx=(8, 0), pady=(0, 8))

    # Strip HTML tags for plain text display
    import re
    plain = re.sub(r'<[^>]+>', '', MANUAL_HTML)
    # Clean up extra whitespace
    plain = re.sub(r'\n{3,}', '\n\n', plain)
    text_widget.insert("1.0", plain)
    text_widget.configure(state="disabled")

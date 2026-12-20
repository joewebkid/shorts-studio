[English](README.md) · **Русский**

# Shorts Studio

**Один выпуск, один вопрос, один проверяемый ответ.** Подготовьте текст для записи, соберите вертикальный монтаж, обновите звук без пересборки картинки и сравните результат с предыдущим выпуском.

[Рабочая тетрадь](references/production.ru.md) · [Инструкции скилла](SKILL.ru.md) · [Единый установщик](https://github.com/joewebkid/codex-skills/blob/main/README.ru.md)

## Установка

Нужны Git, Node.js 22.16+, Codex CLI и Python 3.10+ с venv. Вторая команда установит Pillow и сборку FFmpeg в отдельное окружение пользователя.

```sh
npx github:joewebkid/codex-skills install shorts-studio --ru
npx github:joewebkid/codex-skills setup shorts-studio --ru
```

Перезапустите Codex. Пример запроса

> $shorts-studio Сделай для канала demo ролик на 35 секунд по моему отчёту. Сначала два начала и суфлёр. Я запишу голос сам. Пока без внешних отправок.

Для работы без браузера хватит локального проекта. Для браузера на Windows нужны Chrome и PowerShell 7. Можно отдельно поставить [Local Browser](https://github.com/joewebkid/local-browser/blob/main/README.ru.md) и [Voice Director](https://github.com/joewebkid/voice-director/blob/main/README.ru.md). Используйте свой ID профиля вместо studio. Не регистрируйте повторно уже настроенный профиль.

```sh
npx github:joewebkid/codex-skills install local-browser voice-director
npx github:joewebkid/codex-skills setup local-browser studio
npx github:joewebkid/codex-skills setup voice-director
```

## Первый выпуск

Запускайте команды из папки скилла, обычно ~/.codex/skills/shorts-studio. На Unix замените python на python3. Пример создаёт учебный проект в домашнем каталоге при стандартной установке. Для работы подставьте абсолютный путь к новой папке вне установки.

```sh
python -B -X utf8 scripts/studio.py init ../../../ShortsDemo --channel demo --ru
python -B -X utf8 scripts/studio.py doctor ../../../ShortsDemo
python -B -X utf8 scripts/studio.py kit ../../../ShortsDemo
python -B -X utf8 scripts/studio.py render ../../../ShortsDemo --preview
```

В episode.json замените учебные данные. Укажите речь в line, короткий титр в caption, заголовок в headline, длительность в seconds, подтверждение в evidence. Для вставки укажите локальное видео в visual и начало в offset в секундах. Звук вставки исключается. Для сравнения задайте два числа в bars. Удалите bars, если сравнения нет. Титры до двух строк. Перепроверьте границы после записи.

Каждая сборка получает новую папку exports/vNN. В ней суфлёр с управлением пробелом и стрелками, полные субтитры, снимок стиля и план проверки. Рендер добавляет первый кадр, немой монтаж, при наличии звука микс и контрольные суммы. Сначала 540×960, без --preview будет 1080×1920. Код проверяет декодирование. Содержание, речь, читаемость и разрешения проверяет человек.

## Звук

Сохраните свою запись в voice/take.wav. Для коротких шумовых эффектов задайте effect равным click или paper в выбранных сценах. Без пометок дорожка эффектов тихая. Для тишины пропустите команды со звуком. Пример предполагает чистый проект после первого предпросмотра.

```sh
python -B -X utf8 scripts/studio.py clean ../../../ShortsDemo --audio ../../../ShortsDemo/voice/take.wav
python -B -X utf8 scripts/studio.py effects ../../../ShortsDemo
python -B -X utf8 scripts/studio.py render ../../../ShortsDemo --audio ../../../ShortsDemo/voice/v01/clean.wav --fx ../../../ShortsDemo/effects/v01/fx.wav
python -B -X utf8 scripts/studio.py remix ../../../ShortsDemo --picture ../../../ShortsDemo/exports/v03/picture.mp4 --audio ../../../ShortsDemo/voice/v01/clean.wav
```

remix копирует видеопоток и заменяет весь звук. Для сохранения эффектов добавьте --fx. Дорожки начинаются с нуля. Слишком длинная речь останавливает сборку.

## Каналы и стиль

В `~/.shorts-studio/channels/<ключ>/` находятся account.json и brand.json. Изменить корень можно через SHORTS_HOME. Для каждого канала используйте уникальный ключ. В account.json задайте handle, проверенный channel_id, creative_profile, studio_profile, script_model, video_model и require_browser. Последний флаг означает обязательную проверку подключения агентом перед внешней работой. Команда doctor проверяет только локальные пути. Пароли в файлы не записывайте.

Отредактируйте brand.json выпуска. Цвета ink, paper и accent, подпись label, fps и путь font управляют шаблоном. Интонация, анимация и правила серии служат заданием для агента. После утверждения перенесите изменения на будущие выпуски. Старая версия сохраняется в history.

```sh
python -B -X utf8 scripts/studio.py save-brand ../../../ShortsDemo
```

<a id="metrics"></a>
## Публикация и аналитика

Для работы с несколькими площадками, комментариями и замерами откройте [инструкцию по панели](references/distribution.md). Команда python scripts/board.py --channel KEY собирает локальный HTML из сохранённых данных. Для публикации отправьте выбранную команду в Codex.

Gemini, Neon, Veo и YouTube Studio доступны агенту через авторизованный браузер при наличии доступа и разрешения. Это ручные этапы под управлением агента. В скриптах нет отправки, автопубликации или API-ключей. Для импорта сопоставьте названия колонок выгрузки со схемой ниже и сохраните CSV в UTF-8. Даты в формате ГГГГ-ММ-ДД. Пустые значения остаются неизвестными. Дополнительные столбцы сохраняются.

```sh
channel_id,video_id,start,end,views,engaged_views,likes,comments
```

```sh
python -B -X utf8 scripts/studio.py stats ../../../ShortsDemo --csv ../../../ShortsDemo/report.csv
```

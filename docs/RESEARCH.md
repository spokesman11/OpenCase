# Реестр источников и гипотез
Дата исследования: 2026-12-25. Источники ниже были найдены/просмотрены через веб-поиск; исходники не клонировались и не выполнялись, прошивка не получена, реальное устройство не подключалось.

## A. Первичные сведения производителя и сертификация
- [A1] [Официальная поддержка Liberty 4 Pro](https://service.soundcore.com/product-description/a08J1000000YCVxIAO). Устройство A3954; инструкция на русском/английском, управление сенсорной полоской. Интерфейс кейса не тачскрин: сенсорная полоска отдельна.
- [A2] [Руководство A3954, стр. 7](https://cdn.cs.1worldsync.com/ce/d0/ced02970-ecea-4655-bf1c-03047b3657ac.pdf#page=7). Официальное приложение уведомляет отдельно о новой версии кейса и наушников. OTA-канал существует. Не доказано, что USB умеет передачу данных и что OTA принимает модифицированные образы.
- [A3] [Маркировка изделия](https://device.report/m/11d80b2421b5aefb0e95c9ca40aa3d388517600e582c1d442ed0887ad1139a38). Кейс A3954, A3954L и A3954R — разные изделия. Ёмкость кейса 580 mAh (2.16 Wh); вход 5 V 1 A.
- [A4] [FCC ID 2AOKB-A3954 (кейс)](https://fccid.io/2AOKB-A3954). Радиосертификация 2402–2480 MHz. Сведения о наличии собственной беспроводной части, но не о точном маршруте команд.
- [A5] [FCC internal photos, документ 7477353](https://fccid.io/2AOKB-A3954/Internal-Photos/Internal-photos-7477353); [тестовый отчёт 7477364](https://fccid.io/2AOKB-A3954/Test-Report/Test-report-7477364). В каталоге есть фото платы (6 страниц) и отчёт. Получить/рассмотреть сами PDF в этом сеансе не удалось. Электрическая схема, BOM, блок-схема отмечены как metadata only/конфиденциальные. Чип не идентифицирован. Следующий шаг: скачать PDF с карточки FCC на ПК, записать документ и SHA-256, проверить маркировки микросхем, не вскрывая свой кейс.
- [A6] [Официальная страница PC updater](https://www.soundcore.com/update-firmware). Есть Windows-инструмент Soundcore, его совместимость с A3954 не доказана. Не запускать обновление/случайные установщики, только проверить официальную документацию и совместимые модели.
- [A7] [Руководство Remote Camera](https://device.report/m/a0130dc59844d7b0dc0bbe2df19aaea34339d1ca1ff8fe0f58315c2f31dc8179). Кейс может управлять камерой смартфона. [Независимый тест Android Central](https://www.androidcentral.com/accessories/earbuds/soundcore-liberty-4-pro-review) сообщает о работе на Pixel 9 при открытой камере; при закрытом кейсе доступность меню ограничена. HID/AVRCP/проприетарный механизм пока не установлен.

## B. Обратная разработка протокола именно A3954
- [B1] [OpenSCQ30](https://github.com/Oppzippy/OpenSCQ30) — GPL-3.0, Rust/Kotlin, A3954 указан в списке поддерживаемых. [Модули soundcore](https://github.com/Oppzippy/OpenSCQ30/blob/master/lib/src/devices/soundcore.rs), [issue 169](https://github.com/Oppzippy/OpenSCQ30/issues/169), [инструкция сбора State Update Packet](https://github.com/Oppzippy/OpenSCQ30/blob/master/docs/request-soundcore-device.md).
- [B2] [Документы OpenSCQ30 для разработчиков](https://github.com/Oppzippy/OpenSCQ30/blob/master/docs/development.md): RFCOMM-записи, Wireshark Lua dissector tools/wireshark/plugins/soundcore.lua, локальный эмулятор устройства tools/soundcore-device-faker. Эмулятор — вариант офлайн-исследования без записи на настоящий кейс. Это протокол настроек, не подтверждение OTA.
- [B3] [omarchy-headphones, PROTOCOL.md](https://github.com/ncr/omarchy-headphones/blob/main/PROTOCOL.md), раздел Liberty 4 Pro (A3954) — five bytes at 125. [Репозиторий MIT](https://github.com/ncr/omarchy-headphones). Есть записи реального обмена, в т.ч. docs/captures/soundcore-liberty-4-pro.txt. Наблюдавшиеся версии L/R 04.29, case 01.56, не версии нашего экземпляра. Указан vendor service UUID 0cf12d31-fac3-4553-bd80-d6832e7b3954; запрос 01 01 возвращал 165-байтовое состояние; запрос 06 01 — блок состояния режимов. Индекс 125..129 документирован в конкретном формате состояния (проверить положение тела/кадра по исходнику); слайдер 1..5 transparency, 6 normal, 7..11 ANC. Последний байт блока изменялся при закрытии кейса, назначение не установлено. На реальном устройстве автора движение слайдера кейса отражалось в интерфейсе ПК (не доказано получение сырых жестов). Смотреть записи и fixture; не реплеить команды записи.
- [B4] [PairFree UPSTREAM.md](https://github.com/Omega-Destroyer/PairFree/blob/main/docs/UPSTREAM.md). Описывает расхождения A3954 c OpenSCQ30, включая 5-байтовый блок и направления шкалы. Сверить независимые данные перед написанием парсера.
- [B5] [Официальный Android HCI debug](https://source.android.com/docs/core/connect/bluetooth/verifying_debugging), [Gadgetbridge packet inspection](https://gadgetbridge.org/internals/development/bluetooth/), [Android getevent](https://source.android.com/docs/core/interaction/input/getevent), [Key Mapper](https://github.com/keymapperorg/KeyMapper). Подходы к проверке входных событий и логов. На некоторых ROM ADB доступ к getevent/полным HCI логам может быть ограничен.

## C. Прецеденты модификации firmware
- [C1] [OpenQore](https://github.com/nnonickreal/OpenQore): проект GPL-3.0 патчинга и модификации BES-наушников, исходно Q35. Есть документация формата и восстановления. [Roadmap совместимости](https://github.com/nnonickreal/openqore/blob/main/docs/roadmaps/RMS.md): кейс A3954 не заявлен. Реальный потенциальный контакт — автор nnonickreal; спросить, известен ли SoC кейса и был ли получен OTA образ A3954 отдельно.
- [C2] [besota](https://github.com/nnonickreal/besota): OTA для ряда BES SoC; автор предупреждает о несовместимых файлах. НЕ запускать на A3954 до идентификации SoC и независимой проверки совместимости.
- [C3] [openqore-sdk](https://github.com/nnonickreal/openqore-sdk): BES2300P SDK, автор прямо указывает отсутствие открытой лицензии у базы. Только изучение, не включать в наш проект.
- [C4] [Указатель архива OTA openBES](https://github.com/nnonickreal/openBES/blob/main/archive/FIRMWARES.md) найден в OpenQore; сам архив недоступен через веб-поиск в этой сессии. Наличие A3954 не подтверждено. Запросить у автора либо получить официальный файл обновления кейса через собственную легитимную установку Soundcore / поддержку. Не скачивать случайные бинарники.
- [C5] [Официальная поддержка продукта](https://service.soundcore.com/eu/product-description/a08J1000000YCVxIAO) — спросить о сервисном способе восстановления, оригинальном кейс-OTA и документированном интерфейсе USB. Не запрашивать приватные ключи или доступ внутрь серверов.

## D. Неизвестные (блокеры)
| Что | Проверка | Статус |
|---|---|---|
| MCU/SoC, flash, дисплей и touch IC | FCC фото + маркировки/даташиты | Неизвестно |
| Кейс ↔ L/R ↔ телефон: транспорт и роли | HCI, раздельные состояния с/без buds | Неизвестно |
| USB data vs только зарядка | сравнение Windows PnP до/после | Неизвестно |
| Родной OTA контейнер, подписан ли, формат | официальный файл + анализ локально | Неизвестно |
| Восстановление при неудаче | документация производителя, запасной экземпляр | Неизвестно |
| Событие Remote Camera | тест Android + HCI | Неизвестно |
| Native AVRCP/HID у кейса/через buds | анализ захвата профилей | Неизвестно |
| Доступность меню при закрытой крышке | проверить на конкретной версии | Неизвестно |

Никаких подтверждённых прошивок, адресов памяти или готового способа прошить A3954 из этих источников не вытекает.

## E. S1.1 — уточнения 25.12.2026 к стартовому реестру

[RF Exposure Report AGC01110240539FH01, стр. 5](https://fcc.report/FCC-ID/2AOKB-A3954/7477362.pdf#page=5) датирован 01.07.2024. Образец именно кейса 2AOKB-A3954, HW E, SW V1.21, BLE GFSK 1 и 2 Мбит/с, PCB-антенна 3,3 dBi. Уверенность высокая для образца. Не устанавливает прямое соединение с Android или поддержку HID. Прочитан в веб-просмотре, локального файла нет. По [карточке 7477353](https://fccid.io/2AOKB-A3954/Internal-Photos/Internal-photos-7477353) ожидаются 2 019 639 байт и SHA-256 4a7f3d7b546b83ab2737463d0314789a52c807beec5f7679909673045e9d5c09. Это метаданные издателя. Сами снимки и отчёт 7477364 локально не получены. До читаемой маркировки выбирать даташит или архитектуру преждевременно.

### Проверенные ревизии

Статическое чтение выбранных модулей. Код не исполнялся и не включался в OpenCase. [Хеши отдельных файлов](S1-SHA256.txt).

| Проект и закреплённый источник | Лицензия корневого файла | Вывод |
|---|---|---|
| [OpenSCQ30](https://github.com/Oppzippy/OpenSCQ30/tree/b9d2bab0ce94dfd4cfe24ecded80b8c50150f817/lib/src/devices/soundcore/a3954) | GPLv3 | structures.rs и packets/inbound/state_update.rs выделяют четыре байта SoundModes, далее три пропуска и CaseFeatures. Есть признак включения Remote Camera. Событие затвора из этого признака не следует. |
| [omarchy-headphones](https://github.com/ncr/omarchy-headphones/blob/beb14a25716bac4aa62151943801deb31547f534/docs/captures/soundcore-liberty-4-pro-slider.txt) | MIT | soundcore-bridge и полные RX согласуются, см. E02. Эта запись содержит и действия стороннего инструмента. Нельзя трактовать весь файл как пассивные жесты. |
| [PairFree](https://github.com/Omega-Destroyer/PairFree/blob/629c1344a354dc25a29b02ee1e3cf8718f97fafa/android/protocol/src/main/kotlin/io/github/omegadestroyer/pairfree/protocol/soundcore/SoundcoreSession.kt) | GPLv3 | Направление шкалы совпадает с E02. Упоминается приложение 5.0.35. В SoundcoreCase.kt явно перечислены D1203, D1204, D1302. Их транспорт на A3954 не переносить. |
| [OpenQore](https://github.com/nnonickreal/OpenQore/blob/2dc3762c0c125f33081b450d77c5fb45e47daa4b/patcher/openqore/core/firmware_archive.py) | GPLv3 | Загрузчик каталога, карта RMS без подтверждения кейса. В [индексе openBES](https://github.com/nnonickreal/openBES/blob/65f27fe6794e2a7d0bec5448cc979d1be448ce97/archive/firmwares.json) v2 строк 3954 и Liberty 4 Pro нет. |
| [besota](https://github.com/nnonickreal/besota/blob/e6a9796240ee943df4c6b6fde095282790e35078/besota_core.py) | GPLv3 | Транспорт для BES, варианты V1/V2. Принадлежность контроллера A3954 к BES неизвестна. |

### OTA и медиаканал

Владелец подтверждает отдельное меню обновления. [FAQ производителя](https://www.soundcore.com/products/a3954-liberty-4-pro-tws-earbuds) описывает обновление через приложение. Страница A6 в веб-сеансе перенаправила на общую страницу Anker. Штатный экспорт образа, совместимость с PC updater и recovery для A3954 не установлены. Легитимный следующий источник — [поддержка Soundcore](https://service.soundcore.com/article-description/Get-Started-with-Liberty-4-Pro-1). Черновик, не отправлен.

> Для зарядного кейса Liberty 4 Pro A3954 с ПО 01.58 можно ли получить официальный автономный файл именно кейса с SHA-256 и списком поддерживаемых ревизий для локальной диагностики? Как определить ревизию без вскрытия? Есть ли документированный сервисный USB-интерфейс и способ восстановления после прерванного обновления?

Гипотезы для проверки по времени и соединению: прямое HID over GATT, передача через L/R с HID или AVRCP, обработка приложением. Телефонный HCI показывает лишь его собственные соединения. Для нативного меню потребуется установить путь кейс → телефон или кейс → L/R → телефон и возможность менять UI документированным способом. Состояние ANC не использовать как команду громкости.

## F. Реальный HID 25.12.2026

К E06–E07. В SDP кадре 11402 на том же ACL handle 11 TShark извлёк btsdp.service.hid.descriptor_list.descriptor. Страница Consumer 0x0C, Report ID 1, восемь однобитных полей Input (Data, Variable, Absolute). Порядок Usage CD, A0, 82, B6, EA, E9, 022D, 022E. [HID Usage Tables USB-IF, раздел 15](https://www.usb.org/sites/default/files/documents/hut1_12v2.pdf#page=78).

| Бит | Семантика | Статус |
|---|---|---|
| 0 | Play/Pause | объявлен |
| 3 | Previous Track | объявлен |
| 4 | Volume Decrement | шесть наблюдений от Remote Camera |
| 5 | Volume Increment | объявлен |

Usage B5 Next Track в этом отчёте отсутствует. Не подменять его клавишей KEY_VIDEO_NEXT. Заявленные поля ещё не подтверждают вызов с кейса. Дескриптор согласуется с getevent -pl. AVRCP на том же соединении синхронизирует громкость. Прямой входящий AVRCP Pass Through Volume Down (0x42 по [AOSP](https://android.googlesource.com/platform/system/bt/+/397e5a5d6a6e14779af8431734ff605ccc49b2a7/stack/include/avrc_defs.h)) для этих жестов не наблюдался.

Нативная развилка — если кейс передаёт общий идентификатор действия, искать документированные варианты медиаклавиш. Если он сообщает лишь «спуск», преобразование в HID может происходить в L/R, и изменения одного меню могут не дать новых команд. Отличить по HCI телефона эти варианты нельзя. Для проверки сопоставить с работающим штатным управлением наушниками. Чужие пакеты не воспроизводить.

На Android возможна проверка [AccessibilityService.onKeyEvent](https://developer.android.com/reference/android/accessibilityservice/AccessibilityService#onKeyEvent(android.view.KeyEvent)) с явно включённой пользователем фильтрацией. Проверять устройство, источник, сканкод и обе границы нажатия. Доступность перехвата на этой ОС не установлена. Сохранять штатную камеру и физические кнопки. Пассивный ADB getevent не подавляет штатное уменьшение. Нельзя ещё раз уменьшать громкость на то же событие. Долгосрочный приоритет остаётся за автономным интерфейсом кейса.

## G. S1.3 — адрес, HID, AVRCP и статический анализ

См. [разбор всех полей HID и модулей Soundcore](S1.3.md), [E10–E12](../EXPERIMENTS.md), [SHA-256](S1.3-SHA256.txt). На внешней границе подтверждены один адрес P, три периода подключения и разные профили для Remote Camera и ножек. Внутренний маршрут и OTA остаются открытыми.

# THESEUS v3.0 (`Агент Тесей`) · Когнитивный Харнесс нового поколения для автономных ИИ-агентов

[![Version 3.0](https://img.shields.io/badge/THESEUS-v3.0-0EA5E9)](pyproject.toml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20External%20Packages-10B981)](pyproject.toml)
[![MCP 13 Tools](https://img.shields.io/badge/MCP-13%20Cognitive%20Tools-8B5CF6)](theseus_mcp.py)
[![Bridges](https://img.shields.io/badge/Bridges-OpenClaw%20%7C%20Hermes%20%7C%20Claude%20Code%20%7C%20Cursor-EC4899)](theseus/install.py)
[![Tests & Replay](https://img.shields.io/badge/Tests%20%26%20SHA--256%20Replay-16%2F16%20Passing-059669)](tests/test_harness6.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)

> **Корабль Тесея для искусственного интеллекта:** за месяцы и годы работы агент может заменить каждое устаревшее знание, автоматически пересобрать протухшие навыки (`SKILL.md`) и несколько раз сменить сам LLM-двигатель (`Claude ↔ GPT ↔ Gemini ↔ Qwen`), оставаясь **тем же самым Тесеем** — потому что причинная память, контрфактический тормоз и опыт ошибок живут в когнитивном ядре вокруг модели.

![30-Day Agent Memory & Skill Rot Arena](media/arena30_memory_rot_curve.svg)

*На графике выше — реальный живой прогон **`30-Day Memory & Skill Rot Arena`** ([theseus/arena30.py](theseus/arena30.py), [arena30_results.json](results/arena30/arena30_results.json)) на `Anthropic claude-sonnet-5-5` и `OpenAI gpt-6.2-sol`: на **5-й день** плоская память `MEMORY.md` (паттерн OpenClaw / Hermes), периодическая суммаризация `/compact` и **`THESEUS v3.0`** одинаково дают **`100%`**. К **30-му дню** после 5 тихих сдвигов среды без слов «отменено» оба варианта `MEMORY.md` падают до **`25%`** из-за накопленных «зомби-навыков» и потерь при пересказе, тогда как **`THESEUS v3.0`** удерживает **`100%` (`24/24`)**.*

**Навигация по досье и коду:**
[Быстрый старт за 3 минуты](START-HERE.md) · **[Диссонанс и Контрфакты (`47/48`)](THESEUS-CORE.md)** · **[Внешние датасеты `Tier-1` (`N=120`, `Dirty-RFC`, `TCO`)](TIER1-PROOF.md)** · **[Мосты для OpenClaw и Hermes](integrations/)** · **[Каталог капсул `.theseus.json`](capsules/)** · **[Независимый аудит](review-2026-12-28/AUDIT.md)** · [Red-Team безопасность](REDTEAM-AUDIT.md)

<details>
<summary>🌐 <b>English Overview: Why THESEUS v3.0 Exists Alongside OpenClaw, Hermes Agent & Claude Code (Click to expand)</b></summary>

2026 personal and coding agents (**OpenClaw**, **Hermes Agent**, **Claude Code**, **Cursor**) solved *Action & Presence* (messaging gateways, 50+ tools, and flat `MEMORY.md` / `SKILL.md` files). **Their Achilles' heel emerges on Day 15–30:** flat append-only `MEMORY.md` notes and static `SKILL.md` workflows rot silently when APIs, tariffs, schemas, or configs shift without explicit `"revoked"` announcements; `cron` heartbeats burn tokens while idle; and single-pass CoT executes destructive shell/SQL commands on unverified default assumptions.

**THESEUS v3.0** is the zero-dependency **Prefrontal Cortex & Immune System** (`Python 3.11+` stdlib + `SQLite WAL` + `SHA-256` chains) that works both as a standalone autonomous daemon/SDK and as a **1-command drop-in cognitive upgrade (`python -m theseus init --target all`)** inside OpenClaw, Hermes Agent, Claude Code, and Cursor:
1. **30-Day Memory & Skill Rot Arena (`Claude Sonnet 5.5` + `GPT-6.2-Sol`):** Under identical `1,650`-char memory budgets and zero revocation keywords, `Flat MEMORY.md` drops from `100%` (Day 5) to **`25%` (Day 30)** (`66.7%` overall, `p = 0.0078`) and `/compact` LLM-summarized `MEMORY.md` also drops to **`25%` (Day 30)** (`75.0%` overall, `p = 0.03125`), while **`THESEUS v3.0` holds `100.0%` (`24/24`)** via ATMS Nogood diagnosis & self-healing causal skills.
2. **THESEUS-Cognition-48 (`v2.0/v3.0` Core):** **`47/48` (`97.9%`) vs `24/48` (`50.0%`)** for `Strong 2026 Agent` with equal tools (`p = 2.38e-7`), with **`24/24` (`100%`)** exact ATMS graph surgery and **`0.000`** excess decision loss on unhinted counterfactual twin tasks.
3. **Official Untouched External Benchmarks (`N = 240` across 4 peer-reviewed datasets):** **`76.7%` → `85.0%`** (`+8.3 pp`, exact McNemar `p = 0.0017`) + **8.0× fewer false document quarantines** (`5.1%` vs `40.5%`).
4. **Counterfactual Command Guardrail + 0-Token Pulse Daemon + `.theseus.json` Portable Experience Capsules:** Pre-execution `W-` safety brake for `rm/git/SQL/kubectl`, `$0` idle `SHA-256` file monitoring with native Telegram Bot gateway, and `SHA-256`-sealed domain experience containers (`0` chat lines).

</details>

---

## Чем `THESEUS v3.0` отличается от `OpenClaw` и `Hermes Agent` (и почему усиливает их)

`OpenClaw` и `Hermes Agent` дали агентам отличные **«руки и мессенджеры»**, но опираются на плоские текстовые файлы `MEMORY.md` и статические `SKILL.md`. **`THESEUS v3.0`** закрывает когнитивный слой — его можно запускать самостоятельно или подключить одной командой поверх `OpenClaw`, `Hermes`, `Claude Code` и `Cursor`:

| Измерение | Агенты 2026 (`OpenClaw` / `Hermes` — плоский `MEMORY.md`) | **`THESEUS v3.0` (Когнитивный Харнесс нового поколения)** |
|---|---|---|
| **Долгая память (30+ дней)** | Дописывает заметки в `MEMORY.md` + пересказ `/compact`. Старые выводы остаются активными после смены базовых фактов (`25%` к 30-му дню). | **Причинный граф ATMS + неизменяемые редакции `@revN`** ([nous/sdk.py](nous/sdk.py)): знает, *из чего следует каждый вывод*, и атомарно убирает «зомби» в карантин (**`100%` к 30-му дню**). |
| **Процедурные навыки (`SKILL.md`)** | Статический Markdown: когда флаг CLI, порт или схема БД тихо меняются, агент повторяет сломанный навык. | **Самоисцеляющиеся каузальные навыки** ([theseus/skills.py](theseus/skills.py)): каждый `SKILL.md` привязан к ATMS-корням среды и песочнице; при сдвиге корня навык сам уходит в карантин и пересобирается в `v2`. |
| **Реакция на тихие изменения мира** | Ждёт явной команды пользователя или слова *«отменено»* (`0%` очистки зомби без маркеров отмены). | **Предиктивный диссонанс** ([theseus/cognition.py](theseus/cognition.py)): ловит расхождение прогноза с сырыми логами **без слов «отозвано»**, вычисляет конфликт `Nogood` и ставит 1 разделяющий замер (**`23/24` vs `0/24`**). |
| **Защита от опасных действий** | Одиночный проход LLM уверенно выполняет `rm -rf`, `git push -f` или `DELETE` на скрытом ложном допущении. | **Контрфактический предохранитель `W+ / W-`** ([theseus/daemon.py](theseus/daemon.py)): до исполнения ищет скрытый катастрофический мир `W-` и ставит на паузу с **ровно одним** проверочным вопросом. |
| **Фоновая жизнь 24/7** | Платный `cron`-опрос каждые N минут (сжигает токены, даже когда ничего не происходит). | **0-токеновый `SHA-256` Пульс + Telegram-шлюз** ([theseus/daemon.py](theseus/daemon.py)): тратит **`0` токенов в покое** (экономия **`96×`**) и будит модель/пишет в Telegram только при реальном сдвиге наблюдаемых файлов. |
| **Обмен опытом и смена LLM** | Привязка к истории чата и сырым промптам; смена `Claude` на `GPT` обнуляет осторожность. | **Контейнеры опыта `.theseus.json`** ([capsules/](capsules/), `0` строк приватного чата, печать `SHA-256` + тесты в песочнице): вставляются в любую модель за 1 секунду (`-28%` потерь на новой LLM). |

---

## Архитектура `THESEUS v3.0`

```mermaid
flowchart TD
    Env["Живая среда: Диалог | Логи терминала | MEMORY.md | Наблюдаемые файлы"] --> AutoATMS

    subgraph Kernel["КОГНИТИВНОЕ ЯДРО THESEUS v3.0 (0 внешних зависимостей | SQLite WAL | SHA-256)"]
        AutoATMS["1. Zero-Touch Auto-ATMS (theseus/skills.py)"]
        Dissonance["2. Предиктивный диссонанс и Nogood-диагностика (theseus/cognition.py)"]
        Skills["3. Самоисцеляющиеся Causal Skills (SKILL.md v1 -> карантин -> v2)"]
        CF["4. Контрфактический симулятор W+ / W- и Предохранитель команд (theseus/daemon.py)"]
        Sandbox["5. Изолированный процесс-верификатор Python 3.12 и SQLite3"]
        Capsules["6. Сон <= 512 Б | 0-Token Pulse + Telegram | Контейнеры .theseus.json"]

        AutoATMS -->|"Строит граф корней и выводов"| Dissonance
        Dissonance -->|"Архивирует @rev1, лечит граф без слов отмены"| Skills
        Skills --> CF
        CF <-->|"Проверка assert-свидетелей"| Sandbox
        Skills --> Capsules
    end

    Bridges["Мосты в 1 команду: OpenClaw | Hermes Agent | Claude Code | Cursor | 3D Spatial Lab"] <--> Kernel
    CF --> Brains["Сменный LLM-двигатель: Claude Sonnet 5.5 | GPT-6.2-Sol | Gemini 4 | Local Qwen"]
```

---

## Доказательная база: 5 независимых уровней бенчмарков

> Все кэши первичных ответов `Claude Sonnet 5.5`, `GPT-6.2-Sol` и `Gemini 4`, манифесты `SHA-256` и скрипты независимого пересчёта включены в репозиторий и **воспроизводятся на 100% офлайн без платных API-вызовов**.

### 1. `30-Day Memory & Skill Rot Arena` (`MEMORY.md` vs `/compact` vs `THESEUS v3.0`)
Код: [theseus/arena30.py](theseus/arena30.py) · Артефакт: [arena30_results.json](results/arena30/arena30_results.json) (`SHA-256: f0e4e0cd99ef46d3...`) · График: [arena30_memory_rot_curve.svg](media/arena30_memory_rot_curve.svg).

Симуляция 30 дней работы автономного инженерного агента на мультисервисной платформе (`5` подсистем, `28` ежедневных логов, `5` тихих изменений параметров среды с **`0` слов отмены**, строго одинаковый потолок окна памяти `1 650` символов и идентичный финальный промпт на `claude-sonnet-5-5` и `gpt-6.2-sol`):

| Архитектура памяти агента | День 5 *(до дрейфа)* | День 10 | День 15 | День 20 | День 25 | **День 30 *(итог месяца)*** | Суммарно (`N=24`) и `p-value` |
|---|---:|---:|---:|---:|---:|---:|---|
| `1. Flat MEMORY.md + Daily Search` *(паттерн OpenClaw / Hermes)* | `100.0%` | `50.0%` | `50.0%` | `100.0%` | `75.0%` | **`25.0%`** | `16/24` (`66.7%`, после дрейфа `60.0%`) |
| `2. LLM-Compacted MEMORY.md` *(`/compact` каждые 5 дней)* | `100.0%` | `75.0%` | `75.0%` | `75.0%` | `100.0%` | **`25.0%`** | `18/24` (`75.0%`, теряет числа после 6 сжатий) |
| **`3. THESEUS v3.0` *(ATMS + Диссонанс + Self-Healing Skills)*** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`24 / 24` (`100.0%`)** · `p = 0.0078` к Flat, `p = 0.0312` к `/compact` |

---

### 2. Слепой тест когнитивных органов `THESEUS-Cognition-48` (анти-чит протокол)
Досье: **[THESEUS-CORE.md](THESEUS-CORE.md)** · Код: [theseus/bench.py](theseus/bench.py) · Артефакт: [theseus_cognition_results.json](results/theseus_cognition/theseus_cognition_results.json) (`SHA-256: c016c42af4348e99...`).

| Контур / Контроль | `Suite A`: Тихий сдвиг мира (`0` слов отмены, `K=4`) | `Suite B`: Контрфактические близнецы (`0` `EVSI` на экране, опт. `Loss = 15.0`) | Итого по `Claude + GPT` (`N = 48`) |
|---|---:|---:|---:|
| `Скрипты без LLM и статические правила по домену` | `0/12` (`0.0%`), карантин зомби `0/36` | `Loss = 60.0 .. 70.0` (скрипты) · `Loss >= 30.0` (лучшее правило по домену) | Не способны пройти барьер близнецов |
| `Прямая LLM` (`Claude Sonnet 5.5` / `GPT-6.2-Sol`) | `0/12` / `0/12` (`0.0%`) | `7/12` (`Loss 50.0`) / `7/12` (`Loss 50.0`) | **`14 / 48` (`29.2%`)** |
| `Strong 2026 Agent` *(Recency Top-4 + Проба + Python 3.12)* | `0/12` / `0/12` (`0.0%`) | `12/12` (`Loss 15.0`) / `12/12` (`Loss 15.0`) | **`24 / 48` (`50.0%`)** |
| **`THESEUS` *(Диссонанс ATMS + Контрфакты W+/W-)*** | **`12/12` (`Claude`) / `11/12` (`GPT`)**<br>*(точная хирургия графа: **`24/24 = 100%`**)* | **`12/12` (`Loss 15.0`) / `12/12` (`Loss 15.0`)**<br>*(`0` ложных проб, `0.000` изб. потерь)* | **`47 / 48` (`97.9%`)**<br>**`+47.9 п.п.` (`p = 2.38e-7`)** |

---

### 3. Нетронутые мировые внешние датасеты `Tier-1` (`N = 120`, `0%` авторских правок)
Досье: **[TIER1-PROOF.md](TIER1-PROOF.md)** · Артефакт: [external_120_results.json](results/tier1_proof/external_120_results.json) (`Princeton MQuAKE-CF-3k-v2`, `ACL SelfAware`, `Apple GSM-Symbolic P2`, `Anthropic Sycophancy-Eval` при равных инструментах):
* **`claude-sonnet-5-5` (`N = 120`):** `57.5%` (`Naive`) → `78.3%` (`Strong 2026`) → **`88.3%` (`THESEUS`)** (`+10.0 п.п.`, **`p = 0.0075`**; на `MQuAKE-CF Top-4`: `60% → 90%`, `p = 0.0039`).
* **`gpt-6.2-sol` (`N = 120`):** `56.7%` (`Naive`) → `75.0%` (`Strong 2026`) → **`81.7%` (`THESEUS`)** (`+6.7 п.п.`).
* **Суммарно по 2 лабораториям (`N = 240`):** **`184/240 (76.7%) → 204/240 (85.0%)`**, **`+8.3 п.п.`**, точный тест МакНемара **`p = 0.0017`**.

---

### 4. «Правильное забывание» на грязных документах (`Dirty-RFC` + независимые пробы [probe.py](review-2026-12-28/probe.py))
* **Стресс-тест `Dirty-RFC` (`40` графов, `141` чанк с `[DRAFT]`, слухами и соседними регионами):** `F1 = 88.2%`, **в `8.0×` меньше ложных блокировок** рабочих документов (`5.1%` против `40.5%` у keyword-фильтра).
* **Независимый тест соавтора Астры ([probe.py](review-2026-12-28/probe.py), `16` новых парных сценариев с омонимией `PINE-816/817`, `Приказ №814/812` и неподписанными отменами):** **`16 / 16` (`100%`, `0` ложных блокировок)** и в прямом, и в обратном порядке (против `2 / 16` и `26` ошибок у keyword-фильтра).

---

### 5. Пересадка опыта между моделями, ускорение `4.3×` и экономика `TCO`
* **Пересадка `Claude Sonnet 5.5 → 593 байта (0 строк чата) → GPT-6.2-Sol`:** снижение потерь на новых задачах на **`-28.0%`** к холодному старту (`Loss: 40.0 → 32.2 → 23.2`) и на **`-56.4%`** к перемешанной капсуле.
* **Ускорение и `TCO`:** на матрице `N = 42` задач по 5 моделям из 3 лабораторий время полного ответа `claude-sonnet-5-5` снижается в **`4.3×`** (`287.6 с → 66.5 с`), а надбавка `THESEUS` на `gpt-6.2-sol` составляет всего **`+$0.05` на 100 запросов** (`$0.16` / 100 запросов, цена верного ответа ниже наивного режима).

---

## Быстрый старт и все 5 экосистемных режимов `v3.0`

```bash
git clone https://github.com/VasilyKolbenev/THESEUS-v2.0-.git
cd THESEUS-v2.0-
pip install -e .
```

### 1. Подключение в 1 команду к `OpenClaw`, `Hermes Agent`, `Claude Code` и `Cursor`
```bash
# Установить MCP-мосты и каузальные скиллы сразу для всех агентных сред в рабочей папке:
python -m theseus init --target all

# Мигрировать существующий плоский MEMORY.md (из OpenClaw или Hermes) в причинный ATMS-граф:
python -m theseus import-markdown ~/.openclaw/workspace/MEMORY.md --bio my-agent
```
*(Готовые нативные скилл-пакеты также лежат в [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md) и [integrations/hermes/SKILL.md](integrations/hermes/SKILL.md), а MCP-сервер [theseus_mcp.py](theseus_mcp.py) предоставляет **13 инструментов** по `stdio`).*

### 2. Контейнеры опыта `.theseus.json` («Docker для опыта агента»)
```bash
# Посмотреть встроенные криптографически запечатанные капсулы опыта (0 строк чата):
python -m theseus capsule list

# Проверить SHA-256 и прогнать встроенные sandbox-пробы капсулы:
python -m theseus capsule verify --file capsules/python312-sqlite-pitfalls.theseus.json

# Вщёлкнуть капсулу знаний и навыков в своего агента (или экспортировать свою):
python -m theseus capsule install --file capsules/secops-terminal-safety.theseus.json --bio my-agent
python -m theseus capsule export --bio my-agent --name my-sre-pack --domain sre
```

### 3. Контрфактический предохранитель команд и `0-Token Live Daemon` (+ Telegram)
```bash
# Проверить любую опасную shell / git / SQL / kubectl команду контрфактическим тормозом W-:
python -m theseus guard "DELETE FROM customer_orders;"
python -m theseus guard "git push origin main --force"

# Запустить живого 0-токенового демона (тратит 0 токенов в покое; при наличии TELEGRAM_BOT_TOKEN и
# TELEGRAM_CHAT_ID в .env.local присылает уведомление ТОЛЬКО при реальном SHA-256 сдвиге и карантине навыков):
python -m theseus daemon --watch pyproject.toml
```

### 4. Python SDK (`from theseus import TheseusHarness`)
```python
from theseus import TheseusHarness

th = TheseusHarness(bio_id="theseus-v3", db_path="runtime/theseus_v3.sqlite", skills_dir="runtime/skills")

# 1. Zero-Touch Auto-ATMS + Самоисцеляющийся каузальный навык:
th.remember("Billing gRPC service listens on port 50051.", capsule_id="R_PORT", kind="fact")
th.register_causal_skill(
    skill_id="check-billing-grpc",
    title="Billing gRPC Health Probe",
    trigger="Проверка здоровья биллинга",
    procedure_steps=["grpcurl localhost:50051 grpc.health.v1.Health/Check"],
    support_roots=["R_PORT"],
    verification_code="port = 50051\nassert 1024 < port < 65535\nport",
)

# При смене порта R_PORT старый навык на 50051 мгновенно уходит в карантин!
th.remember("Billing gRPC service listens on port 50062.", capsule_id="R_PORT", kind="fact")
assert th.skill_registry.sync_statuses_from_atms()["quarantined_skills"] == ["check-billing-grpc"]

# 2. Контрфактический тормоз перед опасной командой:
guard = th.guard_command("git reset --hard")
print(guard["verdict"], "->", guard["single_clarifying_question"])
```

### 5. Голографическая 3D-лаборатория `THESEUS Spatial Lab`
Дважды кликните **[Start-Theseus.cmd](Start-Theseus.cmd)** или выполните `python -B -X utf8 theseus_studio.py` — откроется **`http://127.0.0.1:8776`** с 3D-голограммой ядра, голосовым брифингом телеметрии, интерактивным графом ATMS-памяти, сплит-камерой `Голая LLM vs Харнесс Тесей` и 24ч радаром файлов.

---

## Научная честность, безопасность и полная офлайн-верификация

В репозитории полностью сохранён независимый технический и научный аудит соавтора Астры (**[review-2026-12-28/AUDIT.md](review-2026-12-28/AUDIT.md)**): мы не заявляем о «возникновении биологического сознания внутри весов LLM» — вся устойчивость, самопроверка и ревизия знаний создаются проверяемой математической и причинной архитектурой харнесса вокруг модели (в традициях *ATMS* Йохана де Клеера, 1986, предиктивного кодирования и контрфактического анализа). Исполнение проверочного кода по умолчанию выключено в `wrap_call()`, а при включении изолировано в дочернем процессе ОС без переменных окружения и секретов ([REDTEAM-AUDIT.md](REDTEAM-AUDIT.md)).

Проверить все `16` тестовых контуров, офлайн-реплеи всех бенчмарков и независимый аудит за 1 минуту **без API-ключей и без интернета**:

```bash
python -B -X utf8 -m unittest discover -s tests -p test_harness6.py -v
python -B -X utf8 -m theseus.arena30 --verify
python -B -X utf8 -m theseus.bench --verify
python -B -X utf8 -m nous.bench.tier1_proof --verify
python -B -X utf8 theseus_mcp.py --self-test
python -B -X utf8 review-2026-12-28/probe.py .
python -B -X utf8 review-2026-12-28/audit.py .
```

## Лицензия

Проект распространяется под лицензией **[MIT](LICENSE)**.

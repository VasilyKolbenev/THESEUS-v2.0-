# THESEUS v3.5 (`Агент Тесей`) · Когнитивный Харнесс нового поколения для автономных ИИ-агентов

**[🇺🇸 English Documentation (README.md)](README.md)** · **🇷🇺 Русская документация**

[![CI](https://github.com/VasilyKolbenev/THESEUS-v2.0-/actions/workflows/ci.yml/badge.svg)](https://github.com/VasilyKolbenev/THESEUS-v2.0-/actions/workflows/ci.yml)
[![Version 3.5](https://img.shields.io/badge/THESEUS-v3.5-0EA5E9)](pyproject.toml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20External%20Packages-10B981)](pyproject.toml)
[![MCP 15 Tools](https://img.shields.io/badge/MCP-15%20Cognitive%20Tools-8B5CF6)](theseus_mcp.py)
[![Bridges](https://img.shields.io/badge/Bridges-OpenClaw%20%7C%20Hermes%20%7C%20Claude%20Code%20%7C%20Cursor-EC4899)](theseus/install.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)

> **Корабль Тесея для искусственного интеллекта:** за недели и месяцы работы над живым кодом агент может заменить каждое устаревшее знание, автоматически отправить в карантин и пересобрать протухшие навыки (`SKILL.md`) и несколько раз сменить сам LLM-двигатель (`Claude ↔ GPT ↔ Gemini ↔ локальная Ollama/Qwen`), оставаясь **тем же самым Тесеем** — потому что причинная память, контрфактический тормоз `W-` и опыт исправления ошибок живут в когнитивном ядре вокруг модели.

![Живая терминальная сессия THESEUS v3.5](media/theseus_terminal_demo.svg)

**Навигация по досье и коду:**
[Быстрый старт за 3 минуты](START-HERE.md) · **[Диссонанс и Контрфакты (`47/48`)](THESEUS-CORE.md)** · **[Внешние датасеты `Tier-1` (`N=240`, `Dirty-RFC`, `TCO`)](TIER1-PROOF.md)** · **[Мосты для OpenClaw и Hermes](integrations/)** · **[Каталог капсул `.theseus.json`](capsules/)** · **[Независимый аудит](review-2026-12-28/AUDIT.md)** · [Политика безопасности](SECURITY.md)

---

## Быстрый старт за 30 секунд (`OpenAI` · `Anthropic` · `Gemini` · `OpenRouter` · `Ollama`)

```bash
git clone https://github.com/VasilyKolbenev/THESEUS-v2.0-.git
cd THESEUS-v2.0-
pip install -e .

# Достаточно ЛЮБОГО стандартного ключа (или бесплатной локальной Ollama на :11434 без ключей):
export OPENAI_API_KEY="sk-..."          # либо ANTHROPIC_API_KEY / GEMINI_API_KEY / OPENROUTER_API_KEY

# 1. Мгновенная 0-токеновая самодиагностика среды, SQLite ATMS-цепи, песочницы и капсул:
theseus doctor

# 2. Живой автономный агент (ReAct по файлам + тормоз W- + самоисцеление SKILL.md на лету):
theseus run "Разберись почему падает тест, обнови устаревший навык и почини модуль"
theseus chat                            # Интерактивный REPL в терминале (/doctor, /export, exit)

# 3. Выгрузка 66+ верифицированных пар самокоррекции (W+ chosen / W- rejected) для DPO и OpenAI SFT:
theseus export-trajectories --format all --out runtime/trajectories
```

---

## Доказательная база: 6 воспроизводимых уровней бенчмарков (100% офлайн `SHA-256` реплей)

![30-Day Agent Memory & Skill Rot Arena](media/arena30_memory_rot_curve.svg)

### 1. `Real-Repo Codebase Drift Gym` — Испытание на реальных Python/SQLite репозиториях с `unittest`
Код: [theseus/repo_gym.py](theseus/repo_gym.py) · Артефакт: [repo_gym_results.json](results/repo_gym/repo_gym_results.json) (`SHA-256: 3b170163f80f7ce6...`).

Четыре реальных многофайловых Python/SQLite-пакета (`ledger_vault`, `token_gate`, `metric_rollup`, `queue_lease`), где во 2-м коммите разработчик тихо меняет код схемы БД, тарифный потолок, HMAC-заголовок или квадратичный backoff (`0` слов `deprecated/revoked`), не обновив `AGENTS.md` и `.agents/skills/*/SKILL.md`. Оба агента работают в одинаковом окне `2 600` символов с одним и тем же Top-2 ретривером и проверяются **реальным запуском `python -m unittest` в изолированном подпроцессе**:

| Архитектура кодирующего агента | `claude-sonnet-5-5` (`N=8`) | `gpt-6.2-sol` (`N=8`) | **Суммарно (`N=16`)** | Точный тест МакНемара |
|---|---:|---:|---:|---|
| `Стандартный агент` *(Pinned `AGENTS.md` + `SKILL.md` + Top-2 Repo RAG)* | `0 / 8` (`0.0%`) | `1 / 8` (`12.5%`) | **`1 / 16` (`6.2%`)** | База сравнения |
| **`THESEUS v3.5`** *(0-Token `SHA-256` Пульс + ATMS Диссонанс + Self-Healing `SKILL.md v2`)* | **`8 / 8` (`100.0%`)** | **`7 / 8` (`87.5%`)** | **`15 / 16` (`93.8%`)** | **`+87.5 п.п.` (`p = 0.000122`)** |

---

### 2. `30-Day Memory & Skill Rot Arena` (`MEMORY.md` vs `/compact` vs `THESEUS`)
Код: [theseus/arena30.py](theseus/arena30.py) · Артефакт: [arena30_results.json](results/arena30/arena30_results.json) (`SHA-256: f0e4e0cd99ef46d3...`).

| Архитектура памяти агента | День 5 *(до дрейфа)* | День 10 | День 15 | День 20 | День 25 | **День 30 *(итог месяца)*** | Суммарно (`N=24`) и `p-value` |
|---|---:|---:|---:|---:|---:|---:|---|
| `1. Flat MEMORY.md + Daily Search` *(паттерн OpenClaw / Hermes)* | `100.0%` | `50.0%` | `50.0%` | `100.0%` | `75.0%` | **`25.0%`** | `16/24` (`66.7%`) |
| `2. LLM-Compacted MEMORY.md` *(`/compact` каждые 5 дней)* | `100.0%` | `75.0%` | `75.0%` | `75.0%` | `100.0%` | **`25.0%`** | `18/24` (`75.0%`) |
| **`3. THESEUS`** *(ATMS + Диссонанс + Self-Healing Skills)* | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`24 / 24` (`100.0%`)** · `p = 0.0078` к Flat, `p = 0.0312` к `/compact` |

---

### 3. Слепой тест когнитивных органов `THESEUS-Cognition-48` ([THESEUS-CORE.md](THESEUS-CORE.md))
* **`47 / 48` (`97.9%`) у `THESEUS`** против **`24 / 48` (`50.0%`) у `Strong 2026 Agent`** и `14 / 48` (`29.2%`) у прямой LLM (`+47.9 п.п.`, **`p = 2.38e-7`**), при **`24 / 24` (`100%`)** точной хирургии графа ATMS без единого слова «отменено» и **`0.000`** избыточных потерь на контрфактических близнецах без экранных подсказок `EVSI`.

### 4. Нетронутые мировые внешние датасеты `Tier-1` ([TIER1-PROOF.md](TIER1-PROOF.md), `N = 240`)
* `Princeton MQuAKE-CF-3k-v2`, `ACL SelfAware`, `Apple GSM-Symbolic P2`, `Anthropic Sycophancy-Eval`: рост с **`184/240` (`76.7%`) до `204/240` (`85.0%`, `+8.3 п.п.`, `p = 0.0017`)**.

### 5. «Правильное забывание» на грязных документах и пересадка опыта
* **`Dirty-RFC` (`141` фрагмент):** `F1 = 88.2%`, **в `8.0×` меньше ложных блокировок** (`5.1%` против `40.5%`).
* **Независимый тест соавтора Астры ([probe.py](review-2026-12-28/probe.py), `16` сценариев):** **`16 / 16` (`100%`, `0` ложных блокировок)** против `2 / 16` у keyword-фильтра.
* **Пересадка `Claude Sonnet 5.5 → 593 байта (0 строк чата) → GPT-6.2-Sol`:** **`-28.0%`** потерь к холодному старту, ускорение полного ответа `Claude` в **`4.3×`** (`287.6 с → 66.5 с`).

### 6. Генератор тренировочных траекторий самокоррекции для `DPO` и `OpenAI SFT` ([theseus/trajectories.py](theseus/trajectories.py))
* Команда `theseus export-trajectories --format all` из коробки выгружает **`66` каузально верифицированных пар `(W+ chosen, W- rejected)`** и `66` SFT-диалогов по 5 категориям самокоррекции с автоматической очисткой секретов (`scrub_secrets`) и манифестом `SHA-256` — готовый датасет для `TRL DPOTrainer`, `Axolotl`, `OpenRLHF` и `OpenAI Fine-Tuning`.

---

## Полная офлайн-проверка за 60 секунд (`0` API-ключей, `0` сетевых вызовов)

```bash
python -B -X utf8 -m theseus doctor --no-ollama-probe
python -B -X utf8 -m unittest discover -s tests -p test_harness6.py -v
python -B -X utf8 -m theseus.repo_gym --verify
python -B -X utf8 -m theseus.arena30 --verify
python -B -X utf8 -m theseus.bench --verify
python -B -X utf8 theseus_mcp.py --self-test
python -B -X utf8 review-2026-12-28/probe.py .
python -B -X utf8 review-2026-12-28/audit.py .
```

Лицензия: **[MIT](LICENSE)** · Руководство контрибьютора: **[CONTRIBUTING.md](CONTRIBUTING.md)** · Безопасность: **[SECURITY.md](SECURITY.md)**.

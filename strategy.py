"""Стратегии канала. Каждая живёт в своей папке strategies/<имя>/ и ни одного файла не делит с другими:
  rules.md       — правила редактора;
  zadanie.md     — задание облачного Claude;
  strategy.json  — название, настройки бота, доп. источники и дополнения к заданиям моделей;
  ИСТОРИЯ.md     — когда включали и что получилось (для людей, ИИ её не читает).
Какая включена — настройка "strategy" в state.json, меняется командой /strategy."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")
DEFAULT = "2_live"       # с неё бот начинает, если в настройках ещё ничего не выбрано
BEFORE = "1_classic"     # по какой канал работал до появления папок


def names():
    return sorted(n for n in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, n, "strategy.json")))


def current(settings):
    name = settings.get("strategy") or DEFAULT
    return name if name in names() else DEFAULT


def find(word):
    """«2», «live» или «2_live» → имя папки (или None)."""
    word = (word or "").lower()
    return next((n for n in names() if word and word in (n.lower(), *n.lower().split("_", 1))), None)


def path(settings, name):
    return os.path.join(ROOT, current(settings), name)


def rules(settings):
    with open(path(settings, "rules.md"), encoding="utf-8") as f:
        return f.read()


def conf(settings):
    with open(path(settings, "strategy.json"), encoding="utf-8") as f:
        return json.load(f)


def title(settings):
    return f"{current(settings).split('_')[0]} — {conf(settings)['name']}"


def add(settings, key):
    """Дополнение стратегии к заданию модели (select / write / check / triage) или пустая строка."""
    text = conf(settings).get("prompts", {}).get(key, "")
    return f"\n\nСТРАТЕГИЯ КАНАЛА (важнее общих указаний выше):\n{text}" if text else ""


def switch(settings, name):
    """Включает стратегию. Настройки прежней запоминает, у новой — восстанавливает (или берёт из её папки)."""
    saved = settings.setdefault("strategy_saved", {})
    old = current(settings)
    saved[old] = {k: settings[k] for k in conf(settings)["settings"] if k in settings}
    settings["strategy"] = name
    settings.update({**conf(settings)["settings"], **saved.get(name, {})})

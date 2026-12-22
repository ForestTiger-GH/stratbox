"""Standard-library settings boundary. The generator embeds the section below verbatim."""


class LaunchError(RuntimeError):
    """Only pass fixed, display-safe instructions or line and mode numbers."""

    def __init__(self, code, hint):
        self.code = code
        self.hint = hint
        super().__init__(f"{code} · {hint}")


def _stamp(meta):
    return meta.st_dev, meta.st_ino, meta.st_size, meta.st_mtime_ns, meta.st_ctime_ns


def resolve_settings(env, home, *, path=None):
    """Select one physical source. Never fall through an explicit or preferred file."""
    from pathlib import Path
    forced = env.get("STRATBOX_SETTINGS_FILE", path)
    if path is not None and forced != path:
        raise LaunchError("CONFIG_AMBIGUOUS", "Согласуйте профиль и STRATBOX_SETTINGS_FILE.")
    if forced is not None and not Path(forced).is_absolute():
        raise LaunchError("CONFIG_INVALID_PATH", "Задайте абсолютный путь STRATBOX_SETTINGS_FILE.")
    primary = home / "keys/stratbox.env"
    paths = [Path(forced)] if forced else [
        primary, home / "keys/filestore.env", home / "stratbox.env", home / "filestore.env",
        home / ".stratbox/stratbox.env", home / ".stratbox/filestore.env",
        Path("/keys/stratbox.env"), Path("/keys/filestore.env")]
    found = {}
    for file in paths:
        try:
            meta = file.lstat()
        except FileNotFoundError:
            if not forced:
                continue
            raise LaunchError("CONFIG_NOT_FOUND", "Проверьте путь STRATBOX_SETTINGS_FILE.") from None
        except (OSError, ValueError):
            raise LaunchError("CONFIG_FILE_PERMISSIONS", "Проверьте доступ к файлу и каталогам.") from None
        try:
            if file.resolve(strict=True) != file:
                raise ValueError
        except (ValueError, RuntimeError, OSError):
            raise LaunchError("CONFIG_INVALID_PATH", "Укажите обычный файл без ссылок.") from None
        stamp = _stamp(meta)
        if forced or file == primary:
            return file, stamp
        found.setdefault(stamp[:2], (file, stamp))
    if len(found) > 1:
        raise LaunchError("CONFIG_AMBIGUOUS", "Найдено несколько файлов. Задайте STRATBOX_SETTINGS_FILE.")
    return next(iter(found.values()), (None, ()))


def read_settings(binding, fields, *, managed=False):
    """Verify the binding on each use. Never retain values outside the requested group."""
    import os
    import re
    import stat
    file, stamp = binding
    if file is None:
        return {}
    changed = "Файл изменился. Проверьте настройки и повторите запуск."
    try:
        if file.resolve(strict=True) != file or _stamp(file.lstat()) != stamp:
            raise LaunchError("CONFIG_CHANGED", changed)
        if not managed:
            if not hasattr(os, "getuid"):
                raise LaunchError("CONFIG_OWNER", "Используйте управляемый профиль с проверкой ACL.")
            for level, parent in enumerate(file.parents, 1):
                meta = parent.stat()
                if meta.st_uid not in (0, os.getuid()):
                    raise LaunchError("CONFIG_OWNER", f"Каталог уровня {level}. Проверьте владельца или профиль ACL.")
                if meta.st_mode & 0o022 and not (meta.st_uid == 0 and meta.st_mode & stat.S_ISVTX):
                    raise LaunchError("CONFIG_DIRECTORY_PERMISSIONS",
                                      f"Каталог уровня {level}, режим {meta.st_mode & 0o7777:04o}. "
                                      "Используйте личный каталог без общей записи или профиль ACL.")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        if not stat.S_ISREG(file.lstat().st_mode):
            raise LaunchError("CONFIG_INVALID_PATH", "Требуется обычный файл.")
        with os.fdopen(os.open(file, flags), "rb") as stream:
            meta = os.fstat(stream.fileno())
            if _stamp(meta) != stamp or meta.st_nlink != 1 or not stat.S_ISREG(meta.st_mode):
                raise LaunchError("CONFIG_CHANGED", "Проверьте файл и исключите жёсткие ссылки.")
            if not managed and meta.st_uid != os.getuid():
                raise LaunchError("CONFIG_OWNER", "Проверьте владельца файла или профиль ACL.")
            if not managed and meta.st_mode & 0o077:
                raise LaunchError("CONFIG_FILE_PERMISSIONS",
                                  f"Режим {meta.st_mode & 0o777:04o}. Оставьте доступ только владельцу (0600).")
            raw = stream.read(65537)
            if _stamp(os.fstat(stream.fileno())) != stamp or _stamp(file.lstat()) != stamp:
                raise LaunchError("CONFIG_CHANGED", changed)
    except FileNotFoundError:
        raise LaunchError("CONFIG_NOT_FOUND", changed) from None
    except OSError:
        raise LaunchError("CONFIG_FILE_PERMISSIONS", "Проверьте доступ к файлу и каталогам.") from None
    if len(raw) > 65536:
        raise LaunchError("CONFIG_TOO_LARGE", "Ограничьте файл настроек до 64 КиБ.")
    try:
        if b"\x00" in raw:
            raise ValueError
        lines = raw.decode("utf-8-sig").splitlines()
    except ValueError:
        raise LaunchError("CONFIG_ENCODING", "Сохраните файл в UTF-8 без нулевых байтов.") from None
    values = {}
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, sep, value = line.partition("=")
        if not sep or not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name.strip()):
            raise LaunchError("CONFIG_INVALID_LINE", f"Строка {number}. Используйте формат ИМЯ=значение.")
        key = name.strip().removeprefix("STRATBOX_")
        if key not in fields:
            continue
        if key in values:
            raise LaunchError("CONFIG_DUPLICATE_KEY", f"Строка {number}. Удалите повтор параметра.")
        value = value.strip()
        if value.startswith(("'", '"')):
            if len(value) < 2 or value[-1] != value[0]:
                raise LaunchError("CONFIG_INVALID_LINE", f"Строка {number}. Закройте кавычки.")
            value = value[1:-1]
        values[key] = value
    return values


# End bootstrap
_binding = None


def bind_settings(binding):
    """A kernel has one workspace authority, including during provider callbacks."""
    global _binding
    if _binding is not None and _binding != binding:
        raise LaunchError("CONFIG_CHANGED", "Источник настроек изменился. Перезапустите ядро.")
    _binding = binding


def selected_settings():
    return _binding

"""Standard-library settings boundary shared by clean notebooks and the SDK."""
from contextlib import contextmanager as _contextmanager


class LaunchError(RuntimeError):
    """Fixed public hints only. Never include a path, account or source line."""

    def __init__(self, code, hint, *, checks=None):
        self.code = code
        self.hint = hint
        self.checks = checks or {}
        super().__init__(f"{code} · {hint}")


def _identity(meta):
    return meta.st_dev, meta.st_ino, meta.st_uid, meta.st_gid, meta.st_mode


def _stamp(meta):
    return _identity(meta) + (meta.st_nlink, meta.st_size, meta.st_mtime_ns, meta.st_ctime_ns)


def _chain(path):
    return tuple(_identity(p.lstat()) for p in path.parents)


def _changed():
    return LaunchError("CONFIG_CHANGED", "Файл, каталог или политика изменились. Проверьте их и перезапустите ядро.")


@_contextmanager
def _directory_fd(path, chain):
    """Walk from the root, never through an unchecked link or a replacement."""
    import os
    flags = getattr(os, "O_PATH", os.O_RDONLY) | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = None
    try:
        for folder, expected in reversed(list(zip(path.parents, chain, strict=True))):
            child = os.open(folder.name or folder.anchor, flags, dir_fd=fd)
            if fd is not None:
                os.close(fd)
            fd = child
            if _identity(os.fstat(fd)) != expected:
                raise _changed()
        yield fd
    finally:
        if fd is not None:
            os.close(fd)


def _read_bound(path, stamp, chain, limit):
    import os
    import stat
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with _directory_fd(path, chain) as parent:
        with os.fdopen(os.open(path.name, flags, dir_fd=parent), "rb") as stream:
            meta = os.fstat(stream.fileno())
            if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1 or _stamp(meta) != stamp:
                raise _changed()
            raw = stream.read(limit + 1)
            if _stamp(os.fstat(stream.fileno())) != stamp or _stamp(path.lstat()) != stamp or _chain(path) != chain:
                raise _changed()
    return raw


def _unique_pairs(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def _grant(item, *, folder):
    import re
    from pathlib import Path
    if not isinstance(item, dict) or set(item) != {"path", "owner", "group", "mode"}:
        raise ValueError
    path = Path(item["path"])
    owner, group, mode = item["owner"], item["group"], item["mode"]
    if (path.anchor != "/" or "\x00" in item["path"] or path == path.parent or ".." in path.parts or str(path) != item["path"]
            or not all(type(v) is int and v >= 0 for v in (owner, group))
            or not re.fullmatch("[0-7]{4}", mode)):
        raise ValueError
    bits = int(mode, 8)
    if folder:
        if path != Path.home() or bits & 0o4002:
            raise ValueError
    elif bits not in (0o400, 0o440, 0o600, 0o640):
        raise ValueError
    return path, owner, group, bits


def _policy_path():
    from pathlib import Path
    return Path("/etc/stratbox/launch.json")


def _parse_policy(raw, stamp, chain):
    import json
    import os
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs)
    if (not isinstance(data, dict) or set(data) - {"uid", "isolated", "home", "file"}
            or data.get("isolated") is not True or type(data.get("uid")) is not int
            or data["uid"] != os.getuid() or not ({"home", "file"} & data.keys())):
        raise ValueError
    home = _grant(data["home"], folder=True) if "home" in data else None
    file = _grant(data["file"], folder=False) if "file" in data else None
    return stamp, chain, home, file


def _launch_policy():
    """Only a host-installed policy may assert isolation. No user-controlled switch."""
    import os
    import stat
    if not hasattr(os, "getuid") or not hasattr(os, "O_NOFOLLOW") or os.getuid() != os.geteuid():
        raise LaunchError("CONFIG_OWNER", "Проверьте системные права и идентичность пользователя ядра.")
    path = _policy_path()
    try:
        try:
            meta = path.lstat()
        except FileNotFoundError:
            return None
        chain = _chain(path)
        if (not stat.S_ISREG(meta.st_mode) or meta.st_uid or meta.st_mode & 0o022 or meta.st_nlink != 1
                or any(uid or mode & 0o022 or not stat.S_ISDIR(mode) for _, _, uid, _, mode in chain)):
            raise ValueError
        stamp = _stamp(meta)
        raw = _read_bound(path, stamp, chain, 8192)
        if len(raw) > 8192:
            raise ValueError
        return _parse_policy(raw, stamp, chain)
    except (OSError, ValueError, TypeError, RecursionError, RuntimeError):
        raise LaunchError("CONFIG_POLICY_INVALID", "Проверьте системную политику запуска и её владельца.") from None


def _select(file, stamp, policy):
    try:
        import os
        from pathlib import Path
        return file, (stamp, _chain(file), policy, (os.getuid(), Path.home(), None))
    except OSError:
        raise LaunchError("CONFIG_DIRECTORY_PERMISSIONS", "Проверьте доступ к родительским каталогам.") from None


def resolve_settings(env, home, *, path=None, report=None):
    """Select one physical source. Never fall through an explicit or preferred file."""
    from pathlib import Path
    if report is not None:
        report["Этап"] = "Политика"
    policy = _launch_policy()
    if report is not None:
        report["Политика"] = "политика платформы" if policy else "личный доступ"
        report["Этап"] = "Файл"
    forced = env.get("STRATBOX_SETTINGS_FILE", path)
    if path is not None and forced != path:
        raise LaunchError("CONFIG_AMBIGUOUS", "Согласуйте профиль и STRATBOX_SETTINGS_FILE.")
    if forced is not None and (Path(forced).anchor != "/" or ".." in Path(forced).parts):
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
        if report is not None:
            report["Этап"] = "Расположение"
        try:
            if file.resolve(strict=True) != file or file.anchor != "/":
                raise ValueError
        except (ValueError, RuntimeError, OSError):
            raise LaunchError("CONFIG_INVALID_PATH", "Укажите обычный файл без ссылок.") from None
        if report is not None:
            report["Файл"] = "найден"
            report["Расположение"] = "стандартное" if file == primary else "задано явно" if forced else "резервное"
        stamp = _stamp(meta)
        if forced or file == primary:
            return _select(file, stamp, policy)
        found.setdefault(stamp[:2], (file, stamp))
    if len(found) > 1:
        raise LaunchError("CONFIG_AMBIGUOUS", "Найдено несколько файлов. Задайте STRATBOX_SETTINGS_FILE.")
    if not found:
        return None, ()
    file, stamp = next(iter(found.values()))
    return _select(file, stamp, policy)


def _kernel_route(path):
    """Recognize only the standard, personal, shared notebook route."""
    import os
    import sys
    from pathlib import Path
    env = os.environ
    if (path != Path.home() / "keys/stratbox.env" or Path.home() == Path("/")
            or env.get("STRATBOX_LAUNCH", "shared") != "shared"
            or env.get("STRATBOX_SETTINGS_FILE", str(path)) != str(path)
            or any(k in env for k in ("STRATBOX_PROFILE", "STRATBOX_PROFILE_SHA256",
                                       "STRATBOX_MANAGED_FORMAT", "STRATBOX_DATA_ROOT", "STRATBOX_APPROVED_BUILD"))
            or env.get("STRATBOX_HOST_POLICY") == "routed_only"
            or "google.colab" in sys.modules or "google.colab._kernel" in sys.modules):
        return None
    get_shell = getattr(sys.modules.get("IPython"), "get_ipython", None)
    kernel = getattr(get_shell(), "kernel", None) if callable(get_shell) else None
    if kernel is None:
        return None
    return (id(kernel), env.get("STRATBOX_SETTINGS_FILE"), env.get("STRATBOX_LAUNCH"),
            env.get("STRATBOX_HOST_POLICY"))


def _notebook_settings(env, report):
    """Called by the shared notebook entry point only. SDK selection stays strict."""
    import os
    from pathlib import Path
    path, pin = resolve_settings(env, Path.home(), report=report)
    if path is not None:
        stamp, chain, policy, context = pin
        route = _kernel_route(path) if env is os.environ and policy is None else None
        if route is not None:
            report["Политика"] = "Jupyter · личный каталог keys · изоляция HOME предполагается"
            pin = (stamp, chain, policy, (*context[:2], route))
    return path, pin


def _access_rows(path, stamp, chain, policy, *, managed=False, directory=False, workspace=False):
    """Collect every independent metadata failure before opening a credential."""
    import os
    import stat
    from pathlib import Path
    uid = os.getuid()
    approved_home, approved_file = policy[-2:] if policy else (None, None)
    base = Path.home()
    expected = base / (".stratbox-work" if directory else "keys/stratbox.env")
    workspace = workspace and path == expected and not managed and policy is None
    checks, errors = {}, []
    if managed and not policy:
        errors.append(("CONFIG_POLICY_REQUIRED", "Управляемый доступ требует системного подтверждения."))
    for level, (parent, ident) in enumerate(zip(path.parents, chain, strict=True), 1):
        _, _, owner, group, mode = ident
        home = parent == base
        infrastructure = workspace and (home or parent in base.parents)
        personal = workspace and not infrastructure
        label = f"Каталог уровня {level}" + (" (HOME)" if home else "")
        bits = mode & 0o7777
        granted = home and approved_home == (parent, owner, group, bits)
        who = "root" if owner == 0 else "свой" if owner == uid else "другой"
        reasons = []
        if not stat.S_ISDIR(mode):
            reasons.append(("CONFIG_INVALID_PATH", "Нужен обычный каталог без ссылок."))
        if home and approved_home and not granted:
            reasons.append(("CONFIG_POLICY_MISMATCH", "Сверьте HOME с политикой платформы."))
        if not granted and not infrastructure:
            if (owner != uid if personal else owner not in (0, uid)):
                reasons.append(("CONFIG_OWNER", "Проверьте владельца папки keys." if personal else
                                "Проверьте владельца или подтверждение изоляции."))
            if bits & 0o022 and not (not personal and not home and owner == 0 and bits & stat.S_ISVTX):
                reasons.append(("CONFIG_DIRECTORY_PERMISSIONS", "Проверьте общую запись и изоляцию."))
        status = " · ".join(code for code, _ in reasons) or ("подтверждено платформой" if granted else "допустимо")
        if infrastructure and not reasons:
            status = "среда Jupyter · справочно"
        checks[label] = f"{who}, {bits:04o} · {status}"
        errors.extend((code, f"{label}, режим {bits:04o}. {hint}") for code, hint in reasons)
    if stamp is None:
        return checks, errors
    _, _, owner, group, mode = stamp[:5]
    bits = mode & 0o7777
    who = "root" if owner == 0 else "свой" if owner == uid else "другой"
    exact = approved_file == (path, owner, group, bits)
    reasons = []
    if directory:
        if not stat.S_ISDIR(mode) or owner != uid or bits not in (0o700, 0o2700):
            reasons.append(("STATE_PERMISSIONS", "Для личного рабочего каталога нужны свой владелец и режим 0700."))
    else:
        if approved_file and not exact:
            reasons.append(("CONFIG_POLICY_MISMATCH", "Сверьте выбранный файл с политикой платформы."))
        if not stat.S_ISREG(mode) or stamp[5] != 1:
            reasons.append(("CONFIG_CHANGED", "Нужен обычный файл без ссылок."))
        if not exact and owner != uid:
            reasons.append(("CONFIG_OWNER", "Проверьте владельца файла."))
        if not exact and bits not in (0o400, 0o600):
            reasons.append(("CONFIG_FILE_PERMISSIONS", f"Файл настроек, режим {bits:04o}. Оставьте доступ только владельцу (0600)."))
    reasons_text = " · ".join(code for code, _ in reasons) or ("подтверждено платформой" if exact else "допустимо")
    label = "Рабочий каталог" if directory else "Файл настроек"
    checks[label] = f"{who}, {bits:04o} · {reasons_text}"
    errors.extend(reasons)
    return checks, errors


def _check_bound(binding, *, managed=False, report=None):
    import os
    from pathlib import Path
    path, pin = binding
    if not isinstance(pin, tuple) or len(pin) != 4:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Обновите блокнот и перезапустите ядро.")
    stamp, chain, policy, context = pin
    if not isinstance(context, tuple) or len(context) != 3:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Обновите блокнот и перезапустите ядро.")
    uid, home, route = context
    try:
        if (_launch_policy() != policy or uid != os.getuid() or home != Path.home()
                or (route is not None and (policy is not None or _kernel_route(path) != route))
                or _stamp(path.lstat()) != stamp or _chain(path) != chain):
            raise _changed()
    except FileNotFoundError:
        raise LaunchError("CONFIG_NOT_FOUND", "Файл исчез. Повторите запуск.") from None
    except OSError:
        raise LaunchError("CONFIG_FILE_PERMISSIONS", "Проверьте доступ к файлу и каталогам.") from None
    checks, errors = _access_rows(path, stamp, chain, policy, managed=managed, workspace=route is not None)
    if report is not None:
        report.update(checks)
    if errors:
        code, hint = errors[0]
        if len(errors) > 1:
            hint += f" Всего нарушений: {len(errors)}. См. ячейку 6."
        checks["Блокирующих нарушений"] = str(len(errors))
        for index, (reason, advice) in enumerate(errors, 1):
            checks[f"Действие {index}"] = f"{reason} · {advice}"
        raise LaunchError(code, hint, checks=checks)
    return checks


def read_settings(binding, fields, *, managed=False, report=None):
    """Open one verified descriptor. Only the requested group leaves this reader."""
    import re
    file, pin = binding
    if file is None:
        return {}
    if report is not None:
        if report.get("Расположение") in (None, "не проверено"):
            report["Расположение"] = "проверено"
        report["Этап"] = "Владельцы и права"
    _check_bound(binding, managed=managed, report=report)
    stamp, chain, policy, _ = pin
    if report is not None:
        report["Владельцы и права"] = "проверены"
        report["Этап"] = "Чтение файла"
    try:
        raw = _read_bound(file, stamp, chain, 65536)
    except FileNotFoundError:
        raise LaunchError("CONFIG_NOT_FOUND", "Файл исчез. Повторите запуск.") from None
    except OSError:
        raise LaunchError("CONFIG_FILE_PERMISSIONS", "Проверьте доступ к файлу и каталогам.") from None
    _check_bound(binding, managed=managed)
    if report is not None:
        report["Чтение файла"] = "прочитан"
        report["Этап"] = "Формат"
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
    if report is not None:
        report["Формат"] = "проверен"
    return values


# End bootstrap
_binding = None


def validate_settings(binding, *, managed=False):
    """Check a selected file and policy again without obtaining any field values."""
    if _binding is not None and _binding != binding:
        raise _changed()
    if binding and binding[0] is not None:
        _check_bound(binding, managed=managed)


def bind_settings(binding, *, managed=False):
    """A kernel has one workspace authority, including during provider callbacks."""
    global _binding
    validate_settings(binding, managed=managed)
    _binding = binding


def selected_settings():
    return _binding


def private_state_directory():
    """Create one private leaf and return a guard for all later uses in this session."""
    import os
    from pathlib import Path

    def target():
        raw = os.environ.get("STRATBOX_STATE_DIRECTORY")
        return Path(raw) if raw is not None else Path.home() / ".stratbox-work"

    def check(stamp, chain):
        rows, errors = _access_rows(path, stamp, chain, policy, directory=True, workspace=workspace)
        if errors:
            checks = {"Состояние · " + k: v for k, v in rows.items()}
            raise LaunchError("STATE_PERMISSIONS", errors[0][1], checks=checks)

    policy = _launch_policy()
    uid = os.getuid()
    path = target()
    if path.anchor != "/" or path == path.parent or ".." in path.parts:
        raise LaunchError("STATE_INVALID_PATH", "Задайте абсолютный путь к отдельному рабочему каталогу.")
    binding = _binding
    home = Path.home()
    requested = os.environ.get("STRATBOX_STATE_DIRECTORY")
    workspace = False
    if path.is_relative_to(home / "keys"):
        raise LaunchError("STATE_INVALID_PATH", "Храните рабочий каталог вне папки keys.")
    if binding and binding[0]:
        _check_bound(binding)
        file, (_, file_chain, _, context) = binding
        if file.is_relative_to(path) or (file.parent.name == "keys" and path.is_relative_to(file.parent)):
            raise LaunchError("STATE_INVALID_PATH", "Храните файл настроек отдельно от рабочего каталога.")
        workspace = context[2] is not None and path == home / ".stratbox-work"
    try:
        chain = _chain(path)
        if workspace and chain != file_chain[1:]:
            raise _changed()
        check(None, chain)
        with _directory_fd(path, chain) as parent:
            try:
                os.mkdir(path.name, mode=0o700, dir_fd=parent)
            except FileExistsError:
                pass
            stamp = _identity(os.stat(path.name, dir_fd=parent, follow_symlinks=False))
        check(stamp, chain)
    except (OSError, ValueError):
        raise LaunchError("STATE_PERMISSIONS", "Проверьте родительские каталоги и право создания личного каталога.") from None

    def verify():
        try:
            if (target() != path or os.getuid() != uid or _launch_policy() != policy
                    or os.environ.get("STRATBOX_STATE_DIRECTORY") != requested or Path.home() != home
                    or _chain(path) != chain or _identity(path.lstat()) != stamp):
                raise ValueError
        except (OSError, ValueError, RuntimeError):
            raise LaunchError("STATE_CHANGED", "Рабочий каталог или политика изменились. Перезапустите ядро.") from None
        if _binding != binding:
            raise _changed()
        if binding and binding[0]:
            _check_bound(binding)

    verify()
    return path, verify

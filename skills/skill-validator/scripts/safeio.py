"""Bounded, read-only package inspection and canonical identity (POSIX)."""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import stat
import struct
import unicodedata

MAX_FILES = 4096
MAX_ENTRIES = 8192
MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_DEPTH = 32
MAX_PATH = 1024


class UnsafePackage(ValueError):
    """Prohibited input or path under the supported package profile."""


class InspectionUnavailable(UnsafePackage):
    """Observation refused, unsupported, resource-bounded or unstable; not proof of a defect."""


def component(name):
    if (not name or name in (".", "..") or "/" in name or "\\" in name
            or ":" in name or any(ord(c) < 32 or ord(c) == 127 for c in name)
            or unicodedata.normalize("NFC", name) != name):
        raise UnsafePackage("Unsupported path component")
    try:
        name.encode("utf-8", "strict")
    except UnicodeError as exc:
        raise UnsafePackage("Unsupported filename encoding") from exc
    return name


def absolute(path):
    raw = os.fspath(path)
    if not isinstance(raw, str) or "\x00" in raw or ".." in raw.split(os.sep):
        raise UnsafePackage("Invalid or traversing input path")
    return Path(os.path.abspath(raw))


def directory_flags():
    if (os.name != "posix" or not hasattr(os, "O_NOFOLLOW")
            or not hasattr(os, "O_DIRECTORY")
            or os.open not in os.supports_dir_fd
            or os.scandir not in os.supports_fd
            or os.stat not in os.supports_dir_fd):
        raise InspectionUnavailable("Required safe directory traversal unavailable")
    return os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def open_directory(path):
    path = absolute(path)
    flags = directory_flags()
    fd = os.open("/", flags)
    try:
        for part in path.parts[1:]:
            next_fd = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def stamp(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns)


def read_regular(parent_fd, name, limit, expected=None):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags, dir_fd=parent_fd)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise UnsafePackage("Prohibited nonregular or multiply-linked file")
        if before.st_size > limit:
            raise InspectionUnavailable("File exceeds byte limit")
        if expected is not None and stamp(before) != stamp(expected):
            raise InspectionUnavailable("File changed before observation")
        chunks = []
        size = 0
        while True:
            chunk = os.read(fd, min(65536, limit + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise InspectionUnavailable("File exceeds byte limit")
            chunks.append(chunk)
        if size != before.st_size or stamp(before) != stamp(os.fstat(fd)):
            raise InspectionUnavailable("File changed during inspection")
        return b"".join(chunks)
    finally:
        os.close(fd)


@dataclass
class Inventory:
    root: Path
    files: dict
    directories: set
    sha256: str
    byte_count: int

    def identity(self, name=None, version=None):
        return dict(schema_version="1.0.0", algorithm="sef-package-sha256-v1",
                    name=name, version=version, sha256=self.sha256,
                    file_count=len(self.files), byte_count=self.byte_count)


def content_digest(files):
    h = hashlib.sha256(b"SEF-PACKAGE-ID-v1\x00")
    for path in sorted(files, key=lambda p: p.encode("utf-8")):
        key = path.encode("utf-8")
        raw = files[path]
        h.update(struct.pack(">Q", len(key)))
        h.update(key)
        h.update(struct.pack(">Q", len(raw)))
        h.update(raw)
    return h.hexdigest()


def inventory(path):
    root = absolute(path)
    root_fd = open_directory(root)
    files, directories, seen = {}, set(), set()
    total = entries = 0
    dev = os.fstat(root_fd).st_dev

    def visit(fd, prefix, depth):
        nonlocal total, entries
        if depth > MAX_DEPTH:
            raise InspectionUnavailable("Package depth limit exceeded")
        before = os.fstat(fd)
        with os.scandir(fd) as items:
            for item in items:
                name = component(item.name)
                rel = prefix + name
                entries += 1
                if entries > MAX_ENTRIES or len(rel.encode("utf-8")) > MAX_PATH:
                    raise InspectionUnavailable("Package entry/path limit exceeded")
                folded = unicodedata.normalize("NFC", rel.casefold())
                if folded in seen:
                    raise UnsafePackage("Case-fold path collision")
                seen.add(folded)
                s = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if s.st_dev != dev:
                    raise InspectionUnavailable("Mount crossing")
                if stat.S_ISDIR(s.st_mode):
                    child = os.open(name, directory_flags(), dir_fd=fd)
                    try:
                        if stamp(s) != stamp(os.fstat(child)):
                            raise InspectionUnavailable("Directory changed during open")
                        directories.add(rel)
                        visit(child, rel + "/", depth + 1)
                    finally:
                        os.close(child)
                elif stat.S_ISREG(s.st_mode):
                    if len(files) >= MAX_FILES:
                        raise InspectionUnavailable("File count limit exceeded")
                    raw = read_regular(fd, name, min(MAX_FILE, MAX_TOTAL - total), s)
                    total += len(raw)
                    files[rel] = raw
                else:
                    raise UnsafePackage("Symlink or special entry rejected")
                if stamp(s) != stamp(os.stat(name, dir_fd=fd, follow_symlinks=False)):
                    raise InspectionUnavailable("Entry changed during inspection")
        if stamp(before) != stamp(os.fstat(fd)):
            raise InspectionUnavailable("Directory changed during inspection")

    try:
        visit(root_fd, "", 0)
        other = open_directory(root)
        try:
            if stamp(os.fstat(root_fd)) != stamp(os.fstat(other)):
                raise InspectionUnavailable("Root changed during inspection")
        finally:
            os.close(other)
    finally:
        os.close(root_fd)
    # Directory evidence must be derived solely from hashed files. Empty
    # directories are inspected for safety but do not change decision evidence.
    bound_dirs = {"/".join(parts[:i]) for path in files
                  for parts in [path.split("/")] for i in range(1, len(parts))}
    return Inventory(root, files, bound_dirs, content_digest(files), total)


def read_input(path, limit=MAX_FILE):
    p = absolute(path)
    fd = open_directory(p.parent)
    try:
        return read_regular(fd, p.name, limit)
    finally:
        os.close(fd)


def outside(path, package):
    path, package = absolute(path), absolute(package)
    if path == package or path.is_relative_to(package):
        raise UnsafePackage("Operational output must be outside the package")
    return path


def write_new_directory(path, package, files):
    """Create only a new external directory, with exclusive fixed-name files."""
    path = outside(path, package)
    parent = open_directory(path.parent)
    try:
        os.mkdir(path.name, mode=0o700, dir_fd=parent)
        fd = os.open(path.name, directory_flags(), dir_fd=parent)
        try:
            for name, raw in files.items():
                component(name)
                out = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                              os.O_NOFOLLOW, 0o600, dir_fd=fd)
                with os.fdopen(out, "wb") as f:
                    f.write(raw)
        finally:
            os.close(fd)
    finally:
        os.close(parent)

"""Banco local em JSON com a mesma API mínima do Firestore (collection/document/where/stream).

Usado só quando não há credenciais do Firebase (desenvolvimento e testes).
"""
import json
import os
import threading

_lock = threading.Lock()


class _Snap:
    def __init__(self, id_, data):
        self.id, self._d = id_, data

    @property
    def exists(self):
        return self._d is not None

    def to_dict(self):
        return dict(self._d) if self._d is not None else None


class _Doc:
    def __init__(self, db, col, id_):
        self.db, self.col, self.id = db, col, id_

    def set(self, data):
        self.db._mut(lambda d: d.setdefault(self.col, {}).__setitem__(self.id, dict(data)))

    def update(self, data):
        self.db._mut(lambda d: d.setdefault(self.col, {}).setdefault(self.id, {}).update(data))

    def get(self):
        return _Snap(self.id, self.db._read().get(self.col, {}).get(self.id))


class _Query:
    def __init__(self, db, col, filtros=()):
        self.db, self.col, self.filtros = db, col, tuple(filtros)

    def where(self, campo, op, valor):
        assert op == "==", "LocalDB só suporta =="
        return _Query(self.db, self.col, self.filtros + ((campo, valor),))

    def stream(self):
        for id_, d in self.db._read().get(self.col, {}).items():
            if all(d.get(c) == v for c, v in self.filtros):
                yield _Snap(id_, d)


class _Col(_Query):
    def document(self, id_):
        return _Doc(self.db, self.col, id_)


class LocalDB:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def _read(self):
        if not os.path.exists(self.path):
            return {}
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def _mut(self, fn):
        with _lock:
            d = self._read()
            fn(d)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)

    def collection(self, nome):
        return _Col(self, nome)

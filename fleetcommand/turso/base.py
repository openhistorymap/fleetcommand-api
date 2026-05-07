"""Django backend that points the sqlite3 wrapper at the native libsql driver.

Engine path: `fleetcommand.turso`. Settings example:

    DATABASES = {
        "default": {
            "ENGINE": "fleetcommand.turso",
            "NAME": "libsql://your-db.turso.io",
            "OPTIONS": {
                "auth_token": "...",
                # optional embedded-replica mode:
                # "sync_url": "libsql://your-db.turso.io",
                # "sync_interval": 60.0,
            },
        }
    }
"""
from collections.abc import Mapping
from itertools import tee

from django.db.backends.sqlite3 import base as sqlite3_base
from django.utils.asyncio import async_unsafe

from . import _dbapi as _Database
from .features import DatabaseFeatures

_FORMAT_QMARK_REGEX = sqlite3_base.FORMAT_QMARK_REGEX


class _LibsqlCursorWrapper:
    """Composition wrapper around libsql.Cursor.

    Django's sqlite3 backend installs SQLiteCursorWrapper as a Cursor *factory*
    (`connection.cursor(factory=SQLiteCursorWrapper)`), but libsql's
    Connection.cursor() takes no kwargs. We instead wrap by composition and
    perform the same %s -> ? / %(name)s -> :name placeholder translation at
    execute() time.
    """

    def __init__(self, real_cursor):
        self._cursor = real_cursor

    def execute(self, query, params=None):
        if params is None:
            return self._cursor.execute(self._convert(query))
        param_names = list(params) if isinstance(params, Mapping) else None
        return self._cursor.execute(self._convert(query, param_names), params)

    def executemany(self, query, param_list):
        peekable, param_list = tee(iter(param_list))
        if (sample := next(peekable, None)) and isinstance(sample, Mapping):
            param_names = list(sample)
        else:
            param_names = None
        return self._cursor.executemany(self._convert(query, param_names), param_list)

    @staticmethod
    def _convert(query, param_names=None):
        if param_names is None:
            return _FORMAT_QMARK_REGEX.sub("?", query).replace("%%", "%")
        return query % {name: f":{name}" for name in param_names}

    def __iter__(self):
        return iter(self._cursor)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def __getattr__(self, name):
        return getattr(self._cursor, name)


class DatabaseWrapper(sqlite3_base.DatabaseWrapper):
    Database = _Database
    features_class = DatabaseFeatures
    vendor = "libsql"
    display_name = "Turso/libSQL"

    @async_unsafe
    def get_new_connection(self, conn_params):
        # Django's sqlite3 backend uses a module-level `Database` symbol,
        # so we override here to actually route through our libsql shim.
        # User-defined SQL functions (register_functions) are skipped:
        # libsql's connection doesn't expose create_function and Django's
        # sqlite3 helpers (LIKE/REGEXP/etc.) aren't needed because libsql
        # ships them natively.
        conn = self.Database.connect(**conn_params)
        conn.execute("PRAGMA foreign_keys = ON")
        for init_command in self.init_commands:
            if init_command := init_command.strip():
                conn.execute(init_command)
        return conn

    def _set_autocommit(self, autocommit):
        # libsql's Connection has a writable `autocommit` attribute;
        # `isolation_level` is read-only (the parent's sqlite3
        # implementation tries to write it and fails on libsql).
        with self.wrap_database_errors:
            self.connection.autocommit = bool(autocommit)

    def create_cursor(self, name=None):
        # Parent installs SQLiteCursorWrapper as a Cursor factory via
        # `connection.cursor(factory=...)`; libsql.Connection.cursor()
        # takes no kwargs, so wrap by composition instead.
        return _LibsqlCursorWrapper(self.connection.cursor())

"""DB-API shim that backs Django's sqlite3 backend with the native libsql driver.

Django's sqlite3 backend introspects module-level names off `Database`
(constants, registry helpers, exception classes). The native `libsql`
package only exposes `connect`, `Connection`, `Cursor`, `Error`. We
re-export the rest from stdlib sqlite3 and translate libsql's
underscore-prefixed connect kwargs.
"""
import sqlite3

import libsql as _libsql

# Constants Django reads off Database at class-attr time.
PARSE_DECLTYPES = sqlite3.PARSE_DECLTYPES
PARSE_COLNAMES = sqlite3.PARSE_COLNAMES

# Type adapter / converter registry helpers. libsql doesn't apply
# per-column converters (it has no detect_types); these calls become
# effective no-ops for libsql connections, which is fine because Django
# also runs its own datetime/date/time conversion in
# DatabaseOperations.get_db_converters at the ORM layer.
register_converter = sqlite3.register_converter
register_adapter = sqlite3.register_adapter

sqlite_version = sqlite3.sqlite_version
sqlite_version_info = sqlite3.sqlite_version_info

# Exception hierarchy — Django's DatabaseErrorWrapper looks these up by
# name on Database. libsql currently raises stdlib exceptions
# (ValueError, etc.) rather than these, so error wrapping is best-effort,
# but having the names present keeps Django's introspection happy.
Warning = sqlite3.Warning
Error = sqlite3.Error
InterfaceError = sqlite3.InterfaceError
DatabaseError = sqlite3.DatabaseError
DataError = sqlite3.DataError
OperationalError = sqlite3.OperationalError
IntegrityError = sqlite3.IntegrityError
InternalError = sqlite3.InternalError
ProgrammingError = sqlite3.ProgrammingError
NotSupportedError = sqlite3.NotSupportedError


def connect(database, **kwargs):
    # sqlite3 names -> libsql names
    if "check_same_thread" in kwargs:
        kwargs["_check_same_thread"] = kwargs.pop("check_same_thread")
    if "uri" in kwargs:
        kwargs["_uri"] = kwargs.pop("uri")
    # Per-column declared-type dispatch isn't supported by libsql.
    kwargs.pop("detect_types", None)
    return _libsql.connect(database, **kwargs)

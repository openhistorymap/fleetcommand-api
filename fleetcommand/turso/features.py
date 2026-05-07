from django.db.backends.sqlite3 import features as sqlite3_features


class DatabaseFeatures(sqlite3_features.DatabaseFeatures):
    @property
    def max_query_params(self):
        # libsql doesn't expose Connection.getlimit(). Return the modern
        # SQLite default for SQLITE_LIMIT_VARIABLE_NUMBER. Django uses this
        # to chunk large IN(...) / bulk_create batches.
        return 32766

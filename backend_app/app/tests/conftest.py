"""Disable GeoAlchemy2 column expression wrapping for SQLite tests.

GeoAlchemy2 Geometry columns emit ``AsEWKB(col)`` on SELECT, which SQLite does
not support. In tests we map geometry to plain Text columns, but the route code
still imports the real models. We monkey-patch GeoAlchemy2 so its types behave
like the underlying storage column when running against SQLite.
"""
import geoalchemy2.types


_original_init = geoalchemy2.types._GISType.__init__


def _patched_init(self, *args, **kwargs):
    _original_init(self, *args, **kwargs)
    self.column_expression = lambda col: col
    self.result_processor = lambda dialect, coltype: None


geoalchemy2.types._GISType.__init__ = _patched_init
geoalchemy2.types.Geometry = type(
    "Geometry",
    (geoalchemy2.types._GISType,),
    {
        "name": "geometry",
        "column_expression": lambda self, col: col,
        "result_processor": lambda self, dialect, coltype: None,
    },
)
geoalchemy2.types.Geography = type(
    "Geography",
    (geoalchemy2.types._GISType,),
    {
        "name": "geography",
        "column_expression": lambda self, col: col,
        "result_processor": lambda self, dialect, coltype: None,
    },
)


# Patch asyncpg exceptions so importing the asyncpg dialect in tests (used by
# SQLAlchemy when reflecting the real app models) does not require a live PG.
import asyncpg

class _FakeError(asyncpg.exceptions._base.PostgresError):
    pass

asyncpg.exceptions._base.PostgresError = _FakeError
asyncpg.exceptions.PostgresError = _FakeError
asyncpg.exceptions.InvalidParameterValue = _FakeError
asyncpg.exceptions.SyntaxOrAccessError = _FakeError
asyncpg.exceptions.InterfaceError = _FakeError
asyncpg.exceptions.InternalServerError = _FakeError
asyncpg.exceptions.NotNullViolationError = _FakeError
asyncpg.exceptions.IntegrityConstraintViolationError = _FakeError
asyncpg.exceptions.UniqueViolationError = _FakeError
asyncpg.exceptions.ForeignKeyViolationError = _FakeError
asyncpg.exceptions.ConnectionDoesNotExistError = _FakeError
asyncpg.exceptions.TooManyConnectionsError = _FakeError
asyncpg.exceptions.CannotConnectNowError = _FakeError
asyncpg.exceptions.PostgresConnectionError = _FakeError
asyncpg.exceptions.QueryCanceledError = _FakeError
asyncpg.exceptions.IdleInTransactionSessionTimeoutError = _FakeError
asyncpg.exceptions.InvalidTransactionInitiationError = _FakeError
asyncpg.exceptions.DeadlockDetectedError = _FakeError
asyncpg.exceptions.LockNotAvailableError = _FakeError
asyncpg.exceptions.ObjectInUseError = _FakeError
asyncpg.exceptions.DuplicateObjectError = _FakeError
asyncpg.exceptions.DuplicateDatabaseError = _FakeError
asyncpg.exceptions.DuplicateTableError = _FakeError
asyncpg.exceptions.DuplicateColumnError = _FakeError
asyncpg.exceptions.DuplicateAliasError = _FakeError
asyncpg.exceptions.ConfigurationLimitExceededError = _FakeError
asyncpg.exceptions.ProgramLimitExceededError = _FakeError
asyncpg.exceptions.InsufficientPrivilegeError = _FakeError
asyncpg.exceptions.CardinalityViolationError = _FakeError
asyncpg.exceptions.DataException = _FakeError
asyncpg.exceptions.TransactionRollbackError = _FakeError
asyncpg.exceptions.TransactionCommitError = _FakeError
asyncpg.exceptions.SerializationError = _FakeError
asyncpg.exceptions.ReadOnlySQLTransactionError = _FakeError
asyncpg.exceptions.FeatureNotSupportedError = _FakeError
asyncpg.exceptions.InvalidDatetimeFormatError = _FakeError
asyncpg.exceptions.DatetimeFieldOverflowError = _FakeError
asyncpg.exceptions.NumericValueOutOfRangeError = _FakeError
asyncpg.exceptions.StringDataRightTruncationError = _FakeError
asyncpg.exceptions.InvalidTextRepresentationError = _FakeError
asyncpg.exceptions.UndefinedColumnError = _FakeError
asyncpg.exceptions.UndefinedTableError = _FakeError
asyncpg.exceptions.UndefinedFunctionError = _FakeError
asyncpg.exceptions.UndefinedParameterError = _FakeError
asyncpg.exceptions.InsufficientResourcesError = _FakeError
asyncpg.exceptions.DiskFullError = _FakeError
asyncpg.exceptions.OutOfMemoryError = _FakeError
asyncpg.exceptions.AdminShutdownError = _FakeError
asyncpg.exceptions.CrashShutdownError = _FakeError
asyncpg.exceptions.IdleSessionTimeoutError = _FakeError
asyncpg.exceptions.InternalClientError = _FakeError
asyncpg.exceptions.ProtocolError = _FakeError
asyncpg.exceptions.NoActiveSQLTransactionError = _FakeError
asyncpg.exceptions.InvalidTransactionStateError = _FakeError
asyncpg.exceptions.IOError = _FakeError
asyncpg.exceptions.SSPIError = _FakeError
asyncpg.exceptions.ClientCannotConnectError = _FakeError
asyncpg.exceptions.AuthenticationError = _FakeError
asyncpg.exceptions.ClientConfigurationError = _FakeError
asyncpg.exceptions.ClientEncodingError = _FakeError
asyncpg.exceptions.PoolError = _FakeError
asyncpg.exceptions.PoolTimeoutError = _FakeError
asyncpg.exceptions.PoolClosedError = _FakeError
asyncpg.exceptions.AsyncPGError = _FakeError
asyncpg.exceptions.InterfaceWarning = _FakeError
asyncpg.exceptions.ServerParameterStatusResponseError = _FakeError
asyncpg.exceptions.UnknownWarningError = _FakeError
asyncpg.exceptions.PostgresLogMessage = _FakeError
asyncpg.exceptions.TargetServerAttrNotMatchedError = _FakeError
asyncpg.exceptions.InvalidAuthorizationSpecificationError = _FakeError
asyncpg.exceptions.InvalidPasswordMessage = _FakeError
asyncpg.exceptions.InvalidCatalogNameError = _FakeError
asyncpg.exceptions.InvalidSchemaNameError = _FakeError
asyncpg.exceptions.OperationalError = _FakeError
asyncpg.exceptions.UnexpectedMessageError = _FakeError
asyncpg.exceptions.UnsupportedClientFeatureError = _FakeError
asyncpg.exceptions.InvalidSQLStatementNameError = _FakeError
asyncpg.exceptions.InvalidCursorNameError = _FakeError
asyncpg.exceptions.InvalidCursorStateError = _FakeError
asyncpg.exceptions.InvalidDatabaseDefinitionError = _FakeError
asyncpg.exceptions.InvalidTableDefinitionError = _FakeError
asyncpg.exceptions.InvalidColumnReferenceError = _FakeError
asyncpg.exceptions.InvalidColumnDefinitionError = _FakeError
asyncpg.exceptions.ObjectNotInPrerequisiteStateError = _FakeError
asyncpg.exceptions.OperatorInterventionError = _FakeError
asyncpg.exceptions.DependentObjectsStillExistError = _FakeError
asyncpg.exceptions.ExternalRoutineException = _FakeError
asyncpg.exceptions.ExternalRoutineInvocationException = _FakeError
asyncpg.exceptions.SQLRoutineException = _FakeError
asyncpg.exceptions.TransactionTimeoutError = _FakeError
asyncpg.exceptions.LockedAccountError = _FakeError
asyncpg.exceptions.InvalidArgumentError = _FakeError
asyncpg.exceptions.NoDataFoundError = _FakeError
asyncpg.exceptions.SnapshotTooOldError = _FakeError

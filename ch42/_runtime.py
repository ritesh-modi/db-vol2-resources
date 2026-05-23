"""Local fallbacks for the Databricks runtime.

Inside Databricks, `spark` and (for SDP pipelines) `dlt` are injected by
the runtime. When a listing file is imported outside Databricks, this
module supplies drop-in replacements so the import succeeds.

- `spark` is a real local SparkSession (requires `pyspark` installed).
- `dlt` is a no-op shim whose decorators return the wrapped function
  unchanged and whose `read` / `read_stream` helpers fall back to
  `spark.table` / `spark.readStream.table`.
"""

import os as _os_for_connect

if _os_for_connect.environ.get("DATABRICKS_HOST"):
    # Remote: Databricks Connect (Serverless) reaches the workspace
    # that DATABRICKS_HOST / DATABRICKS_TOKEN point at.
    from databricks.connect import DatabricksSession
    spark = DatabricksSession.builder.serverless(True).getOrCreate()
    # Inside Databricks notebooks, `dbutils` is a global injected by the
    # kernel. Outside notebooks (test harness), inject the SDK runtime
    # `dbutils` into builtins so listings can use it as a bare name.
    import builtins as _builtins
    from databricks.sdk.runtime import dbutils as _dbutils
    _builtins.dbutils = _dbutils
    # `df.display()` is a Databricks notebook helper; Databricks Connect
    # doesn't ship it. Alias it to `.show()` so book listings that call
    # `.display()` to render a DataFrame succeed locally.
    try:
        from pyspark.sql.connect.dataframe import DataFrame as _ConnectDF
        if not hasattr(_ConnectDF, "display"):
            _ConnectDF.display = lambda self, *a, **kw: self.show(*a, **kw)
    except Exception:
        pass
    # MLflow tracking and registry URIs are set automatically inside
    # Databricks notebooks but not when running via Databricks Connect.
    # Configure them here so mlflow calls in listings find UC + the
    # workspace tracking server.
    try:
        import mlflow as _mlflow
        _mlflow.set_tracking_uri("databricks")
        _mlflow.set_registry_uri("databricks-uc")
    except Exception:
        pass
else:
    # Offline fallback for syntax checks / docs builds.
    from pyspark.sql import SparkSession
    spark = (
        SparkSession.builder
        .appName("chapter_listing")
        .getOrCreate()
    )
try:
    import dlt  # Databricks-provided inside SDP
except ImportError:
    class _DLT:
        """No-op dlt stub so SDP listings import outside Databricks."""

        @staticmethod
        def table(*args, **kwargs):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def view(*args, **kwargs):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def read(name):
            return spark.table(name)

        @staticmethod
        def read_stream(name):
            return spark.readStream.table(name)

        @staticmethod
        def readStream(name):
            return spark.readStream.table(name)

        @staticmethod
        def expect_or_drop(rule_name, expr):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def expect_or_fail(rule_name, expr):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def expect(rule_name, expr):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def expect_all(*args, **kwargs):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def expect_all_or_drop(*args, **kwargs):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def expect_all_or_fail(*args, **kwargs):
            def decorator(fn):
                return fn
            return decorator

        @staticmethod
        def apply_changes(**kwargs):
            return None

    dlt = _DLT()

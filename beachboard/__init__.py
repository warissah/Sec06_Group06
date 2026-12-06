"""BeachBoard Lite club portal."""

__all__ = ["create_app"]


def __getattr__(name):
    # Load the web app only when it is asked for. Importing it eagerly here made every
    # module in the package, including the diagnostics service, need the app's keys.
    if name == "create_app":
        from .app import create_app

        return create_app
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

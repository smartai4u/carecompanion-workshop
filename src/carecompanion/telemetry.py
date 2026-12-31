"""Send OpenTelemetry traces to Application Insights, visible in the Foundry portal."""

from __future__ import annotations

from .config import settings


def enable_tracing(capture_content: bool = False) -> bool:
    """Returns False when no connection string is configured.

    capture_content records prompts and answers in traces. Leave it off for anything
    that could contain real patient data.
    """
    connection = settings().app_insights_connection_string
    if not connection:
        return False
    from agent_framework.observability import enable_instrumentation
    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor(connection_string=connection)
    enable_instrumentation(enable_sensitive_data=capture_content)
    return True

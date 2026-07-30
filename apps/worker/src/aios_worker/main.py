"""Worker composition root and process entry point."""

import asyncio
import logging
import signal
from collections.abc import Sequence

from aios_observability.build import BuildMetadata
from aios_observability.logging import configure_logging, log_event
from aios_worker.config import WorkerSettings
from aios_worker.context import WorkerContext
from aios_worker.runtime import WorkerComponent, WorkerRuntime
from aios_worker.shutdown import ShutdownSignal

logger = logging.getLogger(__name__)


async def serve(
    *,
    settings: WorkerSettings | None = None,
    components: Sequence[WorkerComponent] = (),
    shutdown_signal: ShutdownSignal | None = None,
) -> WorkerRuntime:
    """Compose and run a worker until shutdown."""
    resolved_settings = settings or WorkerSettings()
    resolved_shutdown = shutdown_signal or ShutdownSignal()
    context = WorkerContext.create(resolved_settings)
    runtime = WorkerRuntime(
        settings=resolved_settings,
        context=context,
        shutdown_signal=resolved_shutdown,
        components=components,
    )
    event_loop = asyncio.get_running_loop()
    installed_signals: list[signal.Signals] = []

    for process_signal in (signal.SIGINT, signal.SIGTERM):
        try:
            event_loop.add_signal_handler(
                process_signal,
                resolved_shutdown.request,
                process_signal.name.lower(),
            )
        except NotImplementedError:
            continue
        installed_signals.append(process_signal)

    log_event(
        logger,
        logging.INFO,
        "worker.starting",
        correlation_id=str(context.instance_id),
        details={
            **context.as_log_context(),
            "build": BuildMetadata.collect_from_environment(
                service=context.service,
                version=context.version,
            ).as_dict(),
        },
    )
    try:
        await runtime.run()
    finally:
        for process_signal in installed_signals:
            event_loop.remove_signal_handler(process_signal)
        log_event(
            logger,
            logging.INFO,
            "worker.stopped",
            correlation_id=str(context.instance_id),
            outcome=("success" if runtime.lifecycle.state.value == "stopped" else "failure"),
            details={
                **context.as_log_context(),
                "worker_state": runtime.lifecycle.state.value,
            },
        )
    return runtime


def run() -> None:
    """Run the worker process with validated settings."""
    settings = WorkerSettings()
    configure_logging(service=settings.worker_name, level=settings.log_level)
    asyncio.run(serve(settings=settings))

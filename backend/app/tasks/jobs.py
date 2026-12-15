import asyncio
from pathlib import Path
from watchfiles import awatch
import shutil

from ..processing import candump
from ..core.settings import settings
from ..reports import figures, reports

can_analyzer = candump.Analyzer()
semaphore = asyncio.Semaphore(1)
staged_files = set()
processing_tasks = set()


async def watcher():
    async for changes in awatch(settings.CAN_STAGING_PATH):
        for change, path in changes:
            if path.endswith(".log") and Path(path).is_file():
                if path not in staged_files:
                    staged_files.add(path)
                    task = asyncio.create_task(handle_file(path))
                    processing_tasks.add(task)
                    task.add_done_callback(processing_tasks.discard)


def generate_reports(log: str):
    can_analyzer.decode(log)

    filename = Path(log).stem.replace("candump", "FE14")

    can_analyzer.data.to_csv(
        Path(settings.CAN_PROCESSED_PATH) / f"{filename}.csv",
        index=False
    )

    time_window = can_analyzer.get_time_window()
    bus_summary = can_analyzer.df_bus_summary()
    signal_quality = can_analyzer.df_signal_quality()
    vehicle_states = can_analyzer.df_vehicle_states()

    figs = [
        figures.plot_busloads(
            can_analyzer.df_busloads(),
            time_window
        ),

        figures.plot_bus_summary(
            bus_summary,
            time_window
        ),

        figures.table_bus_summary(
            bus_summary,
            time_window
        ),

        figures.plot_signal_quality(
            signal_quality,
            time_window
        ),

        figures.table_signal_quality(
            signal_quality,
            time_window
        ),

        figures.plot_vehicle_states(
            vehicle_states,
            time_window
        ),

        figures.table_vehicle_states(
            vehicle_states,
            time_window
        )
    ]

    html_path = Path(settings.CAN_REPORTS_PATH) / f"{filename}.html"

    html_path.write_text(
        reports.report_html(figs),
        encoding="utf-8"
    )

    shutil.move(
        log,
        Path(settings.CAN_RAW_PATH) / Path(log).name
    )


async def handle_file(path: str):
    try:
        async with semaphore:
            loop = asyncio.get_running_loop()

            await loop.run_in_executor(
                None,
                generate_reports,
                path
            )

    except Exception as e:
        print(f"Failed to process {path}: {e}")

    finally:
        staged_files.discard(path)
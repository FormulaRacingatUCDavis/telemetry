import can
import cantools
import os
from pathlib import Path
from ..core.settings import settings
import pandas as pd


class Analyzer:
    def __init__(self):
        """
        Decodes CANDump logs and handles data preprocessing
        """
        self.data = None
        self.frames = None
        self.dbs = []
        self.failed = set()

        for dbc_path in Path(settings.DBC_DIR).glob("*.dbc"):
            self.dbs.append(cantools.db.load_file(dbc_path))

    def decode(self, path: str):
        messages = []
        frames = []
        signals = set()
        failed = set()

        log = os.path.basename(path)
        print(f'[LOG PARSER] Parsing {log}...')

        with can.LogReader(path) as reader:
            for msg in reader:

                frames.append({
                    "Timestamp": msg.timestamp,
                    "Channel": msg.channel,
                    "ID": msg.arbitration_id,
                    "DLC": msg.dlc,
                    "Extended": msg.is_extended_id,
                    "Remote": msg.is_remote_frame,
                    "Error": msg.is_error_frame,
                    "FD": msg.is_fd,
                    "Data": bytes(msg.data),
                    "Source": "Unknown"
                })

                message = None

                for db in self.dbs:
                    try:
                        message = db.get_message_by_frame_id(
                            msg.arbitration_id
                        )
                        break
                    except KeyError:
                        continue

                if message is None:
                    print(
                        f'[LOG PARSER] >> Unrecognized ID '
                        f'{msg.arbitration_id:X} at timestamp: '
                        f'{msg.timestamp}'
                    )
                    failed.add(msg.arbitration_id)
                    continue

                frames[-1]["Source"] = (
                    message.senders[0]
                    if message.senders else "Unknown"
                )

                try:
                    decoded = message.decode(msg.data)

                except (
                    ValueError,
                    cantools.database.DecodeError
                ) as e:
                    print(
                        f'[LOG PARSER] >> Failed to decode '
                        f'{msg.arbitration_id:X}: {e}'
                    )
                    continue

                messages.append((
                    msg.timestamp,
                    message.senders[0]
                    if message.senders else "Unknown",
                    f'{msg.arbitration_id:X}',
                    message.name,
                    decoded
                ))

                for signal in message.signals:
                    signals.add(signal.name)

        signals_list = sorted(signals)
        data = []

        for timestamp, source, id, msg_name, decoded in messages:
            msg = {
                "Timestamp": timestamp,
                "Source": source,
                "ID": id,
                "Message": msg_name,
            }

            msg.update(decoded)
            data.append(msg)

        self.data = pd.DataFrame(
            data,
            columns=[
                "Timestamp",
                "Source",
                "ID",
                "Message"
            ] + signals_list
        )

        self.frames = pd.DataFrame(frames)
        self.failed = failed

    def get_time_window(self):
        """
        Returns the recording start, end, and duration
        """
        if self.frames is None or self.frames.empty:
            return None

        start = self.frames["Timestamp"].min()
        end = self.frames["Timestamp"].max()

        return {
            "start": start,
            "end": end,
            "duration": end - start
        }

    def df_busloads(
        self,
        bitrates=None,
        interval=1.0,
        stuffing=True
    ):
        """
        Calculates Classical CAN bus utilization over time
        """
        if bitrates is None:
            bitrates = {
                settings.PCAN_INTERFACE: 500000,
                settings.TCAN_INTERFACE: 500000
            }

        if interval <= 0 or any(
            rate <= 0 for rate in bitrates.values()
        ):
            raise ValueError(
                "Interval and bitrates must be positive"
            )

        if self.frames is None or self.frames.empty:
            return pd.DataFrame(
                columns=[
                    "Elapsed Time [s]"
                ] + list(bitrates) + ["Timestamp"]
            )

        df = self.frames.copy()

        start = df["Timestamp"].min()
        end = df["Timestamp"].max()

        df = df[~df["Error"] & ~df["FD"]].copy()

        payload = df["DLC"].where(~df["Remote"], 0)

        if stuffing:
            df["Bits"] = (
                55 + 25 * df["Extended"].astype(int)
                + 10 * payload
            )
        else:
            df["Bits"] = (
                47 + 20 * df["Extended"].astype(int)
                + 8 * payload
            )

        df["Window"] = (
            (df["Timestamp"] - start) / interval
        ).astype(int)

        loads = (
            df.groupby(["Window", "Channel"])["Bits"]
            .sum()
            .unstack(fill_value=0)
        )

        loads = loads.reindex(
            index=range(
                int((end - start) / interval) + 1
            ),
            columns=list(bitrates),
            fill_value=0
        )

        for channel, bitrate in bitrates.items():
            loads[channel] = (
                loads[channel] / (bitrate * interval) * 100
            )

        loads.index = loads.index * interval
        loads.index.name = "Elapsed Time [s]"

        loads = loads.reset_index()

        loads["Timestamp"] = (
            start + loads["Elapsed Time [s]"]
        )

        return loads

    def df_bus_summary(self):
        """
        Calculates CAN bus network statistics
        """
        columns = [
            "Channel",
            "ID",
            "Source",
            "Frequency [Hz]",
            "Count",
            "Jitter [s]"
        ]

        if self.frames is None or self.frames.empty:
            return pd.DataFrame(columns=columns)

        df = self.frames[~self.frames["Error"]].copy()
        df = df.sort_values("Timestamp")

        summary = []

        for (channel, id, extended), group in df.groupby(
            ["Channel", "ID", "Extended"]
        ):
            intervals = group["Timestamp"].diff().dropna()

            mean_interval = intervals.mean()

            frequency = (
                1 / mean_interval
                if mean_interval > 0 else None
            )

            jitter = (
                intervals.std(ddof=0)
                if len(intervals) > 1 else None
            )

            summary.append({
                "Channel": channel,
                "ID": (
                    f"0x{id:08X}" if extended
                    else f"0x{id:03X}"
                ),
                "Source": group["Source"].iloc[0],
                "Frequency [Hz]": frequency,
                "Count": len(group),
                "Jitter [s]": jitter
            })

        return pd.DataFrame(summary, columns=columns)

    def df_signal_quality(self):
        """
        Calculates signal availability and data quality statistics
        """
        columns = [
            "Signal",
            "Samples",
            "Frequency [Hz]",
            "Min",
            "Max",
            "Mean",
            "Std",
            "Max Gap [s]",
            "Status"
        ]

        if self.data is None or self.data.empty:
            return pd.DataFrame(columns=columns)

        metadata = [
            "Timestamp",
            "Source",
            "ID",
            "Message"
        ]

        summary = []

        for signal in self.data.columns:
            if signal in metadata:
                continue

            df = (
                self.data[["Timestamp", signal]]
                .dropna()
                .sort_values("Timestamp")
            )

            values = df[signal].map(
                lambda value: getattr(value, "value", value)
            )

            numeric = pd.to_numeric(
                values, errors="coerce"
            ).replace(
                [float("inf"), float("-inf")],
                float("nan")
            )

            intervals = df["Timestamp"].diff().dropna()
            mean_interval = intervals.mean()

            if values.empty:
                status = "Unavailable"
            elif values.nunique() == 1:
                status = "Constant"
            else:
                status = "Variable"

            summary.append({
                "Signal": signal,
                "Samples": len(values),
                "Frequency [Hz]": (
                    1 / mean_interval
                    if mean_interval > 0 else None
                ),
                "Min": numeric.min(),
                "Max": numeric.max(),
                "Mean": numeric.mean(),
                "Std": numeric.std(ddof=0),
                "Max Gap [s]": intervals.max(),
                "Status": status
            })

        return pd.DataFrame(summary, columns=columns)

    def df_vehicle_states(self):
        """
        Summarizes consecutive Dashboard_State observations.

        A new interval is created only when the state changes.

        Duration is the difference between the first and last
        received messages reporting that consecutive state.
        """
        columns = [
            "Timestamp",
            "Start [s]",
            "End [s]",
            "Duration [s]",
            "Previous State",
            "State",
            "Code",
            "Fault",
            "Event"
        ]

        if (
            self.data is None
            or self.data.empty
            or "Dashboard_State" not in self.data.columns
        ):
            return pd.DataFrame(columns=columns)

        time_window = self.get_time_window()

        if time_window is None:
            return pd.DataFrame(columns=columns)

        start = time_window["start"]

        df = (
            self.data.loc[
                (self.data["ID"] == "766") &
                (self.data["Source"] == "Dashboard"),
                ["Timestamp", "Dashboard_State"]
            ]
            .dropna()
            .sort_values("Timestamp", kind="stable")
            .copy()
        )

        if df.empty:
            return pd.DataFrame(columns=columns)

        # Extract numerical state code
        df["Code"] = df["Dashboard_State"].map(
            lambda value: int(
                getattr(value, "value", value)
            )
        )

        # Preserve decoded DBC state name
        df["State"] = df["Dashboard_State"].map(
            lambda value: (
                str(value)
                if hasattr(value, "value")
                else f"UNKNOWN (0x{int(value):02X})"
            )
        )

        # Create a new group only when the state changes
        df["Group"] = (
            df["Code"].ne(df["Code"].shift())
        ).cumsum()

        states = []
        previous_state = "—"

        for _, group in df.groupby("Group", sort=False):
            first = group.iloc[0]
            last = group.iloc[-1]

            code = int(first["Code"])
            state = first["State"]

            begin = first["Timestamp"] - start
            finish = last["Timestamp"] - start

            event = (
                "Initial State"
                if not states
                else "State Change"
            )

            states.append({
                "Timestamp": first["Timestamp"],
                "Start [s]": begin,
                "End [s]": finish,
                "Duration [s]": finish - begin,
                "Previous State": previous_state,
                "State": state,
                "Code": code,
                "Fault": bool(code & 0x80),
                "Event": event
            })

            previous_state = state

        return pd.DataFrame(states, columns=columns)
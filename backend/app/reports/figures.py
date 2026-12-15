import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import pandas as pd
from ..core.settings import settings


def format_title(title, time_window=None, details=None):
    """
    Formats figure titles with recording timestamps and duration
    """
    subtitle = []

    if time_window is not None:
        start = pd.to_datetime(
            time_window["start"], unit="s", utc=True
        ).tz_convert("America/Los_Angeles")

        end = pd.to_datetime(
            time_window["end"], unit="s", utc=True
        ).tz_convert("America/Los_Angeles")

        start_text = start.strftime("%Y-%m-%d %H:%M:%S %Z")

        if start.date() == end.date():
            end_text = end.strftime("%H:%M:%S %Z")
        else:
            end_text = end.strftime("%Y-%m-%d %H:%M:%S %Z")

        duration = time_window["duration"]

        subtitle.append(
            f"{start_text} — {end_text} | "
            f"Duration: {duration:.2f} s"
        )
    else:
        subtitle.append("No recording timestamps available")

    if details:
        subtitle.append(details)

    return title + "<br><sup>" + "<br>".join(subtitle) + "</sup>"


def empty_figure(title, time_window=None):
    """
    Generates a placeholder for unavailable data
    """
    fig = go.Figure()

    fig.add_annotation(
        text="No Available Data",
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=15, color="gray")
    )

    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)

    fig.update_layout(
        title=format_title(title, time_window),
        template="plotly_white",
        height=250,
        margin=dict(t=100, b=20, l=20, r=20)
    )

    return fig


def format_column(series, decimals=3):
    """
    Formats numeric table values
    """
    return (
        pd.to_numeric(series, errors="coerce")
        .round(decimals)
        .astype(object)
        .fillna("N/A")
    )


def format_bus_summary(df):
    """
    Prepares CAN network statistics for presentation
    """
    df = df.copy()

    df["Channel"] = df["Channel"].replace({
        settings.PCAN_INTERFACE: "PCAN",
        settings.TCAN_INTERFACE: "TCAN",
        settings.ECAN_INTERFACE: "ECAN"
    })

    df["Frequency [Hz]"] = pd.to_numeric(
        df["Frequency [Hz]"], errors="coerce"
    )

    df["Jitter [s]"] = pd.to_numeric(
        df["Jitter [s]"], errors="coerce"
    )

    total_frames = df["Count"].sum()

    df["Traffic [%]"] = (
        df["Count"] / total_frames * 100
        if total_frames > 0 else 0.0
    )

    df["Period [ms]"] = (
        1000 / df["Frequency [Hz]"].where(
            df["Frequency [Hz]"] > 0
        )
    )

    df["Jitter [ms]"] = df["Jitter [s]"] * 1000

    df["Relative Jitter [%]"] = (
        df["Jitter [ms]"] / df["Period [ms]"] * 100
    )

    df["Label"] = (
        df["Channel"].astype(str) + " " + df["ID"]
    )

    df = df.sort_values(
        ["Channel", "Count"],
        ascending=[True, False]
    )

    return df


def plot_busloads(df, time_window=None):
    """
    Plots CAN bus loads over time
    """
    if df.empty:
        return empty_figure("CAN Bus Loads", time_window)

    buses = [
        ("PCAN", settings.PCAN_INTERFACE, "#397BC4"),
        ("TCAN", settings.TCAN_INTERFACE, "#219987")
    ]

    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        subplot_titles=[
            f"{name} | Avg: {df[channel].mean():.2f}%"
            f" | Peak: {df[channel].max():.2f}%"
            for name, channel, color in buses
        ]
    )

    timestamps = pd.to_datetime(
        df["Timestamp"], unit="s", utc=True
    ).dt.tz_convert("America/Los_Angeles")

    for col, (name, channel, color) in enumerate(
        buses, start=1
    ):
        fig.add_trace(
            go.Scatter(
                x=df["Elapsed Time [s]"],
                y=df[channel],
                mode="lines",
                name=name,
                line=dict(color=color, width=2),
                fill="tozeroy",
                customdata=timestamps.dt.strftime(
                    "%H:%M:%S %Z"
                ),
                hovertemplate=(
                    f"<b>{name}</b><br>"
                    "Time: %{customdata}<br>"
                    "Elapsed: %{x:.2f} s<br>"
                    "Bus Load: %{y:.2f}%"
                    "<extra></extra>"
                )
            ),
            row=1,
            col=col
        )

        fig.add_hline(
            y=df[channel].mean(),
            line_dash="dot",
            line_color=color,
            annotation_text="Average",
            row=1,
            col=col
        )

        fig.add_hline(
            y=70,
            line_dash="dash",
            line_color="orange",
            annotation_text="70% Reference",
            row=1,
            col=col
        )

    peak = df[
        [channel for _, channel, _ in buses]
    ].max().max()

    fig.update_xaxes(
        title_text="Elapsed Time [s]",
        matches="x"
    )

    fig.update_yaxes(
        title_text="Bus Load [%]",
        range=[0, max(100, peak * 1.05)],
        ticksuffix="%"
    )

    fig.update_layout(
        title=format_title("CAN Bus Loads", time_window),
        template="plotly_white",
        height=450,
        showlegend=False,
        hovermode="x unified",
        margin=dict(t=120, b=60)
    )

    return fig


def plot_bus_summary(df, time_window=None):
    """
    Visualizes CAN bus network statistics
    """
    if df.empty:
        return empty_figure(
            "CAN Bus Network Summary", time_window
        )

    df = format_bus_summary(df)

    total_frames = df["Count"].sum()

    colors = {
        "PCAN": "#397BC4",
        "TCAN": "#219987",
        "ECAN": "#9467BD"
    }

    traffic = df.nlargest(
        10, "Count"
    ).sort_values("Count")

    jitter = (
        df.dropna(subset=["Relative Jitter [%]"])
        .nlargest(10, "Relative Jitter [%]")
        .sort_values("Relative Jitter [%]")
    )

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=(
            "Top 10 CAN IDs by Frame Count",
            "Top 10 CAN IDs by Relative Jitter"
        ),
        horizontal_spacing=0.22
    )

    fig.add_trace(
        go.Bar(
            x=traffic["Count"],
            y=traffic["Label"],
            orientation="h",
            marker_color=[
                colors.get(channel, "#808080")
                for channel in traffic["Channel"]
            ],
            customdata=traffic[["Source", "Traffic [%]"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Source: %{customdata[0]}<br>"
                "Count: %{x}<br>"
                "Frame Share: %{customdata[1]:.2f}%"
                "<extra></extra>"
            )
        ),
        row=1,
        col=1
    )

    fig.add_trace(
        go.Bar(
            x=jitter["Relative Jitter [%]"],
            y=jitter["Label"],
            orientation="h",
            marker_color=[
                colors.get(channel, "#808080")
                for channel in jitter["Channel"]
            ],
            customdata=jitter[
                ["Period [ms]", "Jitter [ms]"]
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Relative Jitter: %{x:.2f}%<br>"
                "Mean Period: %{customdata[0]:.3f} ms<br>"
                "Jitter: %{customdata[1]:.3f} ms"
                "<extra></extra>"
            )
        ),
        row=1,
        col=2
    )

    fig.update_xaxes(
        title_text="Frame Count",
        row=1,
        col=1
    )

    fig.update_xaxes(
        title_text="Relative Jitter [%]",
        ticksuffix="%",
        row=1,
        col=2
    )

    fig.update_yaxes(automargin=True)

    details = (
        f"{total_frames:,} Frames | "
        f"{len(df)} Message Entries | "
        f"{df['Channel'].nunique()} Active Buses"
    )

    fig.update_layout(
        title=format_title(
            "CAN Bus Network Summary",
            time_window,
            details
        ),
        template="plotly_white",
        height=500,
        showlegend=False,
        margin=dict(t=140, b=60, l=100, r=40)
    )

    return fig


def table_bus_summary(df, time_window=None):
    """
    Table of detailed CAN network statistics
    """
    if df.empty:
        return empty_figure(
            "Detailed Network Statistics", time_window
        )

    df = format_bus_summary(df)

    row_colors = [
        "#F0F4F8" if i % 2 == 0 else "#FFFFFF"
        for i in range(len(df))
    ]

    fig = go.Figure(data=[
        go.Table(
            header=dict(
                values=[
                    "Channel",
                    "ID",
                    "Source",
                    "Frequency [Hz]",
                    "Count",
                    "Traffic [%]",
                    "Period [ms]",
                    "Jitter [ms]",
                    "Relative Jitter [%]"
                ],
                fill_color="#263B50",
                font=dict(color="white", size=12),
                align="center",
                height=40
            ),
            cells=dict(
                values=[
                    df["Channel"],
                    df["ID"],
                    df["Source"],
                    format_column(df["Frequency [Hz]"], 2),
                    df["Count"],
                    format_column(df["Traffic [%]"], 2),
                    format_column(df["Period [ms]"], 3),
                    format_column(df["Jitter [ms]"], 3),
                    format_column(df["Relative Jitter [%]"], 2)
                ],
                fill_color=[row_colors] * 9,
                font=dict(color="#263B50", size=12),
                align="center",
                height=28
            )
        )
    ])

    fig.update_layout(
        title=format_title(
            "Detailed Network Statistics", time_window
        ),
        template="plotly_white",
        autosize=True,
        height=max(250, 170 + len(df) * 28),
        margin=dict(t=100, b=20, l=20, r=20)
    )

    return fig


def plot_signal_quality(df, time_window=None):
    """
    Visualizes signal availability and data quality
    """
    if df.empty:
        return empty_figure(
            "Signal Data Quality", time_window
        )

    df = df.copy()

    samples = (
        df.nlargest(15, "Samples")
        .sort_values("Samples")
    )

    status = df["Status"].value_counts()

    colors = {
        "Variable": "#397BC4",
        "Constant": "#E5A33D",
        "Unavailable": "#DC6262"
    }

    fig = make_subplots(
        rows=1,
        cols=2,
        specs=[
            [{"type": "xy"}, {"type": "domain"}]
        ],
        subplot_titles=(
            "Top 15 Signals by Sample Count",
            "Signal Status Distribution"
        ),
        column_widths=[0.60, 0.40],
        horizontal_spacing=0.15
    )

    fig.add_trace(
        go.Bar(
            x=samples["Samples"],
            y=samples["Signal"],
            orientation="h",
            marker_color=[
                colors.get(value, "#808080")
                for value in samples["Status"]
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Samples: %{x:,}"
                "<extra></extra>"
            )
        ),
        row=1,
        col=1
    )

    fig.add_trace(
        go.Pie(
            labels=status.index,
            values=status.values,
            hole=0.5,
            marker=dict(
                colors=[
                    colors.get(value, "#808080")
                    for value in status.index
                ]
            ),
            textinfo="label+percent"
        ),
        row=1,
        col=2
    )

    fig.update_xaxes(
        title_text="Sample Count",
        row=1,
        col=1
    )

    fig.update_yaxes(
        automargin=True,
        row=1,
        col=1
    )

    details = (
        f"{len(df)} Signals | "
        f"{status.get('Variable', 0)} Variable | "
        f"{status.get('Constant', 0)} Constant | "
        f"{status.get('Unavailable', 0)} Unavailable"
    )

    fig.update_layout(
        title=format_title(
            "Signal Data Quality",
            time_window,
            details
        ),
        template="plotly_white",
        height=600,
        showlegend=False,
        margin=dict(t=140, b=60, l=220, r=40)
    )

    return fig


def table_signal_quality(df, time_window=None):
    """
    Table of detailed signal statistics
    """
    if df.empty:
        return empty_figure(
            "Detailed Signal Statistics", time_window
        )

    df = df.copy()

    df = df.sort_values(
        ["Status", "Signal"]
    )

    row_colors = [
        "#F0F4F8" if i % 2 == 0 else "#FFFFFF"
        for i in range(len(df))
    ]

    status_colors = [
        {
            "Variable": "#E5F0FA",
            "Constant": "#FFF1CC",
            "Unavailable": "#FADDDD"
        }.get(value, "#FFFFFF")
        for value in df["Status"]
    ]

    fig = go.Figure(data=[
        go.Table(
            columnwidth=[
                220, 65, 80, 70, 70,
                70, 70, 80, 90
            ],
            header=dict(
                values=[
                    "Signal",
                    "Samples",
                    "Frequency [Hz]",
                    "Min",
                    "Max",
                    "Mean",
                    "Std",
                    "Max Gap [s]",
                    "Status"
                ],
                fill_color="#263B50",
                font=dict(color="white", size=12),
                align="center",
                height=40
            ),
            cells=dict(
                values=[
                    df["Signal"],
                    df["Samples"],
                    format_column(df["Frequency [Hz]"], 2),
                    format_column(df["Min"]),
                    format_column(df["Max"]),
                    format_column(df["Mean"]),
                    format_column(df["Std"]),
                    format_column(df["Max Gap [s]"]),
                    df["Status"]
                ],
                fill_color=[
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    status_colors
                ],
                font=dict(color="#263B50", size=12),
                align=[
                    "left", "center", "center",
                    "center", "center", "center",
                    "center", "center", "center"
                ],
                height=28
            )
        )
    ])

    fig.update_layout(
        title=format_title(
            "Detailed Signal Statistics", time_window
        ),
        template="plotly_white",
        autosize=True,
        height=max(250, 170 + len(df) * 28),
        margin=dict(t=100, b=20, l=20, r=20)
    )

    return fig


def plot_vehicle_states(df, time_window=None):
    """
    Categorical step plot of the last known vehicle state
    """
    if df.empty:
        return empty_figure(
            "Vehicle State Timeline", time_window
        )

    df = df.sort_values(
        "Timestamp", kind="stable"
    ).copy()

    # Plot each state transition
    x = df["Start [s]"].tolist()
    y = df["State"].tolist()

    # Extend the final state to its last observation
    x.append(df["End [s]"].iloc[-1])
    y.append(df["State"].iloc[-1])

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",
            line_shape="hv",
            name="Last Known Vehicle State",
            line=dict(
                color="#397BC4",
                width=2.5
            ),
            marker=dict(size=5),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Elapsed: %{x:.3f} s"
                "<extra></extra>"
            )
        )
    )

    # Highlight the beginning of each fault state
    faults = df[df["Fault"]]

    if not faults.empty:
        fig.add_trace(
            go.Scatter(
                x=faults["Start [s]"],
                y=faults["State"],
                mode="markers",
                name="Fault Observation",
                marker=dict(
                    color="#DC6262",
                    size=9
                ),
                customdata=faults[[
                    "Previous State",
                    "Duration [s]"
                ]],
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Elapsed: %{x:.3f} s<br>"
                    "Previous: %{customdata[0]}<br>"
                    "Observed Duration: "
                    "%{customdata[1]:.3f} s"
                    "<extra></extra>"
                )
            )
        )

    # Order categorical states by numerical code
    order = (
        df.drop_duplicates("Code")
        .sort_values("Code")
    )

    categories = order["State"].tolist()

    # Place STARTUP below LV
    if "STARTUP" in categories:
        categories.remove("STARTUP")
        categories.insert(0, "STARTUP")

    duration = (
        time_window["duration"]
        if time_window is not None
        else df["End [s]"].max()
    )

    transitions = (
        df["Event"] == "State Change"
    ).sum()

    fault_transitions = (
        df["Fault"] &
        (df["Event"] == "State Change")
    ).sum()

    details = (
        f"{transitions} Observed State Changes | "
        f"{fault_transitions} Fault State Transitions | "
        f"{len(faults)} Fault State Intervals"
    )

    fig.update_xaxes(
        title_text="Elapsed Time [s]",
        range=[0, max(duration, 0.001)],
        showgrid=True,
        zeroline=False
    )

    fig.update_yaxes(
        title_text="Vehicle State",
        type="category",
        categoryorder="array",
        categoryarray=categories,
        automargin=True,
        showgrid=True
    )

    fig.update_layout(
        title=format_title(
            "Vehicle State Timeline",
            time_window,
            details
        ),
        template="plotly_white",
        height=max(400, 220 + 30 * len(categories)),
        margin=dict(
            t=120,
            b=100,
            l=120,
            r=30
        ),
        hovermode="closest",
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.20,
            yanchor="top"
        )
    )

    return fig


def table_vehicle_states(df, time_window=None):
    """
    Chronological log of observed vehicle state changes
    """
    if df.empty:
        return empty_figure(
            "Vehicle State Transition Log", time_window
        )

    df = df.sort_values(
        "Timestamp", kind="stable"
    ).copy()

    timestamps = pd.to_datetime(
        df["Timestamp"], unit="s", utc=True
    ).dt.tz_convert("America/Los_Angeles")

    df["Local Time"] = timestamps.dt.strftime(
        "%H:%M:%S.%f"
    ).str[:-3]

    df["Hex Code"] = df["Code"].map(
        lambda code: f"0x{code:02X}"
    )

    df["Status"] = df["Code"].map(
        lambda code: (
            "FAULT" if code & 0x80
            else "NORMAL" if code in (0, 1, 2, 3, 5)
            else "UNKNOWN"
        )
    )

    # Highlight fault states
    row_colors = []

    for i, (_, row) in enumerate(df.iterrows()):

        if row["Fault"]:
            color = "#FADDDD"

        elif row["Status"] == "UNKNOWN":
            color = "#EDE5FA"

        else:
            color = "#F0F4F8" if i % 2 == 0 else "#FFFFFF"

        row_colors.append(color)

    status_colors = [
        {
            "FAULT": "#F5B7B7",
            "NORMAL": "#E5F0FA",
            "UNKNOWN": "#EDE5FA"
        }.get(status, "#FFFFFF")
        for status in df["Status"]
    ]

    fig = go.Figure(data=[
        go.Table(
            columnwidth=[
                110, 80, 80, 130,
                130, 65, 110, 110, 80
            ],
            header=dict(
                values=[
                    "Time",
                    "Start [s]",
                    "End [s]",
                    "Previous State",
                    "New State",
                    "Code",
                    "Observed Duration [s]",
                    "Event",
                    "Status"
                ],
                fill_color="#263B50",
                font=dict(
                    color="white",
                    size=12
                ),
                align="center",
                height=45
            ),
            cells=dict(
                values=[
                    df["Local Time"],
                    format_column(df["Start [s]"], 3),
                    format_column(df["End [s]"], 3),
                    df["Previous State"],
                    df["State"],
                    df["Hex Code"],
                    format_column(df["Duration [s]"], 3),
                    df["Event"],
                    df["Status"]
                ],
                fill_color=[
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    row_colors,
                    status_colors
                ],
                font=dict(
                    color="#263B50",
                    size=12
                ),
                align="center",
                height=30
            )
        )
    ])

    transitions = (
        df["Event"] == "State Change"
    ).sum()

    fault_intervals = df["Fault"].sum()

    details = (
        f"{transitions} Observed State Changes | "
        f"{len(df)} State Intervals | "
        f"{fault_intervals} Fault State Intervals"
    )

    fig.update_layout(
        title=format_title(
            "Vehicle State Transition Log",
            time_window,
            details
        ),
        template="plotly_white",
        autosize=True,
        height=max(250, 190 + len(df) * 30),
        margin=dict(
            t=120,
            b=20,
            l=20,
            r=20
        )
    )

    return fig


def failed():
    """
    Table of CAN IDs that were not recognized or were
    not formatted properly along with their timestamps
    """
    pass


def rpi_table(time_window=None):
    """
    Table of Raspberry Pi performance data
    """
    fig = go.Figure(data=[
        go.Table(
            header=dict(values=["Metric", "Value"]),
            cells=dict(values=[
                [
                    "CPU Utilization [%]",
                    "CPU Load Average (1 min)",
                    "Memory Utilization [%]",
                    "Available Memory [MB]",
                    "Swap Utilization [%]",
                    "Disk Read Throughput [KB/s]",
                    "Disk Write Throughput [KB/s]",
                    "Disk I/O Latency [ms]",
                    "Network RX [KB/s]",
                    "Network TX [KB/s]",
                    "Network Errors",
                    "SoC Temperature [°C]",
                    "ARM Clock Frequency [MHz]",
                    "Core Voltage [V]",
                    "Undervoltage Events",
                    "Thermal Throttling Events"
                ],
                ["Not yet available"] * 16
            ])
        )
    ])

    fig.update_layout(
        title=format_title(
            "System Performance", time_window
        ),
        template="plotly_white",
        autosize=True,
        height=600,
        margin=dict(t=100, b=20, l=20, r=20)
    )

    return fig
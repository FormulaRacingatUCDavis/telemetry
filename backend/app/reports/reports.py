from pathlib import Path
from jinja2 import Environment, FileSystemLoader

env = Environment(
    loader=FileSystemLoader(
        Path(__file__).parent / "templates"
    ),
    autoescape=True
)

def report_html(figs):
    """
    Generate interactive HTML report.
    """
    template = env.get_template("report.html")

    plots = []
    for i, fig in enumerate(figs):
        plots.append(
            fig.to_html(
                full_html=False,
                include_plotlyjs=(i == 0),
                config={
                    "responsive": True,
                    "toImageButtonOptions": {
                        "format": "png",
                        "scale": 2
                    }
                }
            )
        )

    return template.render(plots=plots)
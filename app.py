import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

DATA_URL = (
    "https://raw.githubusercontent.com/Coding-with-Adam/Dash-by-Plotly/"
    "master/Other/Monterrey/airbnb.csv"
)
REQUIRED_COLUMNS = ["latitude", "longitude", "price", "minimum_nights"]
PRICE_QUANTILE = 0.95

CONTAINER_STYLE = {"padding": "20px", "fontFamily": "Arial"}
TITLE_STYLE = {"textAlign": "center", "color": "#2c3e50"}
STATS_ROW_STYLE = {
    "display": "flex",
    "justifyContent": "space-around",
    "textAlign": "center",
}
CHARTS_ROW_STYLE = {"display": "flex", "width": "100%", "gap": "10px"}
HALF_CHART_STYLE = {"width": "50%", "height": "400px"}
MAP_CHART_STYLE = {"width": "100%", "height": "550px"}


def load_and_clean_data(url: str) -> pd.DataFrame:
    """Load the Airbnb CSV dataset and validate/clean required columns."""
    data = pd.read_csv(url)

    missing = [col for col in REQUIRED_COLUMNS if col not in data.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = data.dropna(subset=REQUIRED_COLUMNS).copy()
    data["price"] = pd.to_numeric(data["price"], errors="coerce")
    data["minimum_nights"] = pd.to_numeric(data["minimum_nights"], errors="coerce")
    return data.dropna(subset=["price", "minimum_nights"])


def get_room_options(data: pd.DataFrame) -> list[dict[str, str]]:
    """Build dropdown options for available room types."""
    options = [{"label": "All Rooms", "value": "All"}]
    if "room_type" not in data.columns:
        return options

    rooms = sorted(data["room_type"].dropna().unique())
    return options + [{"label": str(room), "value": room} for room in rooms]


def create_stat_card(title: str, value_id: str) -> html.Div:
    """Create a summary KPI card."""
    return html.Div([html.H3(title), html.H2(id=value_id)])


def build_layout(data: pd.DataFrame) -> html.Div:
    """Build the Dash application layout."""
    max_price = int(data["price"].quantile(PRICE_QUANTILE))

    return html.Div(
        [
            html.H1("Airbnb Data Analysis Dashboard", style=TITLE_STYLE),
            html.Hr(),
            html.Div(
                [
                    create_stat_card("Total Listings", "total-listings"),
                    create_stat_card("Average Price", "average-price"),
                    create_stat_card("Average Minimum Nights", "average-nights"),
                ],
                style=STATS_ROW_STYLE,
            ),
            html.Hr(),
            html.Label("Select Room Type"),
            dcc.Dropdown(
                id="room-filter",
                options=get_room_options(data),
                value="All",
                clearable=False,
            ),
            html.Br(),
            html.Label("Select Maximum Price"),
            dcc.Slider(
                id="price-filter",
                min=0,
                max=max_price,
                step=10,
                value=max_price,
                marks=None,
                tooltip={"placement": "bottom", "always_visible": True},
            ),
            html.Br(),
            html.Div(
                [
                    dcc.Graph(id="price-chart", style=HALF_CHART_STYLE),
                    dcc.Graph(id="room-chart", style=HALF_CHART_STYLE),
                ],
                style=CHARTS_ROW_STYLE,
            ),
            dcc.Graph(id="location-chart", style=MAP_CHART_STYLE),
        ],
        style=CONTAINER_STYLE,
    )


def build_figures(filtered_df: pd.DataFrame) -> tuple:
    """Build price, room type, and geographic figures for the filtered data."""
    price_fig = px.histogram(
        filtered_df,
        x="price",
        title="Airbnb Price Distribution",
        nbins=30,
    )

    if "room_type" in filtered_df.columns:
        room_fig = px.pie(
            filtered_df,
            names="room_type",
            title="Listings by Room Type",
        )
    else:
        room_fig = px.scatter(title="Room type column unavailable")

    center = (
        {
            "lat": float(filtered_df["latitude"].mean()),
            "lon": float(filtered_df["longitude"].mean()),
        }
        if not filtered_df.empty
        else {"lat": 19.4326, "lon": -99.1332}
    )

    location_fig = px.scatter_map(
        filtered_df,
        lat="latitude",
        lon="longitude",
        color="price",
        hover_data=["minimum_nights"],
        center=center,
        zoom=10,
        title="Airbnb Listings Location",
        height=550,
        map_style="open-street-map",
    )

    return price_fig, room_fig, location_fig


df = load_and_clean_data(DATA_URL)

app = Dash(__name__)
server = app.server
app.layout = build_layout(df)


@app.callback(
    Output("total-listings", "children"),
    Output("average-price", "children"),
    Output("average-nights", "children"),
    Output("price-chart", "figure"),
    Output("room-chart", "figure"),
    Output("location-chart", "figure"),
    Input("room-filter", "value"),
    Input("price-filter", "value"),
)
def update_dashboard(selected_room: str, max_price: float) -> tuple:
    """Filter listings and update KPI cards and charts."""
    filtered_df = df[df["price"] <= max_price]
    if selected_room != "All" and "room_type" in df.columns:
        filtered_df = filtered_df[filtered_df["room_type"] == selected_room]

    total = len(filtered_df)
    avg_price = filtered_df["price"].mean() if total else 0
    avg_nights = filtered_df["minimum_nights"].mean() if total else 0

    price_fig, room_fig, location_fig = build_figures(filtered_df)

    return (
        f"{total:,}",
        f"${avg_price:,.2f}",
        f"{avg_nights:.1f}",
        price_fig,
        room_fig,
        location_fig,
    )


if __name__ == "__main__":
    app.run(debug=True)

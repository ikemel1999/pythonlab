from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px


def load_or_create_dataset(csv_path: Path) -> pd.DataFrame:
    if csv_path.exists():
        return pd.read_csv(csv_path)

    rng = np.random.default_rng(123)
    n = 300
    df = pd.DataFrame({
        "category": rng.choice(["Electronics", "Books", "Home", "Sports"], size=n),
        "price": np.round(rng.uniform(10, 500, size=n), 2),
        "units_sold": rng.integers(1, 80, size=n),
        "rating": np.round(rng.uniform(2.5, 5.0, size=n), 1),
    })
    df.loc[rng.choice(n, 15, replace=False), "price"] = np.nan
    df.loc[rng.choice(n, 10, replace=False), "category"] = np.nan
    df = pd.concat([df, df.iloc[:5]], ignore_index=True)
    return df


def main() -> None:
    out_dir = Path("part4_pandas_plotly")
    df = load_or_create_dataset(out_dir / "dataset.csv")

    print("Типы столбцов:\n", df.dtypes)
    print("\nОписание:\n", df.describe(include="all"))
    print("\nПропуски до очистки:\n", df.isna().sum())

    df = df.drop_duplicates().copy()

    for col in df.select_dtypes(include=[np.number]).columns:
        df[col] = df[col].fillna(df[col].median())

    for col in df.select_dtypes(include=["object", "category"]).columns:
        mode_val = df[col].mode()
        if not mode_val.empty:
            df[col] = df[col].fillna(mode_val.iloc[0])

    df["revenue"] = df["price"] * df["units_sold"]

    num_df = df.select_dtypes(include=[np.number])
    print("\nМатрица корреляции:\n", num_df.corr().round(2))

    cat_col = "category"
    metric_col = "revenue"

    grouped = df.groupby(cat_col, observed=False)[metric_col].agg(["count", "mean", "median"])
    print("\nГруппировка по категории:\n", grouped)

    pivot = df.pivot_table(
        index=cat_col,
        columns=pd.cut(df["rating"], bins=[0, 3.5, 4.3, 5.0], labels=["Low", "Mid", "High"]),
        values=metric_col,
        aggfunc="mean",
        observed=False,
    )

    top5 = df[df["units_sold"] >= 20].sort_values(metric_col, ascending=False).head(5)
    print("\nТоп-5 по выручке (units_sold >= 20):\n", top5[[cat_col, "price", "units_sold", "revenue"]])

    template = "plotly_white"

    pivot_reset = pivot.reset_index().melt(id_vars=cat_col, var_name="rating_group", value_name="avg_revenue")
    fig_bar = px.bar(
        pivot_reset,
        x=cat_col,
        y="avg_revenue",
        color="rating_group",
        barmode="group",
        text_auto=".0f",
        template=template,
        title="Средняя выручка по категориям и рейтингу",
        labels={cat_col: "Категория", "avg_revenue": "Средняя выручка", "rating_group": "Рейтинг"},
    )
    fig_bar.write_html(out_dir / "01_bar_revenue.html")

    fig_box = px.box(
        df,
        x=cat_col,
        y=metric_col,
        template=template,
        title="Распределение выручки по категориям",
        labels={cat_col: "Категория", metric_col: "Выручка"},
    )
    fig_box.write_html(out_dir / "02_box_revenue.html")

    fig_scatter = px.scatter(
        df,
        x="price",
        y="revenue",
        color=cat_col,
        trendline="ols",
        template=template,
        title="Зависимость выручки от цены",
        labels={"price": "Цена", "revenue": "Выручка", cat_col: "Категория"},
    )
    fig_scatter.write_html(out_dir / "03_scatter_trend.html")

    fig_heat = px.imshow(
        pivot,
        text_auto=".0f",
        aspect="auto",
        template=template,
        title="Тепловая карта средней выручки",
        labels={"x": "Группа рейтинга", "y": "Категория", "color": "Выручка"},
    )
    fig_heat.write_html(out_dir / "04_heatmap.html")

    print("HTML-графики сохранены в part4_pandas_plotly/")


if __name__ == "__main__":
    main()
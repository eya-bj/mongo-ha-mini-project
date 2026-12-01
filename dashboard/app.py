import os
from html import escape
from pathlib import Path

import altair as alt
import streamlit as st
from bson.decimal128 import Decimal128
from pymongo import MongoClient
from pymongo.errors import ConfigurationError, InvalidName, PyMongoError, ServerSelectionTimeoutError

from kpis import read_kpis


NAVY = "#193651"
TEAL = "#117F7A"
AMBER = "#BC6A35"
MUTED = "#DBE5ED"
AXIS_FORMAT = (
    "datum.value >= 1000 ? replace(format(datum.value / 1000, '~g'), '.', ',') + ' k' "
    ": replace(format(datum.value, '~g'), '.', ',')"
)


@st.cache_resource
def mongo_client(uri):
    # Reuse the connection pool so PyMongo can discover the current primary.
    return MongoClient(uri, serverSelectionTimeoutMS=5000)


def french_number(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", "\u202f").replace(".", ",")


def chart_number(value):
    if isinstance(value, Decimal128):
        return float(value.to_decimal())
    return value


def panel_title(title, description):
    st.html(f'<div class="rd-panel-title"><h2>{title}</h2><p>{description}</p></div>')


def show_chart(chart, key):
    styled = (
        chart.properties(background="#FFFFFF")
        .configure_view(stroke=None)
        .configure_axis(
            domain=False, tickSize=0, labelColor="#455C70", labelFont="Segoe UI",
            labelFontSize=11, labelPadding=8, gridColor="#E5EDF3", gridDash=[2, 3],
        )
    )
    with st.container(key=f"rd_chart_{key}"):
        st.altair_chart(styled, theme=None, width="stretch", height="stretch", key=key)


def results_table(rows, limit):
    if len(rows) > limit:
        with st.expander(f"Voir les {french_number(len(rows))} résultats"):
            st.dataframe(rows, hide_index=True, width="stretch")


def show_summary(kpis):
    sectors = sum(
        isinstance(row["category"], str) and bool(row["category"].strip()) and row["category"] != "Unknown"
        for row in kpis["by_sector"]
    )
    countries = kpis["offices_by_country"]
    offices = sum(row["office_count"] for row in countries)
    metrics = [
        ("Entreprises recensées", french_number(kpis["total_companies"]), "", "teal"),
        ("Secteurs renseignés", french_number(sectors), "", "navy"),
        ("Avec un blog", f"{french_number(kpis['blog_percentage'], 2)} %", f"{french_number(kpis['with_blog'])} entreprises", "amber"),
        ("Ratio blog", french_number(kpis["blog_ratio"], 4), "Avec un blog ÷ total", "amber"),
        ("Bureaux recensés", french_number(offices), f"{french_number(len(countries))} pays", "teal"),
    ]
    cards = []
    for label, value, note, color in metrics:
        note_html = f'<dd class="rd-metric-note">{note}</dd>' if note else ""
        cards.append(f'<div class="rd-metric rd-metric--{color}"><dt>{label}</dt><dd>{value}</dd>{note_html}</div>')
    st.html(f'<dl class="rd-kpis" aria-label="Chiffres clés">{"".join(cards)}</dl>')


def show_sectors(kpis):
    limit = 6
    panel_title("Entreprises par secteur", f"Les {min(len(kpis['by_sector']), limit)} catégories les plus représentées")
    rows = [
        {"Secteur": str(row["category"]).replace("_", " ") if row["category"] != "Unknown" else "Non renseigné",
         "Entreprises": row["count"]}
        for row in kpis["by_sector"]
    ]
    visible = [{**row, "Nombre": french_number(row["Entreprises"])} for row in rows[:limit]]
    upper_bound = max((row["Entreprises"] for row in visible), default=1) * 1.25
    chart = alt.Chart(alt.Data(values=visible)).encode(
        x=alt.X(
            "Secteur:N", title=None, sort=[row["Secteur"] for row in visible],
            axis=alt.Axis(labelAngle=0, labelOverlap=False, labelExpr="split(datum.label, ' ')"),
        ),
        y=alt.Y(
            "Entreprises:Q", title=None, scale=alt.Scale(domainMax=upper_bound),
            axis=alt.Axis(tickCount=4, tickMinStep=1, labelExpr=AXIS_FORMAT),
        ),
    )
    bars = chart.mark_bar(size=29, cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
        color=alt.condition(alt.datum.Secteur == "Non renseigné", alt.value(MUTED), alt.value(TEAL)),
        tooltip=[alt.Tooltip("Secteur:N"), alt.Tooltip("Nombre:N", title="Entreprises")],
    )
    labels = chart.mark_text(dy=-8, color=NAVY, font="Segoe UI", fontSize=10, fontWeight=600).encode(text="Nombre:N")
    show_chart(bars + labels, "sectors")
    results_table(rows, limit)


def show_blog(kpis):
    panel_title("Présence digitale", "Entreprises avec une URL de blog renseignée")
    rows = [
        {"Blog": "Avec un blog", "Entreprises": kpis["with_blog"]},
        {"Blog": "Sans blog", "Entreprises": kpis["without_blog"]},
    ]
    percentage = f"{french_number(kpis['blog_percentage'], 2)} %"
    ring = (
        alt.Chart(alt.Data(values=rows))
        .mark_arc(
            innerRadius=alt.ExprRef(expr="min(width, height) * 0.35"),
            outerRadius=alt.ExprRef(expr="min(width, height) * 0.47"),
            cornerRadius=4,
            padAngle=0.025,
        )
        .encode(
            theta=alt.Theta("Entreprises:Q", stack=True),
            color=alt.Color("Blog:N", scale=alt.Scale(domain=["Avec un blog", "Sans blog"], range=[AMBER, MUTED]), legend=None),
            tooltip=[alt.Tooltip("Blog:N", title="Présence digitale"), alt.Tooltip("Entreprises:Q", format=",.0f")],
        )
    )
    center = (
        alt.Chart(alt.Data(values=[{"Part": percentage}]))
        .mark_text(
            font="Segoe UI",
            fontSize=alt.ExprRef(expr="max(17, min(25, min(width, height) * 0.15))"),
            fontWeight=700,
            color=NAVY,
        )
        .encode(text="Part:N")
    )
    show_chart(ring + center, "blog")
    legend = "".join(
        f'<li><span class="rd-dot rd-dot--{color}"></span>{row["Blog"]}'
        f'<strong>{french_number(row["Entreprises"])}</strong></li>'
        for row, color in zip(rows, ["amber", "muted"])
    )
    st.html(f'<ul class="rd-legend" aria-label="Répartition des blogs">{legend}</ul>')


def show_leaders(kpis):
    panel_title("Top 5 par effectif", "Entreprises classées par nombre d’employés")
    leaders = kpis["top_employers"]
    if not leaders:
        st.info("Aucun effectif renseigné.")
        return

    highest = chart_number(leaders[0]["number_of_employees"]) or 1
    items = []
    for rank, row in enumerate(leaders, start=1):
        name = escape(str(row.get("name") or "Nom non renseigné"))
        count = chart_number(row["number_of_employees"])
        share = count / highest * 100
        items.append(
            f'<li><span class="rd-rank-index" aria-hidden="true">{rank:02d}</span>'
            f'<div class="rd-rank-entry"><div class="rd-rank-label"><span>{name}</span>'
            f'<strong>{french_number(count)}</strong></div>'
            f'<div class="rd-rank-track" aria-hidden="true"><div style="width:{share:.3f}%"></div></div>'
            '</div></li>'
        )
    st.html(f'<ol class="rd-ranking">{"".join(items)}</ol>')


def show_horizontal(rows, label, value, limit, key, lollipop=False):
    if not rows:
        st.info("Aucune donnée disponible pour cet indicateur.")
        return

    visible = rows[:limit]
    chart = alt.Chart(alt.Data(values=visible)).encode(
        x=alt.X(field=value, type="quantitative", title=None, axis=alt.Axis(tickCount=5, tickMinStep=1, labelExpr=AXIS_FORMAT)),
        y=alt.Y(
            field=label, type="nominal", title=None, sort=[row[label] for row in visible],
            axis=alt.Axis(labelLimit=145, labelOverlap=False),
        ),
        tooltip=[
            alt.Tooltip(field=label, type="nominal"),
            alt.Tooltip(field=value, type="quantitative", format=",.2f" if lollipop else ",.0f"),
        ],
    )
    if lollipop:
        stem = chart.mark_rule(strokeWidth=2, color="#D4A685").encode(x2=alt.datum(0))
        dot = chart.mark_circle(size=102, color=AMBER, opacity=1, stroke="#FFFFFF", strokeWidth=1.5)
        chart = stem + dot
    else:
        chart = chart.mark_bar(
            color=TEAL, size=alt.ExprRef(expr="max(7, min(13, height / 9))"), cornerRadiusEnd=4,
        )
    show_chart(chart, key)
    results_table(rows, limit)


def show_average(kpis):
    limit = 7
    panel_title("Effectif moyen par secteur", f"Les {min(len(kpis['average_employees']), limit)} moyennes les plus élevées")
    rows = [
        {"Secteur": str(row["category"]).replace("_", " "), "Effectif moyen": chart_number(row["average_employees"])}
        for row in kpis["average_employees"]
    ]
    show_horizontal(rows, "Secteur", "Effectif moyen", limit, "average", lollipop=True)


def show_offices(kpis):
    panel_title("Implantations", "Nombre de bureaux déclarés par pays et par ville")
    countries, cities = st.tabs(["Par pays", "Par ville"])
    with countries:
        rows = [{"Pays": row["country"], "Bureaux": row["office_count"]} for row in kpis["offices_by_country"]]
        show_horizontal(rows, "Pays", "Bureaux", 7, "country")

    with cities:
        by_city = kpis["offices_by_city"]
        options = [None, *sorted({row["country"] for row in by_city})]
        selected = st.selectbox(
            "Pays des villes", options, format_func=lambda code: code or "Tous les pays",
            label_visibility="collapsed", width=245,
        )
        rows = [
            {"Ville": f"{row['city']} ({row['country']})", "Bureaux": row["office_count"]}
            for row in by_city
            if selected is None or row["country"] == selected
        ]
        show_horizontal(rows, "Ville", "Bureaux", 7, "city")


def main():
    st.set_page_config(page_title="ResilientData · Vue d’ensemble", layout="wide")
    st.html(Path(__file__).with_name("style.css"))
    with st.container(key="rd_header"):
        title, actions = st.columns([5, 1.4], vertical_alignment="center")
        with title:
            st.html(
                '<div class="rd-header-title"><p class="rd-brand">ResilientData</p>'
                '<h1>Vue d’ensemble des entreprises</h1></div>'
            )
        with actions:
            st.button("Actualiser les données", width="stretch")

    uri = os.getenv("MONGO_URI")
    db_name = os.getenv("DB_NAME")
    if not uri or not db_name:
        st.error("Renseigne MONGO_URI et DB_NAME ou lance le dashboard avec Docker Compose.")
        st.stop()

    try:
        with st.spinner("Lecture des indicateurs dans MongoDB…"):
            kpis = read_kpis(mongo_client(uri)[db_name]["companies"])
    except (ConfigurationError, InvalidName, ValueError):
        st.error("Configuration MongoDB invalide. Vérifie MONGO_URI et DB_NAME.")
        st.stop()
    except ServerSelectionTimeoutError:
        st.error("MongoDB est momentanément inaccessible. Vérifie le cluster Docker, puis clique sur « Actualiser les données ».")
        st.stop()
    except PyMongoError:
        st.error("La lecture MongoDB a échoué. Vérifie la connexion et les droits de lecture, puis relance l’actualisation.")
        st.stop()

    show_summary(kpis)
    if not kpis["total_companies"]:
        st.info("La collection est vide. Importe companies.json, puis clique sur « Actualiser les données ».")
        st.stop()

    with st.container(key="rd_primary_row"):
        sectors, blog, leaders = st.columns([1.15, 0.92, 1.1])
        with sectors, st.container(key="rd_panel_sectors"):
            show_sectors(kpis)
        with blog, st.container(key="rd_panel_blog"):
            show_blog(kpis)
        with leaders, st.container(key="rd_panel_leaders"):
            show_leaders(kpis)

    with st.container(key="rd_second_row"):
        average, offices = st.columns(2)
        with average, st.container(key="rd_panel_average"):
            show_average(kpis)
        with offices, st.container(key="rd_panel_offices"):
            show_offices(kpis)


if __name__ == "__main__":
    main()

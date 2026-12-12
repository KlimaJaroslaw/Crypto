import inspect
import statistics

import altair as alt
import pandas as pd
import streamlit as st

from analysis import (avalanche, birthday_expected, collision_hunt,
                      diffusion_curve, flip_bit, hashers, speed)
from md5_core import CUSTOM, STANDARD, VARIANTS, WEAK

st.set_page_config(page_title="Własne MD5", page_icon="#", layout="wide")

HASHERS = hashers()
NAMES = list(HASHERS)
OURS = NAMES[0]
COLORS = ["#338ced", "#e76624", "#00a888", "#d28e05"]
COLOR = alt.Scale(domain=NAMES, range=COLORS)
GRID = dict(gridColor="#2e2e2e", domainColor="#444", labelColor="#9c9c9c", titleColor="#9c9c9c")
IMPL = "Implementacja"


def style(chart):
    return chart.configure_axis(**GRID).configure_view(stroke=None).configure_legend(
        labelColor="#efefef", titleColor="#9c9c9c", orient="top")


def src(fs):
    return [inspect.getsource(f).strip().split("lambda b, c, d: ")[1].split(",")[0].split("  #")[0]
            for f in fs]


st.title("MD5 · od zera")

tab_hash, tab_fn, tab_speed, tab_av, tab_col = st.tabs(
    ["Skrót", "Funkcje rund", "Szybkość", "Efekt lawinowy", "Polowanie na kolizje"])

with tab_hash:
    text = st.text_input("Wejście", "Zażółć gęślą jaźń")
    msg = text.encode()
    rows = [{IMPL: n, "Skrót": f(msg).hex()} for n, f in HASHERS.items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    if rows[0]["Skrót"] == rows[-1]["Skrót"]:
        st.success("Własne MD5 zgadza się z hashlib.md5 co do bitu.")
    else:
        st.error("Niezgodność z hashlib!")

with tab_fn:
    st.markdown("Każdy z 64 kroków wykonuje `B += rotl(A + f(B,C,D) + K[i] + M[g], s[i])`. "
                "Warianty różnią się tylko funkcją **f**.")
    df = pd.DataFrame({"Runda": ["1 (F)", "2 (G)", "3 (H)", "4 (I)"],
                       "MD5": src(STANDARD), "Zmodyfikowane": src(CUSTOM), "Słabe (liniowe)": src(WEAK)})
    st.dataframe(df, hide_index=True, use_container_width=True)

with tab_speed:
    c1, c2 = st.columns(2)
    sizes = c1.multiselect("Rozmiary wiadomości (bajty)", [16, 64, 256, 1024, 4096], [16, 256, 4096])
    n = c2.slider("Wiadomości na pomiar", 50, 2000, 300, 50)
    if st.button("Uruchom test szybkości", type="primary"):
        data = [{IMPL: name, "Rozmiar": f"{s} B", "Skróty/s": speed(fn, s, n)}
                for s in sizes for name, fn in HASHERS.items()]
        st.session_state.speed = pd.DataFrame(data)
    if "speed" in st.session_state:
        df = st.session_state.speed
        chart = alt.Chart(df).mark_bar(cornerRadiusEnd=4).encode(
            y=alt.Y(f"{IMPL}:N", sort=NAMES, title=None, axis=alt.Axis(labelLimit=300)),
            x=alt.X("Skróty/s:Q", scale=alt.Scale(type="log"), title="skróty / sekundę (skala log.)"),
            x2=alt.datum(100),
            color=alt.Color(f"{IMPL}:N", scale=COLOR, legend=None),
            row=alt.Row("Rozmiar:N", title=None, header=alt.Header(labelColor="#efefef")),
            tooltip=[IMPL, "Rozmiar", alt.Tooltip("Skróty/s:Q", format=",.0f")],
        ).properties(height=110, width=700)
        st.altair_chart(style(chart))

with tab_av:
    st.markdown("Zmień **jeden** bit wejścia i policz, ile z 128 bitów wyjścia się zmieni. "
                "Ideał: 64 (50%).")
    demo = "lawina".encode()
    a, b = HASHERS[OURS](demo), HASHERS[OURS](flip_bit(demo, 1))
    diff = int.from_bytes(a, "big") ^ int.from_bytes(b, "big")
    cells = "".join(
        f'<span style="display:inline-block;width:9px;height:9px;margin:1px;border-radius:2px;'
        f'background:{"#338ced" if diff >> (127 - i) & 1 else "#2e2e2e"}"></span>'
        + ("<br>" if i % 32 == 31 else "") for i in range(128))
    st.markdown(f"`{demo.decode()}` → `{a.hex()}`<br>`{flip_bit(demo, 1).decode()}` → "
                f"`{b.hex()}`<br><br>{cells}<br><small>zmieniono {diff.bit_count()}/128 bitów</small>",
                unsafe_allow_html=True)

    samples = st.slider("Próbki na implementację", 200, 5000, 1000, 100)
    res = {name: avalanche(fn, samples) for name, fn in HASHERS.items()}

    cols = st.columns(len(res))
    for col, (name, flips) in zip(cols, res.items()):
        m = statistics.mean(flips)
        col.metric(name, f"{m / 128:.2%}", f"σ = {statistics.stdev(flips):.1f} bitu",
                   delta_color="off", delta_arrow="off")

    hist = pd.DataFrame([{IMPL: n, "Zmienione bity": v} for n, fl in res.items() for v in fl])
    chart = alt.Chart(hist).mark_line(strokeWidth=2, interpolate="monotone").encode(
        x=alt.X("Zmienione bity:Q", bin=alt.Bin(step=2), title="zmienione bity wyjścia (ze 128)",
                axis=alt.Axis(format="d")),
        y=alt.Y("count():Q", title="liczba próbek"),
        color=alt.Color(f"{IMPL}:N", scale=COLOR, title=None),
        tooltip=[IMPL, alt.Tooltip("count():Q", title="próbki")],
    ).properties(height=280)
    st.altair_chart(style(chart), use_container_width=True)

    st.subheader("Jak szybko następuje dyfuzja?")
    steps = [2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 32, 64]
    curve = pd.DataFrame([{IMPL: n, "Kroki": s, "Zmienione": v}
                          for n, f in VARIANTS.items()
                          for s, v in zip(steps, diffusion_curve(f, steps, samples=200))])
    chart = alt.Chart(curve).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=60)).encode(
        x=alt.X("Kroki:Q", scale=alt.Scale(type="log", base=2), title="wykonane kroki (skala log.)"),
        y=alt.Y("Zmienione:Q", axis=alt.Axis(format="%"), title="zmienione bity wyjścia"),
        color=alt.Color(f"{IMPL}:N", scale=alt.Scale(domain=NAMES[:3], range=COLORS[:3]), title=None),
        tooltip=[IMPL, "Kroki", alt.Tooltip("Zmienione:Q", format=".1%")],
    ).properties(height=280)
    rule = alt.Chart(pd.DataFrame({"y": [0.5]})).mark_rule(color="#666", strokeDash=[4, 4]).encode(y="y")
    st.altair_chart(style(chart + rule), use_container_width=True)

with tab_col:
    st.markdown("Atak urodzinowy na **skrócony** skrót: haszujemy `0-msg-0`, `0-msg-1`, … "
                "aż dwa skróty będą miały te same pierwsze *n* bitów. "
                "Dobra funkcja skrótu potrzebuje średnio około √(π/2 · 2ⁿ) prób.")
    c1, c2 = st.columns(2)
    bits = c1.slider("Bity prefiksu", 16, 28, 20, 2)
    trials = c2.slider("Liczba prób", 1, 20, 10)
    if st.button("Szukaj kolizji", type="primary"):
        out, examples = [], {}
        bar = st.progress(0.0)
        for i, (name, fn) in enumerate(HASHERS.items()):
            for t in range(trials):
                r = collision_hunt(fn, bits, trial=t)
                out.append({IMPL: name, "Próba": t, "Próby": r[0]})
                examples.setdefault(name, r)
                bar.progress((i * trials + t + 1) / (len(HASHERS) * trials))
        bar.empty()
        st.session_state.col = (bits, pd.DataFrame(out), examples)
    if "col" in st.session_state:
        b_, df, ex = st.session_state.col
        exp = birthday_expected(b_)
        mean = df.groupby(IMPL, sort=False)["Próby"].mean().reindex(NAMES).reset_index()
        bars = alt.Chart(mean).mark_bar(cornerRadiusEnd=4, height=22).encode(
            y=alt.Y(f"{IMPL}:N", sort=NAMES, title=None, axis=alt.Axis(labelLimit=300)),
            x=alt.X("Próby:Q", title="średnia liczba prób do pierwszej kolizji"),
            color=alt.Color(f"{IMPL}:N", scale=COLOR, legend=None),
            tooltip=[IMPL, alt.Tooltip("Próby:Q", format=",.0f")])
        dots = alt.Chart(df).mark_circle(size=70, color="#efefef", opacity=0.7).encode(
            y=alt.Y(f"{IMPL}:N", sort=NAMES), x="Próby:Q", tooltip=[IMPL, "Próba", "Próby"])
        rule = alt.Chart(pd.DataFrame({"x": [exp]})).mark_rule(color="#efefef", strokeDash=[4, 4]).encode(x="x")
        label = alt.Chart(pd.DataFrame({"x": [exp], "t": [f"teoria ≈ {exp:,.0f}"]})).mark_text(
            align="left", dx=5, dy=-70, color="#9c9c9c").encode(x="x", text="t")
        st.altair_chart(style((bars + dots + rule + label).properties(height=220)), use_container_width=True)

        rows = []
        for name, (tries, m1, m2, pre) in ex.items():
            fn = HASHERS[name]
            rows.append({IMPL: name, "Wiadomość A": m1.decode(), "Wiadomość B": m2.decode(),
                         "Wspólny prefiks": pre, "Skrót A": fn(m1).hex(), "Skrót B": fn(m2).hex()})
        st.markdown("**Pierwsza znaleziona kolizja (próba 0)**")
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

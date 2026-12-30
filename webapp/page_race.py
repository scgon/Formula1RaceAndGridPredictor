"""Race prediction page: gain model vs direct model vs their blend, against the
grid-order baseline."""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "pipelines"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import _bootstrap
_bootstrap.fresh_modules()

import pandas as pd
import streamlit as st

import predict_race
import retirements
import webapp_common as wc

KIND = "race"
VERSION_KEY = f"{KIND}_data_version"
RESULT_KEY = f"{KIND}_result"
ERROR_KEY = f"{KIND}_run_error"
NOTICE_KEY = f"{KIND}_reload_notice"

st.title("Race Prediction")
st.caption("Predicts the race finishing order. **Gain model**: positions gained vs grid. "
           "**Direct model**: absolute finish. **Blended model**: the average of both "
           "models' projected finishes, re-ranked. **Baseline**: grid order. "
           "Everything below uses only information available before the race starts. "
           "Before qualifying runs there is no grid to anchor the gain model to, so the "
           "direct model predicts alone in that window.")

if VERSION_KEY not in st.session_state:
    st.session_state[VERSION_KEY] = 0

# --- sidebar ---------------------------------------------------------------
with st.sidebar:
    st.header("Settings")
    year, force_refresh, reload_pressed = wc.season_inputs(KIND)
    schedule = wc.get_schedule(year)
    completed = wc.completed_round_numbers(schedule)
    selection = wc.target_selectbox(KIND, schedule, set(completed))
    train_seasons = wc.train_seasons_input(KIND)
    retirement_odds = wc.retirement_odds_input(KIND)
    min_train = wc.first_backtest_control(
        KIND, completed, from_round_one=train_seasons == "both")
    from_start = wc.first_backtest_auto(KIND)
    profile = wc.model_profile_input(KIND)
    run_pressed = st.button("Run prediction", type="primary", key=f"{KIND}_run",
                            help="Execute the pipeline with the current settings — "
                                 "changing settings never starts it automatically.")

# --- explicit actions (widgets alone never start anything) ------------------
if reload_pressed:
    st.session_state[VERSION_KEY] += 1
    log_box = st.empty()
    with wc.capture_stdout(log_box, refresh_secs=0.3):
        wc.load_season(KIND, year, force_refresh)
    log_box.empty()
    st.session_state[NOTICE_KEY] = True

if run_pressed:
    result = wc.run_pipeline(KIND, year, st.session_state[VERSION_KEY],
                             force_refresh, selection, min_train, profile, train_seasons,
                             from_start, retirement_odds)
    if "error" in result:
        st.session_state[ERROR_KEY] = result["error"]
    else:
        st.session_state[RESULT_KEY] = result
        st.session_state[ERROR_KEY] = None

if st.session_state.pop(NOTICE_KEY, False):
    st.success("Season data reloaded — press **Run prediction** to refresh the results.")

if st.session_state.get(ERROR_KEY):
    st.error(st.session_state[ERROR_KEY])

result = st.session_state.get(RESULT_KEY)
if result is None:
    if not st.session_state.get(ERROR_KEY):
        st.info("Configure the season and target round in the sidebar, then press "
                "**Run prediction**.")
    st.stop()

if result["settings"] != (year, st.session_state[VERSION_KEY], force_refresh,
                         selection, min_train, profile, train_seasons, from_start, retirement_odds):
    st.warning("Settings changed since the last run — press **Run prediction** to update the results.")

# --- unpack the run --------------------------------------------------------
used_year = result["year"]
if used_year != result["requested_year"]:
    st.warning(f"No completed races in {result['requested_year']} yet — showing the {used_year} season instead.")

target = result["target"]
mode = result["mode"]
event_name = result["event"]
features = result["features"]
records = result["records"]
gain = result["main"]
blend = result.get("blend")
imp_gain = result["imp_main"]
imp_direct = result["imp_direct"]
colors = wc.team_colors(used_year)
driver_team = wc.team_by_driver(features)  # driver -> team, latest row wins

# --- header ----------------------------------------------------------------
headline = f"{used_year} {event_name} — round {target}"
if mode in ("pre", "prequali"):
    st.subheader(f":material/rocket_launch: Prediction: {headline}")
    if result.get("grid_note"):
        st.caption(result["grid_note"])
    elif mode == "prequali":
        st.caption("Pre-qualifying mode. Qualifying has not happened, so there is no grid "
                   "yet: the gain model has nothing to anchor to and is skipped — the "
                   "direct model predicts the finish order from practice, sprint and "
                   "season-form features. The backtest below still scores both models on "
                   "completed rounds.")
    else:
        st.caption("Pre-race mode. Grid estimated from the qualifying classification "
                   "(starting-grid penalties are not applied).")
else:
    st.subheader(f":material/history: Review: {headline}")
    st.caption("This round is already completed — models were trained only on earlier rounds, "
               "so this is a genuine out-of-sample review. Rows are sorted by the actual result.")

if result["resolve_log"].strip():
    st.caption(result["resolve_log"].strip())

wc.train_seasons_caption(result)

if result["train_rounds"] < 2:
    wc.degenerate_training_note("the starting-grid order")

# --- prediction table ------------------------------------------------------
if mode == "post":
    sort_key = gain["finish"].fillna(99)
    ordered = gain.assign(_key=sort_key).sort_values(["_key", "pred_pos"]).drop(columns="_key")
else:
    ordered = gain.sort_values("pred_pos")

error_fmt = lambda v: "" if pd.isna(v) else f"{int(v):+d}"
has_blend = mode != "prequali" and blend is not None
if mode == "prequali":
    disp = pd.DataFrame({
        "Direct model": ordered["pred_pos"].astype(int),
        "Driver": ordered["driver"],
        "Team": ordered["team"],
    }).reset_index(drop=True)
    fmt = {"Direct model": "P{:.0f}"}
else:
    disp = pd.DataFrame({
        "Gain model": ordered["pred_pos"].astype(int),
        "Direct model": ordered["direct_pos"].astype(int),
        "Driver": ordered["driver"],
        "Team": ordered["team"],
        "Grid": ordered["grid"],
    }).reset_index(drop=True)
    fmt = {
        "Gain model": "P{:.0f}",
        "Direct model": "P{:.0f}",
        "Grid": "P{:.0f}",
    }
    if has_blend:
        disp.insert(2, "Blended model", ordered["blend_pos"].astype(int).to_numpy())
        fmt["Blended model"] = "P{:.0f}"
if mode == "post":
    disp["Actual"] = ordered["finish"].to_numpy()
    disp["Error (gain)"] = (ordered["pred_pos"] - ordered["finish"]).to_numpy()
    disp["Error (direct)"] = (ordered["direct_pos"] - ordered["finish"]).to_numpy()
    fmt["Actual"] = lambda v: "DNF" if pd.isna(v) else f"P{v:.0f}"
    fmt["Error (gain)"] = error_fmt
    fmt["Error (direct)"] = error_fmt
    if has_blend:
        disp["Error (blend)"] = (ordered["blend_pos"] - ordered["finish"]).to_numpy()
        fmt["Error (blend)"] = error_fmt

styled = disp.style.format(fmt, na_rep="")
for col in ("Gain model", "Blended model", "Direct model", "Grid", "Actual"):
    if col in disp.columns:
        styled = styled.map(wc.position_css, subset=[col])
if mode == "post":
    error_cols = [c for c in ("Error (gain)", "Error (direct)", "Error (blend)") if c in disp.columns]
    styled = styled.map(wc.zero_error_css, subset=error_cols)
styled = wc.style_driver_team_columns(styled, ordered, colors)
st.dataframe(styled, width="stretch", hide_index=True)

if mode == "prequali":
    st.success(f"**Predicted podium (direct model):** "
               f"{wc.drivers_md(gain.head(3)['driver'], driver_team, colors)}")
elif has_blend:
    p1, p2, p3 = st.columns(3)
    p1.success(f"**Predicted podium (gain):** "
               f"{wc.drivers_md(gain.head(3)['driver'], driver_team, colors)}")
    p2.success(f"**Predicted podium (direct):** "
               f"{wc.drivers_md(gain.sort_values('direct_pos').head(3)['driver'], driver_team, colors)}")
    p3.success(f"**Predicted podium (blend):** "
               f"{wc.drivers_md(blend.head(3)['driver'], driver_team, colors)}")
else:
    p1, p2 = st.columns(2)
    p1.success(f"**Predicted podium (gain):** "
               f"{wc.drivers_md(gain.head(3)['driver'], driver_team, colors)}")
    p2.success(f"**Predicted podium (direct):** "
               f"{wc.drivers_md(gain.sort_values('direct_pos').head(3)['driver'], driver_team, colors)}")
if mode == "post":
    actual_rows = features.loc[(features["round"] == target) & (features["finish"] <= 3)]
    actual_top3 = list(actual_rows.sort_values("finish")["driver"])
    st.info(f"**Actual podium:** {wc.drivers_md(actual_top3, driver_team, colors)}",
            icon=":material/emoji_events:")

# --- chances ----------------------------------------------------------------
if result["retirement_odds"]:
    st.subheader("Chances")
    chance_lane = "direct" if mode == "prequali" else "blended"
    similar = "similar form" if mode == "prequali" else "a similar grid, qualifying gap and form"
    st.caption(f"From {retirements.DRAWS:,} simulated races ({chance_lane} model), in each of which "
               "any car can retire. **Likely finish** covers the middle 80% of them. "
               f"Win chances come from who won earlier races from {similar}, so the "
               "likeliest winner isn't always the driver predicted first.")
    chance_rows = (gain if mode == "prequali" else blend).sort_values("pred_pos")
    chances = pd.DataFrame({
        "Predicted": chance_rows["pred_pos"].astype(int),
        "Driver": chance_rows["driver"],
        "Team": chance_rows["team"],
        "Win": 100 * chance_rows["win_chance"],
        "Podium": 100 * chance_rows["podium_chance"],
        "Likely finish": [f"P{low} to P{high}" for low, high in
                          zip(chance_rows["finish_low"], chance_rows["finish_high"])],
        "Retires": 100 * chance_rows["retire_odds"],
    }).reset_index(drop=True)
    percent_fmt = lambda v: "<1%" if v < 0.5 else f"{v:.0f}%"
    styled = chances.style.format({"Predicted": "P{:.0f}", "Win": percent_fmt,
                                   "Podium": percent_fmt, "Retires": percent_fmt})
    styled = styled.map(wc.position_css, subset=["Predicted"])
    st.dataframe(wc.style_driver_team_columns(styled, chance_rows, colors),
                 width="stretch", hide_index=True)

# --- final predicted order diagram -----------------------------------------
if mode == "prequali":
    lanes = [("direct model", gain, "pred_pos")]
    lane_caption = ("Driver codes sit at the direct model's predicted finishing slot; "
                    "dashed lines mark the podium and points cuts. "
                    + ("No starting grid is available — the qualifying results are "
                       "still pending." if result.get("grid_note")
                       else "There is no starting grid yet — qualifying has not happened."))
else:
    lanes = [("gain model", gain, "pred_pos"), ("direct model", gain, "direct_pos")]
    if has_blend:
        lanes.insert(2, ("blended model", gain, "blend_pos"))
    lanes.append(("actual result" if mode == "post" else "starting grid",
                  gain, "finish" if mode == "post" else "grid"))
    lane_caption = ("Driver codes sit at each model's predicted finishing slot "
                    "(bottom lane = gain model, middle = direct model"
                    + (", then the blended model, " if has_blend else ", ")
                    + "top lane = actual result or starting grid); "
                    "dashed lines mark the podium and points cuts.")
chart = wc.predicted_order_chart(
    lanes, {3.5: "podium cut", 10.5: "points cut"}, colors, "finishing position")
st.altair_chart(chart, theme="streamlit", width="stretch")
st.caption(lane_caption)

# --- backtest --------------------------------------------------------------
st.divider()
st.subheader("Rolling backtest")
st.caption("Each round predicted using only the rounds before it — the fair comparison of all three approaches.")
early_note = wc.early_rounds_note(records, used_year, result["both_seasons"])
if early_note:
    st.caption(early_note)

if not records:
    st.info("Not enough completed rounds for a backtest yet.")
else:
    bt = pd.DataFrame(records)
    n = len(bt)
    has_bt_blend = "blend_mae" in bt.columns
    m = {
        "gain_mae": bt["gain_mae"].mean(),
        "direct_mae": bt["direct_mae"].mean(),
        "grid_mae": bt["grid_mae"].mean(),
        "gain_podium": 100 * bt["gain_podium"].sum() / (3 * n),
        "direct_podium": 100 * bt["direct_podium"].sum() / (3 * n),
        "gain_winner": 100 * bt["gain_winner"].mean(),
        "direct_winner": 100 * bt["direct_winner"].mean(),
        "gain_corr": bt["gain_corr"].mean(),
        "direct_corr": bt["direct_corr"].mean(),
    }
    if has_bt_blend:
        m.update({
            "blend_mae": bt["blend_mae"].mean(),
            "blend_podium": 100 * bt["blend_podium"].sum() / (3 * n),
            "blend_winner": 100 * bt["blend_winner"].mean(),
            "blend_corr": bt["blend_corr"].mean(),
        })

    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    r1c1.metric("Position MAE — gain", f"{m['gain_mae']:.2f}",
                delta=f"{m['gain_mae'] - m['grid_mae']:+.2f} vs grid baseline", delta_color="inverse")
    r1c2.metric("Position MAE — direct", f"{m['direct_mae']:.2f}",
                delta=f"{m['direct_mae'] - m['grid_mae']:+.2f} vs grid baseline", delta_color="inverse")
    if has_bt_blend:
        r1c3.metric("Position MAE — blend", f"{m['blend_mae']:.2f}",
                    delta=f"{m['blend_mae'] - m['grid_mae']:+.2f} vs grid baseline", delta_color="inverse")
    r1c4.metric("Position MAE — grid baseline", f"{m['grid_mae']:.2f}")

    r2c1, r2c2, r2c3 = st.columns(3)
    r2c1.metric("Podium hit — gain", f"{m['gain_podium']:.0f}%")
    r2c2.metric("Podium hit — direct", f"{m['direct_podium']:.0f}%")
    r2c3.metric("Podium hit — blend" if has_bt_blend else "Podium hit — baseline order",
                f"{m['blend_podium']:.0f}%" if has_bt_blend
                else f"{100 * bt['grid_podium'].sum() / (3 * n):.0f}%")

    r3c1, r3c2, r3c3 = st.columns(3)
    r3c1.metric("Winner hit — gain", f"{m['gain_winner']:.0f}%")
    r3c2.metric("Winner hit — direct", f"{m['direct_winner']:.0f}%")
    r3c3.metric("Winner hit — blend" if has_bt_blend else "Winner hit — baseline order",
                f"{m['blend_winner']:.0f}%" if has_bt_blend
                else f"{100 * bt['grid_winner'].mean():.0f}%")

    corr_caption = (f"Rank correlation over {n} predicted rounds — gain: **{m['gain_corr']:.2f}**, "
                    f"direct: **{m['direct_corr']:.2f}**")
    if has_bt_blend:
        corr_caption += f", blend: **{m['blend_corr']:.2f}**"
    st.caption(corr_caption)

    train_cols = ["gain_train_rounds", "direct_train_rounds"]
    if has_bt_blend:
        train_cols.append("blend_train_rounds")
    wc.degenerate_backtest_note(bt, train_cols, "the starting-grid order")

    st.markdown("**Prediction error by round**")
    mae_cols = ["gain_mae", "direct_mae", "grid_mae"]
    mae_names = {"gain_mae": "Gain model", "direct_mae": "Direct model",
                 "grid_mae": "Grid baseline"}
    if has_bt_blend:
        mae_cols.insert(2, "blend_mae")
        mae_names["blend_mae"] = "Blended model"
    mae_df = bt.set_index("round")[mae_cols].rename(columns=mae_names)
    st.bar_chart(mae_df, x_label="Round", y_label="MAE (positions)", stack=False)

    with st.expander("Per-round backtest table"):
        cols = ["round", "event", "gain_mae", "direct_mae", "grid_mae",
                "gain_podium", "direct_podium", "gain_winner", "direct_winner"]
        names = ["Round", "Event", "Gain MAE", "Direct MAE", "Grid MAE",
                 "Gain podium hits", "Direct podium hits", "Gain winner", "Direct winner"]
        if has_bt_blend:
            cols[4:4] = ["blend_mae"]
            names[4:4] = ["Blend MAE"]
            cols += ["blend_podium", "blend_winner"]
            names += ["Blend podium hits", "Blend winner"]
        table = bt[cols].copy()
        table.columns = names
        for name in names:
            if name.endswith("winner"):
                table[name] = table[name].map({1: "win", 0: "–"})
        st.dataframe(table, width="stretch", hide_index=True)

    # --- podium points table ----------------------------------------------
    st.subheader("Podium points")
    st.caption("+15 for a correct winner/P2/P3 prediction, +5 when a driver is picked on the "
               "podium but in the wrong slot. Maximum 45 points per round.")

    pts_cols = ["round", "event", "gain_points", "direct_points"]
    pts_names = ["Round", "Event", "Gain model", "Direct model"]
    if has_bt_blend:
        pts_cols.insert(3, "blend_points")
        pts_names.insert(3, "Blended model")
    pts = bt[pts_cols].copy()
    pts.columns = pts_names
    pts["Round"] = pts["Round"].astype("Int64")
    summary_rows = [
        {"Round": pd.NA, "Event": "Season total",
         "Gain model": bt["gain_points"].sum(), "Direct model": bt["direct_points"].sum()},
        {"Round": pd.NA, "Event": "Average per round",
         "Gain model": bt["gain_points"].mean(), "Direct model": bt["direct_points"].mean()},
    ]
    if has_bt_blend:
        summary_rows[0]["Blended model"] = bt["blend_points"].sum()
        summary_rows[1]["Blended model"] = bt["blend_points"].mean()
    summary = pd.DataFrame(summary_rows)
    pts = pd.concat([pts, summary], ignore_index=True)
    points_fmt = lambda v: "" if pd.isna(v) else f"{v:g}"
    styled = (pts.style
              .format({"Round": "{:.0f}", "Gain model": points_fmt,
                       "Direct model": points_fmt, "Blended model": points_fmt}, na_rep="")
              .apply(wc.bold_row_style, subset=pd.IndexSlice[len(pts) - 2:, :]))
    st.dataframe(styled, width="stretch", hide_index=True)

    # --- predicted winner table ---------------------------------------------
    st.subheader("Predicted winner by round")
    win_cols = ["round", "event", "gain_top1", "direct_top1", "actual_top1"]
    win_names = ["Round", "Event", "Predicted winner (gain)",
                 "Predicted winner (direct)", "Actual winner"]
    if has_bt_blend:
        win_cols.insert(3, "blend_top1")
        win_names.insert(3, "Predicted winner (blend)")
    drivers = bt[win_cols].copy()
    drivers.columns = win_names

    css_frame = pd.DataFrame("", index=drivers.index, columns=drivers.columns)
    for i, row in drivers.iterrows():
        for col in [c for c in drivers.columns if c.startswith("Predicted winner")]:
            hit = row[col] == row["Actual winner"]
            css_frame.at[i, col] = wc.team_css(driver_team.get(row[col], ""), colors, bold=hit)
        css_frame.at[i, "Actual winner"] = wc.team_css(driver_team.get(row["Actual winner"], ""), colors, bold=True)

    styled = drivers.style.apply(lambda _: css_frame, axis=None)
    st.dataframe(styled, width="stretch", hide_index=True)
    st.caption("Driver names are colored by team; predictions that matched the actual winner are in bold.")

# --- feature importance ----------------------------------------------------
st.divider()
st.subheader("Feature importance")
st.caption("Permutation importance on the final training set — increase in MAE when a feature is shuffled.")
if mode == "prequali":
    st.markdown("**Direct model**")
    st.bar_chart(imp_direct.set_index("feature")["importance"], horizontal=True,
                 x_label="MAE increase", y_label="")
else:
    ic1, ic2 = st.columns(2)
    with ic1:
        st.markdown("**Gain model**")
        st.bar_chart(imp_gain.set_index("feature")["importance"], horizontal=True,
                     x_label="MAE increase", y_label="")
    with ic2:
        st.markdown("**Direct model**")
        st.bar_chart(imp_direct.set_index("feature")["importance"], horizontal=True,
                     x_label="MAE increase", y_label="")

# --- diagnostics ------------------------------------------------------------
st.divider()
st.caption(f"Dataset: {features['round'].nunique()} rounds, {len(features)} driver-race records. "
           f"Features: {', '.join(predict_race.FEATURES)}")
wc.tuned_params_expander(result, {"direct": "Direct"} if mode == "prequali"
                         else {"gain": "Gain", "direct": "Direct"})
wc.log_expander("Season data log", result["season_log"])
if result["prep_log"].strip():
    wc.log_expander("Weekend download log", result["prep_log"])

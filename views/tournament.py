"""Tournament Hub page with live ESPN FIFA World Cup data for MatchDay 360."""

from __future__ import annotations

import html
import logging

import streamlit as st

from services.football_service import (
    cached_get_calendar,
    cached_get_news,
    cached_get_scorers,
    cached_get_standings,
    cached_get_team_detail,
    cached_get_team_roster,
    cached_get_team_schedule,
    cached_get_teams,
    football_service,
)
from utils.ui_components import badge, match_card, section_header

logger = logging.getLogger(__name__)


def _render_match_cards(matches: list[dict], status: str, show_summary: bool = False) -> None:
    """Render a grid of match cards, optionally with game summary expanders."""
    if not matches:
        return

    for i in range(0, len(matches), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            idx = i + j
            if idx >= len(matches):
                break
            match = matches[idx]
            home = match.get("homeTeam", {}).get("name", "TBD")
            away = match.get("awayTeam", {}).get("name", "TBD")
            score = football_service.format_match_score(match)
            date = football_service.format_match_date(match)
            venue = match.get("venue", "")
            date_display = f"{date} • {venue}" if venue else date
            with col:
                st.markdown(match_card(home, away, score, date_display, status), unsafe_allow_html=True)

    if show_summary:
        for match in matches:
            event_id = match.get("id")
            if not event_id:
                continue
            home = match.get("homeTeam", {}).get("name", "TBD")
            away = match.get("awayTeam", {}).get("name", "TBD")
            with st.expander(f"📋 Match Summary: {home} vs {away}"):
                summary = football_service.get_event_summary(event_id)
                if summary:
                    st.markdown(f"**Venue:** {summary.get('venue', 'N/A')}")
                    if summary.get("attendance"):
                        st.markdown(f"**Attendance:** {summary['attendance']:,}")
                    leaders = summary.get("leaders", [])
                    for leader_group in leaders:
                        team_name = leader_group.get("team", {}).get("displayName", "")
                        for cat in leader_group.get("leaders", []):
                            athlete = cat.get("athlete", {}).get("displayName", "")
                            value = cat.get("displayValue", "")
                            st.markdown(f"- **{team_name}** — {athlete}: {value}")
                else:
                    st.info("Summary not available for this match.")


def _render_standings_table(groups: list[dict]) -> None:
    """Render group standings tables from ESPN v2 API."""
    for group in groups:
        group_name = html.escape(group.get("group", "Group"))
        table = group.get("table", [])
        if not table:
            continue

        st.markdown(f"#### {group_name}", unsafe_allow_html=True)
        header = """
        <div class="glass-card overflow-hidden mb-4">
            <table class="w-full">
                <thead>
                    <tr class="border-b border-white/10">
                        <th class="text-left p-3 text-gray-400 text-xs uppercase">#</th>
                        <th class="text-left p-3 text-gray-400 text-xs uppercase">Team</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">P</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">W</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">D</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">L</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">GF</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">GA</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase">GD</th>
                        <th class="text-center p-3 text-gray-400 text-xs uppercase font-bold">Pts</th>
                    </tr>
                </thead>
                <tbody>
        """
        rows = ""
        for entry in table:
            team_name = html.escape(entry.get("team", {}).get("name", "Unknown"))
            gd = entry.get("goalDifference", 0)
            gd_color = "text-fifa-green" if gd > 0 else ("text-red-400" if gd < 0 else "text-gray-400")
            gd_display = f"+{gd}" if gd > 0 else str(gd)
            rows += f"""
            <tr class="border-b border-white/5 hover:bg-white/5 transition-colors">
                <td class="p-3 text-white font-bold">{entry.get("position", "-")}</td>
                <td class="p-3 text-white font-semibold">{team_name}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("playedGames", 0)}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("won", 0)}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("draw", 0)}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("lost", 0)}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("goalsFor", 0)}</td>
                <td class="p-3 text-center text-gray-300">{entry.get("goalsAgainst", 0)}</td>
                <td class="p-3 text-center {gd_color} font-semibold">{gd_display}</td>
                <td class="p-3 text-center text-fifa-gold font-bold text-lg">{entry.get("points", 0)}</td>
            </tr>
            """
        st.markdown(header + rows + "</tbody></table></div>", unsafe_allow_html=True)


def render_tournament_page() -> None:
    """Render the Tournament Hub page."""
    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                🏆 Tournament <span class="gradient-text">Hub</span>
            </h1>
            <p class="text-gray-400">
                Live scores, standings, rosters, schedules, and news from ESPN FIFA World Cup API.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    competition = football_service.get_competition()
    season = competition.get("currentSeason", {})
    stage = season.get("currentMatchday", "Tournament")
    start_date = season.get("startDate", "2026-06-11")
    year = season.get("year", 2026)
    calendar = cached_get_calendar()

    st.markdown(
        f"""
        <div class="glass-card p-4 mb-6">
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                <div>
                    <div class="text-gray-400 text-xs uppercase">Competition</div>
                    <div class="text-white font-bold">{html.escape(competition.get("name", "FIFA World Cup"))}</div>
                </div>
                <div>
                    <div class="text-gray-400 text-xs uppercase">Stage</div>
                    <div class="text-fifa-green font-bold text-xl">{html.escape(str(stage))}</div>
                </div>
                <div>
                    <div class="text-gray-400 text-xs uppercase">Start</div>
                    <div class="text-white font-semibold">{start_date}</div>
                </div>
                <div>
                    <div class="text-gray-400 text-xs uppercase">Season</div>
                    <div class="text-white font-semibold">{year}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if calendar:
        st.markdown(section_header("Tournament Calendar"), unsafe_allow_html=True)
        cal_cols = st.columns(min(len(calendar), 7))
        for i, entry in enumerate(calendar):
            label = html.escape(entry.get("label", ""))
            detail = html.escape(entry.get("detail", ""))
            is_current = label.lower() in stage.lower() or stage.lower() in label.lower()
            border_color = "#00A651" if is_current else "rgba(255,255,255,0.1)"
            bg = "rgba(0,166,81,0.1)" if is_current else "transparent"
            with cal_cols[i % len(cal_cols)]:
                st.markdown(
                    f"""<div style="background:{bg};border:1px solid {border_color};border-radius:0.75rem;
                                padding:0.75rem;text-align:center;">
                        <div style="color:#fff;font-weight:600;font-size:13px;">{label}</div>
                        <div style="color:#9ca3af;font-size:11px;">{detail}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
        ["⚽ Matches", "📊 Standings", "🥇 Top Scorers", "🏟️ Teams", "📰 News", "🏆 Knockout", "📅 Calendar"]
    )

    with tab1:
        st.markdown(section_header("Live & Upcoming Matches"), unsafe_allow_html=True)
        today_matches = football_service.get_today_matches()
        all_matches = football_service.get_matches()

        live_matches = [m for m in today_matches if m.get("status") == "IN_PLAY"]
        if live_matches:
            st.markdown('<div class="mb-4">' + badge("LIVE NOW", "red-500") + "</div>", unsafe_allow_html=True)
            _render_match_cards(live_matches, "IN_PLAY", show_summary=True)

        scheduled_matches = [m for m in today_matches if m.get("status") == "SCHEDULED"]
        if scheduled_matches:
            st.markdown(section_header("Today's Fixtures"), unsafe_allow_html=True)
            _render_match_cards(scheduled_matches, "SCHEDULED", show_summary=True)

        finished_matches = [m for m in all_matches if m.get("status") == "FINISHED"]
        if finished_matches:
            st.markdown(section_header("Recent Results"), unsafe_allow_html=True)
            _render_match_cards(finished_matches[-8:], "FINISHED")

        if not live_matches and not scheduled_matches and not finished_matches:
            st.info("No match data available at the moment.")

    with tab2:
        st.markdown(section_header("Group Standings"), unsafe_allow_html=True)
        standings = cached_get_standings()
        if standings:
            _render_standings_table(standings)
        else:
            st.info("Standings not available for the current tournament stage.")

    with tab3:
        st.markdown(section_header("Top Scorers"), unsafe_allow_html=True)
        scorers = cached_get_scorers(limit=10)

        if scorers:
            scorer_cards = ""
            medals = ["🥇", "🥈", "🥉"]
            for i, scorer in enumerate(scorers):
                player_name = html.escape(scorer.get("player", {}).get("name", "Unknown"))
                team_name = html.escape(scorer.get("team", {}).get("name", "Unknown"))
                goals = scorer.get("goals", 0)
                assists = scorer.get("assists", 0)
                played = scorer.get("playedMatches", 0)
                medal = medals[i] if i < 3 else f"#{i + 1}"
                scorer_cards += f"""
                <div class="glass-card p-4 flex items-center gap-4">
                    <div class="text-2xl w-10 text-center">{medal}</div>
                    <div class="flex-1">
                        <div class="text-white font-semibold">{player_name}</div>
                        <div class="text-gray-400 text-xs">{team_name}</div>
                    </div>
                    <div class="flex gap-4 text-sm">
                        <div class="text-center">
                            <div class="text-fifa-gold font-bold text-xl">{goals}</div>
                            <div class="text-gray-500 text-xs">Goals</div>
                        </div>
                        <div class="text-center">
                            <div class="text-fifa-blue font-bold">{assists}</div>
                            <div class="text-gray-500 text-xs">Assists</div>
                        </div>
                        <div class="text-center">
                            <div class="text-gray-400 font-bold">{played}</div>
                            <div class="text-gray-500 text-xs">Matches</div>
                        </div>
                    </div>
                </div>
                """
            st.markdown(f'<div class="space-y-3">{scorer_cards}</div>', unsafe_allow_html=True)

            st.markdown(section_header("Top Assisters"), unsafe_allow_html=True)
            assisters = football_service.get_top_assisters(limit=5)
            if assisters:
                assist_cards = ""
                for i, assister in enumerate(assisters):
                    player_name = html.escape(assister.get("player", {}).get("name", "Unknown"))
                    team_name = html.escape(assister.get("team", {}).get("name", "Unknown"))
                    assists = assister.get("assists", 0)
                    assist_cards += f"""
                    <div class="glass-card p-3 flex items-center justify-between">
                        <div>
                            <span class="text-fifa-green font-bold mr-2">#{i + 1}</span>
                            <span class="text-white font-semibold">{player_name}</span>
                            <span class="text-gray-400 text-xs ml-2">{team_name}</span>
                        </div>
                        <div class="text-fifa-blue font-bold">{assists} assists</div>
                    </div>
                    """
                st.markdown(f'<div class="space-y-2">{assist_cards}</div>', unsafe_allow_html=True)
        else:
            st.info("No scorer data available.")

    with tab4:
        st.markdown(section_header("Tournament Teams"), unsafe_allow_html=True)
        teams = cached_get_teams()

        if not teams:
            st.info("No team data available.")
        else:
            team_options = {f"{t['name']} ({t['shortName']})": t["id"] for t in teams}
            selected_label = st.selectbox("Select a team", options=list(team_options.keys()), key="team_select")
            team_id = team_options.get(selected_label)

            if team_id:
                team = cached_get_team_detail(team_id)
                roster = cached_get_team_roster(team_id)
                schedule = cached_get_team_schedule(team_id)
                injuries = football_service.get_team_injuries(team_id)

                if team:
                    team_name = html.escape(str(team.get("name", "Unknown")))
                    short_name = html.escape(str(team.get("shortName", "UNK")))
                    logo = team.get("logo", "")
                    record = html.escape(str(team.get("record", "")))
                    group = html.escape(str(team.get("group", "")))

                    logo_html = (
                        f'<img src="{html.escape(logo)}" alt="{team_name}" '
                        f'style="width: 64px; height: 64px; border-radius: 8px;" referrerpolicy="no-referrer">'
                        if logo else '<span class="text-4xl">🏳️</span>'
                    )

                    st.markdown(
                        f"""
                        <div class="glass-card p-6 mb-4">
                            <div class="flex items-center gap-4 mb-4">
                                {logo_html}
                                <div>
                                    <h3 class="text-white text-2xl font-bold">{team_name}</h3>
                                    <div class="text-gray-400">{short_name}</div>
                                </div>
                            </div>
                            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                                <div>
                                    <div class="text-gray-400 text-xs uppercase">Record</div>
                                    <div class="text-white font-semibold">{record or "N/A"}</div>
                                </div>
                                <div>
                                    <div class="text-gray-400 text-xs uppercase">Group</div>
                                    <div class="text-white font-semibold">{group or "N/A"}</div>
                                </div>
                                <div>
                                    <div class="text-gray-400 text-xs uppercase">Squad Size</div>
                                    <div class="text-fifa-green font-semibold">{len(roster)}</div>
                                </div>
                                <div>
                                    <div class="text-gray-400 text-xs uppercase">Matches Played</div>
                                    <div class="text-white font-semibold">{len(schedule)}</div>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                sub_roster, sub_schedule, sub_injuries = st.tabs(["👤 Roster", "📅 Schedule", "🏥 Injuries"])

                with sub_roster:
                    if roster:
                        roster_rows = ""
                        for player in roster:
                            p_name = html.escape(player.get("name", ""))
                            pos = html.escape(player.get("position", ""))
                            jersey = player.get("jersey", "")
                            age = player.get("age", "")
                            roster_rows += f"""
                            <tr class="border-b border-white/5">
                                <td class="p-2 text-fifa-gold font-bold">{jersey}</td>
                                <td class="p-2 text-white">{p_name}</td>
                                <td class="p-2 text-gray-400">{pos}</td>
                                <td class="p-2 text-gray-400 text-center">{age or "—"}</td>
                            </tr>
                            """
                        st.markdown(
                            f"""
                            <div class="glass-card overflow-hidden">
                                <table class="w-full text-sm">
                                    <thead>
                                        <tr class="border-b border-white/10">
                                            <th class="p-2 text-gray-400 text-xs">#</th>
                                            <th class="p-2 text-gray-400 text-xs text-left">Player</th>
                                            <th class="p-2 text-gray-400 text-xs">Pos</th>
                                            <th class="p-2 text-gray-400 text-xs">Age</th>
                                        </tr>
                                    </thead>
                                    <tbody>{roster_rows}</tbody>
                                </table>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    else:
                        st.info("Roster not available.")

                with sub_schedule:
                    if schedule:
                        _render_match_cards(schedule, "SCHEDULED")
                    else:
                        st.info("Schedule not available.")

                with sub_injuries:
                    if injuries:
                        for inj in injuries:
                            st.markdown(
                                f"- **{html.escape(inj.get('player', ''))}** — "
                                f"{html.escape(inj.get('status', ''))}: {html.escape(inj.get('detail', ''))}"
                            )
                    else:
                        st.success("No injuries reported for this team.")

            team_grid = ""
            for t in teams:
                t_name = html.escape(t.get("name", ""))
                t_abbr = html.escape(t.get("shortName", ""))
                t_logo = t.get("logo", "")
                logo_small = (
                    f'<img src="{html.escape(t_logo)}" alt="{t_name}" '
                    f'style="width: 32px; height: 32px;" referrerpolicy="no-referrer">'
                    if t_logo else "🏳️"
                )
                team_grid += f"""
                <div class="glass-card p-3 flex items-center gap-3">
                    {logo_small}
                    <div>
                        <div class="text-white font-semibold text-sm">{t_name}</div>
                        <div class="text-gray-500 text-xs">{t_abbr}</div>
                    </div>
                </div>
                """
            st.markdown(section_header("All Teams"), unsafe_allow_html=True)
            st.markdown(
                f'<div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">{team_grid}</div>',
                unsafe_allow_html=True,
            )

    with tab5:
        st.markdown(section_header("Latest News"), unsafe_allow_html=True)
        news = cached_get_news(limit=6)
        if news:
            news_cards = ""
            for article in news:
                headline = html.escape(article.get("headline", ""))
                description = html.escape(article.get("description", "")[:200])
                link = html.escape(article.get("link", ""))
                news_cards += f"""
                <div class="glass-card p-4">
                    <h4 class="text-white font-semibold mb-2">{headline}</h4>
                    <p class="text-gray-400 text-sm mb-2">{description}</p>
                    {"<a href='" + link + "' target='_blank' rel='noopener' class='text-fifa-green text-sm hover:underline'>Read more →</a>" if link else ""}
                </div>
                """
            st.markdown(f'<div class="space-y-3">{news_cards}</div>', unsafe_allow_html=True)
        else:
            st.info("No news available at the moment.")

    with tab6:
        st.markdown(section_header("Knockout Stage Results"), unsafe_allow_html=True)
        knockout_matches = football_service.get_matches(date_range="20260709-20260720")
        finished_knockout = [m for m in knockout_matches if m.get("status") == "FINISHED"]
        upcoming_knockout = [m for m in knockout_matches if m.get("status") == "SCHEDULED"]

        if finished_knockout:
            st.markdown(section_header("Completed Knockout Matches"), unsafe_allow_html=True)
            _render_match_cards(finished_knockout, "FINISHED")

        if upcoming_knockout:
            st.markdown(section_header("Upcoming Knockout Matches"), unsafe_allow_html=True)
            _render_match_cards(upcoming_knockout, "SCHEDULED", show_summary=True)

        if not finished_knockout and not upcoming_knockout:
            st.info("No knockout stage data available.")

    with tab7:
        st.markdown(section_header("Season Calendar"), unsafe_allow_html=True)
        if calendar:
            for entry in calendar:
                label = entry.get("label", "")
                detail = entry.get("detail", "")
                start = entry.get("startDate", "")
                end = entry.get("endDate", "")
                is_current = label.lower() in stage.lower() or stage.lower() in label.lower()
                marker = " 🟢 Current" if is_current else ""
                st.markdown(f"**{label}**{marker} — {detail} ({start} → {end})")
        else:
            st.info("Calendar not available.")

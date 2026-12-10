import datetime
import streamlit as st
from lunar_python import Solar
from lunar_python.util import LunarUtil

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
COLOR = {"木": "#4caf50", "火": "#ef5350", "土": "#e0a040", "金": "#e8c630", "水": "#4a90e2"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
SEASONS = [("立春", 1, 20), ("立夏", 4, 20), ("立秋", 7, 20), ("立冬", 10, 20)]

GROUP = {"申":"申子辰","子":"申子辰","辰":"申子辰","寅":"寅午戌","午":"寅午戌","戌":"寅午戌",
         "巳":"巳酉丑","酉":"巳酉丑","丑":"巳酉丑","亥":"亥卯未","卯":"亥卯未","未":"亥卯未"}
TAOHUA = {"申子辰":"酉","寅午戌":"卯","巳酉丑":"午","亥卯未":"子"}
YIMA   = {"申子辰":"寅","寅午戌":"申","巳酉丑":"亥","亥卯未":"巳"}
HUAGAI = {"申子辰":"辰","寅午戌":"戌","巳酉丑":"丑","亥卯未":"未"}
TIANYI = {"甲":"丑未","戊":"丑未","庚":"丑未","乙":"子申","己":"子申",
          "丙":"亥酉","丁":"亥酉","辛":"寅午","壬":"卯巳","癸":"卯巳"}
WENCHANG = {"甲":"巳","乙":"午","丙":"申","丁":"酉","戊":"申","己":"酉","庚":"亥","辛":"子","壬":"寅","癸":"卯"}


def shensha(ec):
    names = ["年柱", "月柱", "日柱", "時柱"]
    zhis = [ec.getYearZhi(), ec.getMonthZhi(), ec.getDayZhi(), ec.getTimeZhi()]
    res = []

    def scan(title, targets):
        hit = [f"{names[i]}({z})" for i, z in enumerate(zhis) if z in targets]
        if hit:
            res.append(f"**{title}**:{'、'.join(hit)}")

    for base in dict.fromkeys([ec.getYearZhi(), ec.getDayZhi()]):
        g = GROUP[base]
        scan("桃花", TAOHUA[g]); scan("驛馬", YIMA[g]); scan("華蓋", HUAGAI[g])
    for base in dict.fromkeys([ec.getYearGan(), ec.getDayGan()]):
        scan("天乙貴人", TIANYI[base]); scan("文昌", WENCHANG[base])
    return list(dict.fromkeys(res))


def relation(g, z):
    s, b = LunarUtil.WU_XING_GAN[g], LunarUtil.WU_XING_ZHI[z]
    if s == b: return "="
    if SHENG[s] == b: return "↓生"
    if SHENG[b] == s: return "↑生"
    if KE[s] == b: return "↓剋"
    return "↑剋"


def card(label, gz, cls=""):
    g, z = gz[0], gz[1]
    cg, cz = COLOR[LunarUtil.WU_XING_GAN[g]], COLOR[LunarUtil.WU_XING_ZHI[z]]
    return (f'<div class="c {cls}"><div class="l">{label}</div>'
            f'<div class="g" style="color:{cg}">{g}</div>'
            f'<div class="r">{relation(g, z)}</div>'
            f'<div class="g" style="color:{cz}">{z}</div></div>')


def season_card(name, t, gz):
    g, z = gz[0], gz[1]
    cg, cz = COLOR[LunarUtil.WU_XING_GAN[g]], COLOR[LunarUtil.WU_XING_ZHI[z]]
    return (f'<div class="c"><div class="l">{name}</div>'
            f'<div class="r">{t.month}/{t.day}<br>{t:%H:%M}</div>'
            f'<div class="g" style="color:{cg}">{g}</div>'
            f'<div class="g" style="color:{cz}">{z}</div></div>')


def to_dt(s):
    return datetime.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute(), 0)


def to_solar(dt):
    return Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, 0)


def shift_year(dt, n):
    y = dt.year + n
    try:
        return dt.replace(year=y)
    except ValueError:
        return dt.replace(year=y, day=28)


def shift_month(dt, n):
    cur = to_solar(dt)
    jie = cur.getLunar().getNextJie(True) if n > 0 else cur.getLunar().getPrevJie(True)
    base = to_dt(jie.getSolar())
    return base + datetime.timedelta(days=1) if n > 0 else base - datetime.timedelta(days=1)


def pillars_text(dt):
    e = to_solar(dt).getLunar().getEightChar()
    return f"{e.getYear()}年 {e.getMonth()}月 {e.getDay()}日 {e.getTime()}時"


def jie_time(y, m, d):
    s = Solar.fromYmdHms(y, m, d, 0, 0, 0).getLunar().getNextJie(False).getSolar()
    return datetime.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute(), 0)


def lichun(y):
    return jie_time(y, 1, 20)


def month_gz_at(t):
    return to_solar(t + datetime.timedelta(minutes=1)).getLunar().getEightChar().getMonth()


def now_dt():
    return datetime.datetime.now().replace(second=0, microsecond=0)


st.set_page_config(page_title="八字排盤", page_icon="🔮", layout="centered")
st.markdown("""<style>
.block-container{padding:1.2rem .5rem 3rem !important;max-width:720px}
h1{font-size:1.5rem !important}
div[data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important;gap:4px !important}
div[data-testid="stColumn"]{min-width:0 !important;flex:1 1 0 !important}
div[data-testid="stColumn"] button{padding:0 !important;min-height:34px;margin-bottom:3px;width:100%}
div[data-testid="stColumn"] button p{font-size:18px;line-height:1}
.row{display:flex;gap:4px;padding:4px 0}
.c{flex:1 1 0;min-width:0;background:#1c1c1c;border:1px solid #333;border-radius:10px;text-align:center;padding:6px 0}
.c.first{border-left:2px dashed #999}
.c.sp{visibility:hidden;border:none;background:none}
.l{color:#bbb;font-size:clamp(10px,3vw,14px)}
.g{font-size:clamp(20px,7.5vw,38px);font-weight:700;line-height:1.25}
.r{color:#ddd;font-size:clamp(9px,2.6vw,13px);margin:1px 0}
.info{background:#1c1c1c;border:1px solid #333;border-radius:10px;padding:8px 10px;font-size:13px;line-height:1.7;margin:4px 0;color:#eee}
.info b{color:#fff}
.vt{overflow-x:auto;margin:6px 0}
.vt table{border-collapse:collapse;width:100%}
.vt th,.vt td{border:1px solid #666;text-align:center;padding:5px 6px;white-space:nowrap;font-size:13px}
.vt th{background:#262626;color:#eee;font-weight:600}
</style>""", unsafe_allow_html=True)

st.title("🔮 八字排盤")

with st.expander("出生資料", expanded=not st.session_state.get("calc")):
    c1, c2 = st.columns(2)
    date = c1.date_input("出生日期", datetime.date(1990, 1, 1),
                     min_value=datetime.date(1900, 1, 1), max_value=datetime.date(2100, 12, 31))
    time = c2.time_input("出生時間(當地時間)", datetime.time(12, 0))
    gender = st.radio("性別", ["男", "女"], horizontal=True)
    late_zi = st.checkbox("晚子時(23點後)日柱算翌日", value=False)
    dst = st.checkbox(
        "出生時為夏令時間(排盤前減 1 小時)", value=False,
        help="香港在 1941 至 1979 年間部分年份實施夏令時間。如果出生證明上的時間是當時的夏令鐘面時間,請勾選。")
    st.caption("註:香港在 1941 至 1979 年間部分年份實施夏令時間。")
    if 1941 <= date.year <= 1979 and not dst:
        st.warning("出生年份在 1941 至 1979 年間,如出生時正值夏令時間,請勾選上面的選項。")
    if st.button("排八字", type="primary", use_container_width=True):
        st.session_state.calc = True
        st.session_state.cursor = now_dt()
        st.session_state.hoff = 0

if st.session_state.get("calc"):
    birth = datetime.datetime.combine(date, time)
    if dst:
        birth -= datetime.timedelta(hours=1)
    solar = Solar.fromYmdHms(birth.year, birth.month, birth.day, birth.hour, birth.minute, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    ec.setSect(1 if late_zi else 2)
    yun = ec.getYun(1 if gender == "男" else 0)
    dayuns = [d for d in yun.getDaYun() if d.getIndex() > 0]

    def find_dayun(year):
        for i, d in enumerate(dayuns):
            if d.getStartYear() <= year <= d.getEndYear():
                return i
        return 0 if year < dayuns[0].getStartYear() else len(dayuns) - 1

    def move(kind, n):
        c = st.session_state.cursor
        if kind == "dy":
            i = min(max(find_dayun(c.year) + n, 0), len(dayuns) - 1)
            st.session_state.cursor = c.replace(year=dayuns[i].getStartYear(), day=min(c.day, 28))
        elif kind == "ly":
            st.session_state.cursor = shift_year(c, n)
        elif kind == "lm":
            st.session_state.cursor = shift_month(c, n)
        elif kind == "ld":
            st.session_state.cursor = c + datetime.timedelta(days=n)
        elif kind == "lh":
            st.session_state.cursor = c + datetime.timedelta(hours=2 * n)
        elif kind == "bh":
            st.session_state.hoff += n

    def reset():
        st.session_state.cursor = now_dt()
        st.session_state.hoff = 0

    now = now_dt()
    cur = st.session_state.cursor
    cur_ec = to_solar(cur).getLunar().getEightChar()
    dy = dayuns[find_dayun(cur.year)]

    st.markdown(
        f'<div class="info"><b>當前</b> {now:%Y-%m-%d %H:%M}　{pillars_text(now)}<br>'
        f'<b>調整後</b> {cur:%Y-%m-%d %H:%M}　{pillars_text(cur)}　'
        f'大運 {dy.getGanZhi()}({dy.getStartYear()}-{dy.getEndYear()})</div>',
        unsafe_allow_html=True)
    st.button("回到現在", on_click=reset, use_container_width=True)

    slots = [("時", "bh"), None, None, None,
             ("大運", "dy"), ("流年", "ly"), ("流月", "lm"), ("流日", "ld"), ("流時", "lh")]
    for col, slot in zip(st.columns(9), slots):
        if slot:
            name, kind = slot
            col.button("−", key=f"{kind}-", on_click=move, args=(kind, -1), use_container_width=True)
            col.button("＋", key=f"{kind}+", on_click=move, args=(kind, 1), use_container_width=True)

    gi, zi = GAN.index(ec.getTimeGan()), ZHI.index(ec.getTimeZhi())
    off = st.session_state.hoff
    hour_gz = GAN[(gi + off) % 10] + ZHI[(zi + off) % 12]

    html = '<div class="row">'
    html += card("時", hour_gz) + card("日", ec.getDay()) + card("月", ec.getMonth()) + card("年", ec.getYear())
    html += card("大運", dy.getGanZhi(), "first") + card("流年", cur_ec.getYear()) + card("流月", cur_ec.getMonth())
    html += card("流日", cur_ec.getDay()) + card("流時", cur_ec.getTime()) + '</div>'
    st.markdown(html, unsafe_allow_html=True)

    ly = cur.year if cur >= lichun(cur.year) else cur.year - 1
    srow = '<div class="row">' + '<div class="c sp"></div>' * 5
    for name, m, dd in SEASONS:
        t = jie_time(ly, m, dd)
        srow += season_card(name, t, month_gz_at(t))
    srow += '</div>'
    st.markdown(srow, unsafe_allow_html=True)
    st.caption(f"{ly} 年四個季首節氣的交節時間,及該節起始的月柱干支")

    st.caption(f"出生:公曆 {solar.toYmdHms()}{'(已扣夏令 1 小時)' if dst else ''}　農曆 {lunar.toString()}　"
               f"大運 {dy.getStartAge()}-{dy.getEndAge()} 歲")

    st.subheader("神煞")
    for s in shensha(ec) or ["(此簡化表中沒有命中項目)"]:
        st.markdown("- " + s)
    st.write(f"{yun.getStartYear()} 年起運,{'順行' if yun.isForward() else '逆行'}")

    dg = ec.getDayGan()

    def vtable(items, extra=None):
        th = "".join(f'<th>{h}</th>' for h, _ in items)

        def colored(idx, mapping):
            out = ""
            for _, gz in items:
                ch = gz[idx]
                out += f'<td style="color:{COLOR[mapping[ch]]};font-weight:700;font-size:18px">{ch}</td>'
            return out

        shi = "".join(f'<td>{LunarUtil.SHI_SHEN.get(dg + gz[0], "")}</td>' for _, gz in items)
        ext = "".join(
            "<tr>" + "".join(f'<td><small>{c}</small></td>' for c in row) + "</tr>"
            for row in (extra or []))
        return (f'<div class="vt"><table><tr>{th}</tr>'
                f'<tr>{colored(0, LunarUtil.WU_XING_GAN)}</tr>'
                f'<tr>{colored(1, LunarUtil.WU_XING_ZHI)}</tr>'
                f'<tr>{shi}</tr>{ext}</table></div>')

    st.subheader("大運總表")
    st.markdown(vtable([
        (f"{d.getStartYear()}-{d.getEndYear()}<br><small>{d.getStartAge()}-{d.getEndAge()}歲</small>", d.getGanZhi())
        for d in dayuns
    ]), unsafe_allow_html=True)

    st.subheader("流年總表")
    li_now = now.year if now >= lichun(now.year) else now.year - 1
    st.caption("流年以立春交節時刻換年,立春前仍屬上一年。★ 為現在所屬的流年。")
    for d in dayuns:
        lns = d.getLiuNian()
        label = f"{d.getGanZhi()}運　{d.getStartYear()}-{d.getEndYear()}"
        with st.expander(label, expanded=(d.getStartYear() <= li_now <= d.getEndYear())):
            items = [(f"{ln.getYear()}{'★' if ln.getYear() == li_now else ''}"
                      f"<br><small>{ln.getAge()}歲</small>", ln.getGanZhi()) for ln in lns]
            extra = []
            for name, m, dd in SEASONS:
                row = []
                for ln in lns:
                    t = jie_time(ln.getYear(), m, dd)
                    row.append(f"{name}<br>{t.month}/{t.day} {t:%H:%M}")
                extra.append(row)
            st.markdown(vtable(items, extra), unsafe_allow_html=True)

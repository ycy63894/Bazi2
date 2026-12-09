import datetime
import pandas as pd
import streamlit as st
from lunar_python import Solar
from lunar_python.util import LunarUtil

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

def col(gz, day_gan):
    if not gz:
        return ["", "", "", "", ""]
    g, z = gz[0], gz[1]
    return [g, z, LunarUtil.WU_XING_GAN[g] + LunarUtil.WU_XING_ZHI[z],
            LunarUtil.NAYIN.get(gz, ""), LunarUtil.SHI_SHEN.get(day_gan + g, "")]

st.set_page_config(page_title="八字排盤", page_icon="🔮", layout="centered")
st.title("🔮 八字排盤")

c1, c2 = st.columns(2)
date = c1.date_input("出生日期", datetime.date(1990, 1, 1),
                     min_value=datetime.date(1900, 1, 1), max_value=datetime.date(2100, 12, 31))
time = c2.time_input("出生時間(當地時間)", datetime.time(12, 0))
gender = st.radio("性別", ["男", "女"], horizontal=True)
late_zi = st.checkbox("晚子時(23點後)日柱算翌日", value=False)

if st.button("排八字", type="primary", use_container_width=True):
    st.session_state.calc = True
    st.session_state.pop("ln_year", None)

if st.session_state.get("calc"):
    solar = Solar.fromYmdHms(date.year, date.month, date.day, time.hour, time.minute, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    ec.setSect(1 if late_zi else 2)
    yun = ec.getYun(1 if gender == "男" else 0)
    dayuns = [d for d in yun.getDaYun() if d.getIndex() > 0]
    lns = [ln for d in dayuns for ln in d.getLiuNian()]
    years = [ln.getYear() for ln in lns]

    if "ln_year" not in st.session_state:
        now = datetime.date.today().year
        st.session_state.ln_year = min(max(now, years[0]), years[-1])
    y = st.session_state.ln_year

    def find_dayun(year):
        for i, d in enumerate(dayuns):
            if d.getStartYear() <= year <= d.getEndYear():
                return i
        return 0 if year < dayuns[0].getStartYear() else len(dayuns) - 1

    def step_ln(n):
        st.session_state.ln_year = min(max(st.session_state.ln_year + n, years[0]), years[-1])

    def step_dy(n):
        i = min(max(find_dayun(st.session_state.ln_year) + n, 0), len(dayuns) - 1)
        st.session_state.ln_year = dayuns[i].getStartYear()

    di = find_dayun(y)
    dy = dayuns[di]
    ln = lns[years.index(y)]

    st.caption(f"公曆 {solar.toYmdHms()}　農曆 {lunar.toString()}")

    b1, b2, b3, b4, b5, b6 = st.columns(6)
    b1.button("大運 ◀", on_click=step_dy, args=(-1,), use_container_width=True)
    b2.button("大運 ▶", on_click=step_dy, args=(1,), use_container_width=True)
    b3.button("流年 ◀", on_click=step_ln, args=(-1,), use_container_width=True)
    b4.button("流年 ▶", on_click=step_ln, args=(1,), use_container_width=True)
    b5.button("流年 -10", on_click=step_ln, args=(-10,), use_container_width=True)
    b6.button("流年 +10", on_click=step_ln, args=(10,), use_container_width=True)

    dg = ec.getDayGan()
    cols = {
        f"大運 {dy.getStartYear()}-{dy.getEndYear()}": col(dy.getGanZhi(), dg),
        f"流年 {y}": col(ln.getGanZhi(), dg),
        "年柱": col(ec.getYear(), dg),
        "月柱": col(ec.getMonth(), dg),
        "日柱": col(ec.getDay(), dg),
        "時柱": col(ec.getTime(), dg),
    }
    cols["日柱"][4] = "日主"
    df = pd.DataFrame(cols, index=["天干", "地支", "五行", "納音", "十神(天干)"])
    st.subheader("四柱")
    st.table(df)
    st.caption(f"大運 {dy.getStartAge()}-{dy.getEndAge()} 歲;流年 {y} 年 {ln.getAge()} 歲")

    st.subheader("神煞")
    for s in shensha(ec) or ["(此簡化表中沒有命中項目)"]:
        st.markdown("- " + s)
    st.write(f"{yun.getStartYear()} 年起運,{'順行' if yun.isForward() else '逆行'}")

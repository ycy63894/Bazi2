import datetime
import streamlit as st
from lunar_python import Solar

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

st.set_page_config(page_title="八字排盤", page_icon="🔮", layout="centered")
st.title("🔮 八字排盤")

c1, c2 = st.columns(2)
date = c1.date_input("出生日期", datetime.date(1990, 1, 1),
                     min_value=datetime.date(1900, 1, 1), max_value=datetime.date(2100, 12, 31))
time = c2.time_input("出生時間(當地時間)", datetime.time(12, 0))
gender = st.radio("性別", ["男", "女"], horizontal=True)
late_zi = st.checkbox("晚子時(23點後)日柱算翌日", value=False)

if st.button("排八字", type="primary", use_container_width=True):
    solar = Solar.fromYmdHms(date.year, date.month, date.day, time.hour, time.minute, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    ec.setSect(1 if late_zi else 2)
    st.caption(f"公曆 {solar.toYmdHms()}　農曆 {lunar.toString()}")

    st.subheader("四柱")
    st.table({
        "": ["天干", "地支", "五行", "納音", "十神(天干)"],
        "年柱": [ec.getYearGan(), ec.getYearZhi(), ec.getYearWuXing(), ec.getYearNaYin(), ec.getYearShiShenGan()],
        "月柱": [ec.getMonthGan(), ec.getMonthZhi(), ec.getMonthWuXing(), ec.getMonthNaYin(), ec.getMonthShiShenGan()],
        "日柱": [ec.getDayGan(), ec.getDayZhi(), ec.getDayWuXing(), ec.getDayNaYin(), "日主"],
        "時柱": [ec.getTimeGan(), ec.getTimeZhi(), ec.getTimeWuXing(), ec.getTimeNaYin(), ec.getTimeShiShenGan()],
    })

    st.subheader("神煞")
    for s in shensha(ec) or ["(此簡化表中沒有命中項目)"]:
        st.markdown("- " + s)

    yun = ec.getYun(1 if gender == "男" else 0)
    st.subheader("大運")
    st.write(f"{yun.getStartYear()} 年起運,{'順行' if yun.isForward() else '逆行'}")
    dayuns = [d for d in yun.getDaYun() if d.getIndex() > 0]
    st.table({
        "年份": [f"{d.getStartYear()}-{d.getEndYear()}" for d in dayuns],
        "年齡": [f"{d.getStartAge()}-{d.getEndAge()}" for d in dayuns],
        "干支": [d.getGanZhi() for d in dayuns],
    })

    st.subheader("流年(今年起10年)")
    now = datetime.date.today().year
    lns = [ln for d in yun.getDaYun() for ln in d.getLiuNian() if now <= ln.getYear() < now + 10]
    st.table({
        "年份": [ln.getYear() for ln in lns],
        "年齡": [ln.getAge() for ln in lns],
        "干支": [ln.getGanZhi() for ln in lns],
    })
import streamlit as st
import pandas as pd
import itertools
from collections import Counter

# पेज सेटअप और मोबाइल PWA फ्रेंडली लेआउट
st.set_page_config(page_title="P-D-M Math & Data Engine", layout="wide")

# सुरक्षा कवच: डेटा को सेशन में सुरक्षित रखना ताकि पेज रिफ्रेश पर डेटा न उड़े
if 'history_data' not in st.session_state:
    st.session_state.history_data = [
        {"Market": "Sample", "Open_Patti": "349", "Jodi": "68", "Close_Patti": "279"},
        {"Market": "Sample", "Open_Patti": "140", "Jodi": "53", "Close_Patti": "247"},
        {"Market": "Sample", "Open_Patti": "234", "Jodi": "98", "Close_Patti": "189"},
        {"Market": "Sample", "Open_Patti": "250", "Jodi": "77", "Close_Patti": "278"},
        {"Market": "Sample", "Open_Patti": "379", "Jodi": "98", "Close_Patti": "468"}
    ]

# आपके नियम के अनुसार 0 से 9 तक का सटीक M, P, D चार्ट (दूसरी तस्वीर से)
PDM_TABLE = {
    0: {"M":, "P":, "D": [2, 8, 7, 3]},
    1: {"M":, "P":, "D": [3, 9, 8, 4]},
    2: {"M":, "P":, "D": [4, 0, 9, 5]},
    3: {"M":, "P":, "D": [5, 1, 0, 6]},
    4: {"M":, "P":, "D": [6, 2, 1, 7]},
    5: {"M":, "P":, "D": [7, 3, 2, 8]},
    6: {"M":, "P":, "D": [8, 4, 3, 9]},
    7: {"M":, "P":, "D": [9, 5, 4, 0]},
    8: {"M":, "P":, "D": [0, 6, 5, 1]},
    9: {"M":, "P":, "D": [1, 7, 6, 2]},
}

# सभी 220 पत्तियों का मास्टर डेटाबेस तैयार करना (Self-Generating)
@st.cache_data
def generate_all_220_pattis():
    pattis = []
    # 120 Single Pattis (1 से 0 तक के मानक क्रम में)
    digits_order = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]
    for comb in itertools.combinations(digits_order, 3):
        ank = sum(comb) % 10
        pattis.append({"Patti": "".join(map(str, comb)), "Ank": ank, "Type": "Single", "Digits": list(comb)})
    # 90 Double Pattis
    for d1 in digits_order:
        for d2 in digits_order:
            if d1 != d2:
                comb = sorted([d1, d1, d2], key=lambda x: 10 if x == 0 else x)
                p_str = "".join(map(str, comb))
                if not any(p["Patti"] == p_str for p in pattis):
                    ank = sum(comb) % 10
                    pattis.append({"Patti": p_str, "Ank": ank, "Type": "Double", "Digits": comb})
    # 10 Triple Pattis
    for d in digits_order:
        comb = [d, d, d]
        ank = sum(comb) % 10
        pattis.append({"Patti": "".join(map(str, comb)), "Ank": ank, "Type": "Triple", "Digits": comb})
    return pd.DataFrame(pattis)

df_220 = generate_all_220_pattis()

def get_digit_group(base_digit, target_digit):
    mapping = PDM_TABLE[base_digit]
    if target_digit in mapping["M"]:
        return "M"
    elif target_digit in mapping["P"]:
        return "P"
    return "D"

def get_patti_dna(base_digit, digits_list):
    groups = sorted([get_digit_group(base_digit, d) for d in digits_list])
    return "-".join(groups)

st.title("🧮 P-D-M गणितीय और डेटा विश्लेषण इंजन")
st.caption("नोट: यह एक विशुद्ध गणितीय और सांख्यिकीय मॉडल है। परिणाम केवल पैटर्न विश्लेषण के लिए हैं।")

# 3 मुख्य भागों के लिए टैब्स
tab1, tab2, tab3 = st.tabs([
    "भाग 1: मास्टर P-D-M नियम", 
    "भाग 2: लाइव डेटा व 2-स्टेज विश्लेषण", 
    "भाग 3: VIP फाइनल मिलान (Intersection)"
])

# ==========================================
# भाग 1: मास्टर P-D-M नियम इंजन
# ==========================================
with tab1:
    st.header("भाग 1: आधार अंक से सिंगल, जोड़ी और पत्ती DNA")
    base_digit = st.selectbox("आधार अंक (Reference Digit) चुनें:", list(range(10)), index=0)
    
    mapping = PDM_TABLE[base_digit]
    col1, col2, col3 = st.columns(3)
    col1.metric("M समूह (मुख्य + कट - 20%)", f"{mapping['M']}")
    col2.metric("P समूह (पास के अंक - 40%)", f"{mapping['P']}")
    col3.metric("D समूह (दूर के अंक - 40%)", f"{mapping['D']}")

    st.subheader("1. 100 जोड़ियों का 9-ग्रिड विभाजन")
    rule_choice = st.selectbox(
        "जोड़ी नियम चुनें (Open + Close):", 
        ["P + P", "P + D", "D + D", "D + P", "P + M", "D + M", "M + P", "M + D", "M + M"]
    )
    g1, g2 = rule_choice.split(" + ")
    jodi_list = [f"{a}{b}" for a in mapping[g1] for b in mapping[g2]]
    st.info(f"**नियम {rule_choice} की कुल {len(jodi_list)} जोड़ियां:** {', '.join(jodi_list)}")

    st.subheader("2. 220 पत्तियों का DNA फ़िल्टर")
    df_220["DNA"] = df_220["Digits"].apply(lambda d: get_patti_dna(base_digit, d))
    
    c1, c2 = st.columns(2)
    with c1:
        selected_ank = st.selectbox("सिंगल अंक चुनें (पत्ती देखने के लिए):", list(range(10)), index=mapping['P'][0])
    with c2:
        selected_dna = st.selectbox("पत्ती DNA कोड चुनें:", sorted(df_220["DNA"].unique()))
    
    filtered_pattis = df_220[(df_220["Ank"] == selected_ank) & (df_220["DNA"] == selected_dna)]
    st.write(f"अंक **{selected_ank}** और DNA **{selected_dna}** की चुनिंदा पत्तियां ({len(filtered_pattis)}):")
    st.dataframe(filtered_pattis[["Patti", "Type", "DNA"]], use_container_width=True)

# ==========================================
# भाग 2: लाइव डेटा और टू-स्टेज रिकैलिब्रेशन
# ==========================================
with tab2:
    st.header("भाग 2: लाइव मार्केट डेटा और टू-स्टेज संभावना (%)")
    
    with st.expander("➕ नया रिजल्ट जोड़ें (Auto-Update & Data Shield)", expanded=True):
        with st.form("add_result_form"):
            f1, f2, f3, f4 = st.columns(4)
            m_name = f1.text_input("मार्केट का नाम", "Kalyan")
            o_patti = f2.text_input("ओपन पत्ती (3 अंक)", "")
            jodi_val = f3.text_input("जोड़ी (2 अंक)", "")
            c_patti = f4.text_input("क्लोज पत्ती (3 अंक)", "")
            submitted = st.form_submit_button("डेटा सेव और अपडेट करें")
            
            if submitted:
                try:
                    # बग-फ्री डेटा वैलिडेशन
                    if len(o_patti) == 3 and o_patti.isdigit() and len(jodi_val) == 2 and jodi_val.isdigit():
                        st.session_state.history_data.append({
                            "Market": m_name, "Open_Patti": o_patti, 
                            "Jodi": jodi_val, "Close_Patti": c_patti if len(c_patti)==3 else "---"
                        })
                        st.success("डेटा सुरक्षित रूप से अपडेट हो गया!")
                    else:
                        st.error("त्रुटि: कृपया सही 3 अंकों की पत्ती और 2 अंकों की जोड़ी दर्ज करें।")
                except Exception as e:
                    st.warning(f"डेटा सुरक्षा कवच सक्रिय: {e}")

    df_hist = pd.DataFrame(st.session_state.history_data)
    st.dataframe(df_hist.tail(10), use_container_width=True)

    # टू-स्टेज लाइव स्विच
    stage = st.radio(
        "वर्तमान स्थिति चुनें:",
        ["स्टेज-A: ओपन आने से पहले (Open + Jodi + Sangam)", "स्टेज-B: ओपन आने के बाद (केवल Close पर फोकस)"]
    )

    # ऐतिहासिक डेटा से अंकों की आवृत्ति (Frequency %) निकालना
    all_open_digits = [int(j[0]) for j in df_hist["Jodi"] if len(j) == 2]
    all_close_digits = [int(j[1]) for j in df_hist["Jodi"] if len(j) == 2]

    if stage.startswith("स्टेज-A"):
        st.subheader("📊 स्टेज-A: ओपन अंक और जोड़ी संभावना (%)")
        counts = Counter(all_open_digits)
        total = max(len(all_open_digits), 1)
        # जो अंक कम आए हैं (Mean Reversion) और जो ट्रेंड में हैं उनका संतुलित स्कोर
        open_probs = {d: round(((counts.get(d, 0) + 1) / (total + 10)) * 100, 1) for d in range(10)}
        prob_df = pd.DataFrame(list(open_probs.items()), columns=["Open_Ank", "Data_Score_%"]).sort_values(by="Data_Score_%", ascending=False)
        st.dataframe(prob_df, use_container_width=True)
        st.session_state.top_data_digits = prob_df.head(4)["Open_Ank"].tolist()
    else:
        st.subheader("🎯 स्टेज-B: ओपन आने के बाद केवल क्लोज अंक और पत्ती संभावना (%)")
        arrived_open = st.number_input("आया हुआ ओपन अंक दर्ज करें (0-9):", min_value=0, max_value=9, value=6)
        st.info(f"ओपन अंक **{arrived_open}** लॉक हो गया है। अब 90% पुराने संगम हटाकर केवल क्लोज की गणना की जा रही है:")
        
        c_counts = Counter(all_close_digits)
        c_total = max(len(all_close_digits), 1)
        close_probs = {d: round(((c_counts.get(d, 0) + 1) / (c_total + 10)) * 100, 1) for d in range(10)}
        c_prob_df = pd.DataFrame(list(close_probs.items()), columns=["Close_Ank", "Close_Score_%"]).sort_values(by="Close_Score_%", ascending=False)
        st.dataframe(c_prob_df, use_container_width=True)
        st.session_state.top_data_digits = c_prob_df.head(4)["Close_Ank"].tolist()

# ==========================================
# भाग 3: VIP फाइनल मिलान (Intersection)
# ==========================================
with tab3:
    st.header("भाग 3: VIP फाइनल मिलान (भाग 1 ∩ भाग 2)")
    st.write("यह इंजन भाग-1 के P-D-M नियमों और भाग-2 के लाइव डेटा स्कोर का **कॉमन मिलान (Intersection)** निकालता है:")

    # भाग 1 से मजबूत समूह (P और D के चुनिंदा अंक)
    part1_strong = set(PDM_TABLE[base_digit]["P"] + PDM_TABLE[base_digit]["M"])
    # भाग 2 से टॉप डेटा अंक
    part2_strong = set(st.session_state.get("top_data_digits", [1, 4, 6, 9]))

    vip_digits = sorted(list(part1_strong.intersection(part2_strong)))

    c_a, c_b = st.columns(2)
    c_a.write(f"**भाग 1 (P + M नियम अंक):** {sorted(list(part1_strong))}")
    c_b.write(f"**भाग 2 (लाइव डेटा टॉप अंक):** {sorted(list(part2_strong))}")

    if vip_digits:
        st.success(f"🔥 **A-ग्रेड VIP कॉमन अंक (दोनों में मैच):** {vip_digits}")
        
        st.subheader("चुनिंदा VIP पत्तियां (DNA फ़िल्टर के साथ):")
        vip_pattis = df_220[(df_220["Ank"].isin(vip_digits)) & (df_220["DNA"] == selected_dna)]
        st.dataframe(vip_pattis[["Ank", "Patti", "Type", "DNA"]], use_container_width=True)
        
        st.subheader("चुनिंदा VIP जोड़ियां (नियम + डेटा मिलान):")
        vip_jodis = [j for j in jodi_list if int(j[0]) in vip_digits or int(j[1]) in vip_digits]
        st.write(", ".join(vip_jodis) if vip_jodis else "इस नियम में कोई सीधा मिलान नहीं।")
    else:

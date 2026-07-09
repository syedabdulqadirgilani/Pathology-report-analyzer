import streamlit as st
import re
from collections import Counter
import pandas as pd

st.set_page_config(page_title="Pathology Report Analyzer", layout="wide")

st.title("Pathology Report Analyzer")
st.caption("Simple tool to organize and search pathology report text. No AI, no diagnosis — just data organization.")

# ---------- Sample data (from the two case reports) ----------
CASE_1 = """CLINICAL
R breast recurrent new growth. (1992 primary). Multiple parallel incisions on the deep aspect for fixation. Redo skin flap + fat necrosis

MACROSCOPY
A Nipple bearing ellipse of skin 210x110 with underlying breast tissue 230x160x70mm. Orientating suture is present marking lateral aspect of the specimen. On slicing the specimen, toward the lateral aspect of the breast there is a scar-like tumour 30mm in diameter with a haemorrhagic linear tract consistent with previous core biopsy.
20mm medial to the 30mm tumour there is another scar-like lesion, 12mm in diameter.
All resection margins are clear.
A1-2 30mm tumour, A3-4 corresponding deep margin, marked blue. A5-6 12mm lesion, A6-7 from central part of breast containing further tumour. A8 adjacent breast tissue. A9-10 Nipple
B Fat tissue 35x12mm without orientating sutures. AE
C Ellipse of skin 220x35mm variably pigmented and with thick dermis. RS
D Fatty tissue 100x55x25mm. No obvious lesion on macroscopic examination. RS
E two ellipses of skin 130x26mm and 11x20mm similar to specimen C. E1-2 larger specimen. E3-4 smaller. RS.

MICROSCOPY
A Histology confirms the site of previous biopsy as a haemorrhagic linear tract immediately adjacent the 30mm tumour seen on macroscopic examination which is an invasive ductal carcinoma grade 3 (T3, P3, M2=8). It shows an extensive central area of hyalinised necrosis but it is surrounded by multiple tumour emboli some with DCIS-like appearance. The 12mm lesion seen medially from the 30mm tumour is an area of fibrosis containing tumour emboli. This widespread vascular invasion involves the central part of the breast parenchyme but also the nipple. Here there are multiple emboli involving the dermis and subcutaneous fat tissue, but there is no evidence of Paget's disease. More than 1/3 of the breast is involved by vascular thrombosis meeting the criteria for an inflammatory carcinoma. Excision is complete by more than 5mm of resection margins.
QS for ER and PR was 0/8, Her-2 status negative on previous core biopsy, positive staining for CK5 present suggesting basal phenotype of carcinoma.
B Histology shows fibro-adipose tissue only. No breast lobules or atypical features are identified.
C, D, E. The epidermis is normal. There is widespread vascular invasion histologically similar to that seen in the sections taken from the nipple. Tumour emboli are seen involving mostly dermis and focally the subcutaneous fat tissue.

CONCLUSION
A Right mastectomy. Excised, triple negative, inflammatory carcinoma G3 (8) with widespread vascular invasion, 30mm.
B Tissue from upper edge of R mastectomy. No evidence of malignancy.
C Upper skin flap. D Fat tissue behind upper skin flap. E Lower skin flap.
Widespread vascular invasion in the dermis.
pT4d pNx"""

CASE_2 = """CLINICAL
Previous R breast intracystic papillary carcinoma.

MACROSCOPY
Three cores up to 15mm and fragments. AE

MICROSCOPY
This breast core shows an atypical intraductal proliferation with some papillary architecture arising in a dilated duct. The features do not amount to DCIS but have similarities with previous specimens which have been reviewed and compared with the current specimen.
The possibility of multifocal changes of ductal hyperplasia with varying degree of atypia amounting to intracystic papillary carcinoma similar to that seen in the WLE specimen cannot be excluded.
In view of the previous diagnosis of intracystic carcinoma this core is best assessed as B4.

CONCLUSION
A Right breast core biopsy. Atypical intraductal proliferation with papillary architecture. B4"""

SAMPLE_CASES = {
    "Case 1 - Right mastectomy (inflammatory carcinoma)": CASE_1,
    "Case 2 - Right breast core biopsy (papillary)": CASE_2,
}

STOPWORDS = set("""
a an the of to in and is are was were with for on at from by this that these those
it its as be been being or not no but if then than which who whom into over under
also may can more most further seen consistent shows show confirms present
""".split())

SECTION_NAMES = ["CLINICAL", "MACROSCOPY", "MICROSCOPY", "CONCLUSION"]


def split_sections(text):
    """Simple rule-based split by known section headers. No AI involved."""
    pattern = r"(" + "|".join(SECTION_NAMES) + r")"
    parts = re.split(pattern, text)
    sections = {}
    current = None
    for part in parts:
        part_clean = part.strip()
        if part_clean in SECTION_NAMES:
            current = part_clean
            sections[current] = ""
        elif current:
            sections[current] += part_clean + " "
    return {k: v.strip() for k, v in sections.items()}


def word_freq(text, top_n=15):
    words = re.findall(r"[a-zA-Z']+", text.lower())
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    return Counter(words).most_common(top_n)


# ---------- Sidebar: choose or paste a report ----------
st.sidebar.header("Choose a report")
choice = st.sidebar.selectbox("Pick a sample case, or select 'Paste my own'", list(SAMPLE_CASES.keys()) + ["Paste my own"])

if choice == "Paste my own":
    report_text = st.sidebar.text_area("Paste pathology report text here", height=300)
else:
    report_text = SAMPLE_CASES[choice]
    st.sidebar.text_area("Report text (editable)", value=report_text, height=300, key="preview")

if not report_text.strip():
    st.info("Sidebar mai report text paste karein ya sample case select karein.")
    st.stop()

# ---------- Main: sections ----------
st.header("Report Sections")
sections = split_sections(report_text)

cols = st.columns(len(sections) if sections else 1)
for i, (name, content) in enumerate(sections.items()):
    with cols[i % len(cols)]:
        st.subheader(name.title())
        st.write(content if content else "—")

# ---------- Basic stats ----------
st.header("Basic Stats")
word_count = len(re.findall(r"[a-zA-Z']+", report_text))
sentence_count = len(re.findall(r"[.!?]", report_text))
col1, col2, col3 = st.columns(3)
col1.metric("Total words", word_count)
col2.metric("Approx. sentences", sentence_count)
col3.metric("Sections found", len(sections))

# ---------- Word frequency ----------
st.header("Most Common Words")
st.caption("Simple word count (not diagnostic). Helps find which reports mention a term often, for faster searching.")
freq = word_freq(report_text)
if freq:
    df = pd.DataFrame(freq, columns=["Word", "Count"])
    st.bar_chart(df.set_index("Word"))
    st.dataframe(df, use_container_width=True, hide_index=True)

# ---------- Search across sample cases ----------
st.header("Search Across Cases")
search_term = st.text_input("Search a word/phrase across all sample cases (e.g. 'papillary')")
if search_term:
    st.write(f"Results for **{search_term}**:")
    for case_name, case_text in SAMPLE_CASES.items():
        if search_term.lower() in case_text.lower():
            st.success(f"Found in: {case_name}")
        else:
            st.write(f"Not found in: {case_name}")

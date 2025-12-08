import os
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html
import openpyxl
from openpyxl.styles import Border, Side, Alignment, PatternFill
from io import BytesIO
from datetime import date

### PASSWORD -------------------------------------------------------------------

from __password__ import check_password
if not check_password("note/man/.streamlit/secrets.toml") :
    st.stop()

### PARAMS ---------------------------------------------------------------------

proj = "fract_sema"

data_dir = "data"
note_dir = "note/man"
title = proj
data_input = "input"
data_output = "output"
text = "doc_texte"
sep = "|"
empty = " "
style = f"{note_dir}/.streamlit/style.css"
tuto = f"{note_dir}/.streamlit/tuto.webm"

### DATA -----------------------------------------------------------------------

names = dict(
    fract_retenu = dict(
        label = "CAS RETENU",
        value = ["oui", "non"]
    ),
    fract_comment = dict(
        label = "COMMENTAIRE",
        value = empty
    )
)

labels = {name: item['label'] for name, item in names.items()}

dtypes = {
    "id_ipp": str,
    "id_iep": str,
}

def data_man(mode) :
    return f"{note_dir}/data/{proj}_man_check_{mode}.csv"

data = pd.read_csv(data_man(data_input), sep = sep, dtype = dtypes).fillna(empty)

### OUTPUT ---------------------------------------------------------------------

output = data_man(data_output)

if os.path.exists(output) :
    ref = pd.read_csv(output, dtype = dtypes).fillna(empty)
else :
    ref = data.drop([text], axis = 1)

for name in names :
    if name not in ref.columns.tolist() :
        ref.loc[:, name] = empty

### SESSION --------------------------------------------------------------------

st.set_page_config(
    page_title = title,
    layout = "wide",
    initial_sidebar_state = "expanded",
    menu_items = {}
)

st.markdown(
    f"<style>{open(style).read()}</style>",
    unsafe_allow_html = True
)

ss = st.session_state

def i(var) :
    return ref[var].iloc[ss.doc_index]

def loc() :
    for name in names :
        ref.loc[ss.doc_index, name] = ss[name]

max_index = ref[ref[list(names)[0]] != empty].index.max()

if "doc_index" not in ss :
    ss.doc_index = 0 if pd.isna(max_index) else max_index

n_max = len(ref)

def n_doc(str, align) :
    return f"<p class='doc-number' style='text-align:{align}'>{str}</p>"

for name in names :
    ss[name] = i(name)

def index_id(var) :
    val = names[var]["value"]
    return None if ss[var] not in val else val.index(ss[var])

def key_id(var) :
    return f"key_{var}_{ss.doc_index}"

def set_radio(var, **kwargs) :
    ss[var] = st.radio(
        label = names[var]["label"],
        options = names[var]["value"],
        index = index_id(var),
        key = key_id(var),
        **kwargs
    )

def set_comment(var, **kwargs) :
    ss[var] = st.text_input(
        label = names[var]["label"],
        value = ss[var],
        key = key_id(var),
        **kwargs
    )

def save() :
    loc()
    if ss.doc_index < n_max - 1 :
        ss.doc_index += 1
    ref.to_csv(output, index = False)

### BODY > META ----------------------------------------------------------------

a, b, c = st.columns([1.05, 2, 0.95])

with a :
    st.write(
        f"""
        **IPP** : {i("id_ipp")}\\
        **IEP** : {i("id_iep")}\\
        **DATE DE NAISSANCE** : {i("pat_date_nais")} ({i("pat_age"):.1f} ans)\\
        **SEXE** : {i("pat_sexe")}
        """
    )

with b :
    st.write(
        f"""
        **DATE ENTRÉE** : {i("sej_date_entree")}\\
        **DATE SORTIE** : {i("sej_date_sortie")}\\
        **UF DOC** : {i("doc_uf_code")} - {i("doc_uf_libelle")}\\
        **TITRE DOC** : {i("doc_titre")}
        """
    )

with c :
    tuto_label = "Comment utiliser l'application"
    @st.dialog(empty, width = "large")
    def embed_tuto() : st.video(open(tuto, "rb"))

    tuto_button = st.button(
        label = tuto_label,
        icon=":material/videocam:",
        width = "content",
        key = "tuto"
    )

    if tuto_button :
        embed_tuto()

### BODY > TEXT ----------------------------------------------------------------

a, b = st.columns([2.15, 0.85], vertical_alignment = "top")

with a :

    html(
        html = list(data[text])[ss.doc_index],
        height = 720,
        scrolling = True
    )

with b :

    ref_view = ref.loc[:, ["n"] + [name for name in names]]

    event = st.dataframe(
        data = ref_view,
        hide_index = True,
        height = 650,
        on_select = "rerun",
        selection_mode = "single-row",
        column_config = {
            "n": "DOCUMENT",
            **{name: labels[name] for name in names}
        },
        key = "df"
    )

    if event.selection.rows :
        selected_row = event.selection.rows[0]
        new_doc_index = ref_view.iloc[selected_row]["n"] - 1

        if ss.doc_index != new_doc_index :
            ss.doc_index = new_doc_index
            st.rerun()

    vars_out = [
        "id_ipp", "id_iep",
        "pat_sexe", "pat_age", "pat_date_nais",
        "sej_date_entree", "sej_date_sortie",
        "doc_uf_code", "doc_uf_libelle", "doc_titre",
    ]

    ref_out = ref.loc[:, ["n"] + vars_out + [name for name in names]]
    ref_out = ref_out[ref_out["fract_retenu"] == "oui"]
    ref_out["pat_age"] = ref.loc[ref_out.index, "pat_age"].apply(lambda x: f"{x:.1f}")

    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine = "openpyxl") as writer:
        ref_out.to_excel(writer, index = False, sheet_name = title)

    wb = openpyxl.load_workbook(buffer)
    wb_sheet = wb[title]

    for column_cells in wb_sheet.columns :
        length = max(len(str(cell.value)) for cell in column_cells)
        adjusted_length = (length + 2) * 1.1
        wb_sheet.column_dimensions[column_cells[0].column_letter].width = adjusted_length

    for row in wb_sheet.iter_rows(min_row = 1, max_col = wb_sheet.max_column, max_row = wb_sheet.max_row):
        for cell in row :
            cell.alignment = Alignment(horizontal = 'center', vertical = 'center')
            cell.border = Border(
                left = Side(style='thin', color = "A5A5A5"),
                right = Side(style='thin', color = "A5A5A5"),
                top = Side(style='thin', color = "A5A5A5"),
                bottom = Side(style='thin', color = "A5A5A5")
            )

    for cell in wb_sheet[1] :
        cell.fill = PatternFill(start_color="E5E5E5", end_color="E5E5E5", fill_type="solid")

    wb_sheet.auto_filter.ref = (
        f"A1:{openpyxl.utils.get_column_letter(wb_sheet.max_column)}{wb_sheet.max_row}"
    )

    buffer.seek(0)
    wb.save(buffer)

    def auto_type(var) :
        return "primary" if ref[var].isin(names[var]["value"]).all() else "secondary"

    st.download_button(
        label = "Télécharger les données",
        type = auto_type("fract_retenu"),
        use_container_width = True,
        data = buffer,
        file_name = f"{date.today()}_{title}.xlsx",
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon = ":material/download:",
        key = "download"
    )

### SIDEBAR > HEADER -----------------------------------------------------------

st.sidebar.title(title)

a, b, c, d, e = st.sidebar.columns([0.6, 1, 1.7, 1, 0.6])

with b :
    st.html(n_doc(str = "DOCUMENT", align = "right"))

with c :
    num_widget = st.slider(
        label = "Document",
        label_visibility = "collapsed",
        value = int(i("n")),
        min_value = 1,
        max_value = n_max,
        key = f"num_{ss.doc_index}"
    )

    if num_widget != int(i("n")) :
        ss.doc_index = num_widget - 1
        st.rerun()

with d :
    st.html(n_doc(str = f"{num_widget/n_max:.1%}", align = "left"))

### SIDEBAR > BODY -------------------------------------------------------------

def set_columns(spec) :
    return st.sidebar.columns(spec, vertical_alignment = "top")

a, b = set_columns([1, 2.5])

with a :
    set_radio("fract_retenu")
with b :
    set_comment("fract_comment")

st.sidebar.button(
    label = "**ENREGISTRER / PASSER AU SUIVANT**",
    use_container_width = True,
    on_click = save,
    icon=":material/save:",
    key = "save"
)

st.sidebar.space()

### SIDEBAR > FOOTER -----------------------------------------------------------

hl_vars = dict(
    EXTRACTION = "extract",
    CITATIONS = "citations",
    RAISONNEMENT = "raisonnement"
)

for item, value in hl_vars.items() :
    st.sidebar.html(
        f"""
        <p class='text-spanner'>{item}</p>
        <p class='hl-{value}'>{i(value)}</p>
        """
    )

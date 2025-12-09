edstr_config(
  dest_dir = "collect/data",
  dest_filename = "{proj}",
  replace = "config/str.RData",
  text = "doc_texte"
)

edstr_import(load = TRUE)

edstr_clean(load = TRUE)

edstr_extract(
  concepts = lst(fracture = "fract[^i]"),
  id = "id_doc",
  group = "id_ipp"
)

### INPUT ----------------------------------------------------------------------

df_auto_input <-
extract$base |>
  mutate(
    doc_texte = fmt$doc(doc_texte),
    nchar = nchar(doc_texte)
  ) |>
  select(id_doc, doc_texte, nchar)

# write_delim(df_auto_input, delim = "|", file = note(name$input)$auto)

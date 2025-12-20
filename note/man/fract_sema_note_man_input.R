### CHECK ----------------------------------------------------------------------

df_man_check <-
readRDS(data_note(root = TRUE)$file(name$data_rds, "rds")) |>
  pluck("init") |>
  filter(cas_eligible != "non") |>
  left_join(extract$highlight[c("id_doc", "doc_texte")]) |>
  rename(n_init = n) |>
  rownames_to_column(var = "n") |>
  mutate(citations = fmt$quote(citations))

# write_delim(df_man_check, delim = "|", file = note(name$check)$man)

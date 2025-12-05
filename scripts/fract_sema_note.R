extract <- data_extract()
name <- get_names()
note <- data_note()$file

note_data <- lst(
  dir = glue("note/{data_dir}"),
  file = glue("{dir}/{proj}_note.rds")
)

mkdir(dir = note_data$dir)

### INPUT ----------------------------------------------------------------------

df_auto_input <-
extract$base |>
  mutate(
    doc_texte = fmt$doc(doc_texte),
    nchar = nchar(doc_texte)
  ) |>
  select(id_doc, doc_texte, nchar)

# write_delim(df_auto_input, delim = "|", file = note(name$input)$auto)

### OUTPUT ---------------------------------------------------------------------

df_auto_output <-
note(name$output)$auto |>
  set_names(name$.suffix) |>
  map(~
    easy_read_csv(.) |>
      select(-doc_texte) |>
      mutate(llm = fmt$json(llm))
  )

df_note <-
df_auto_output |>
  map(~
    extract$base |>
      select(-doc_texte) |>
      right_join(.) |>
      unnest(cols = llm) |>
      mutate(
        across(where(is.list), ~ map_chr(., ~ str_flatten(unlist(.x), "<br>"))),
      )
  )

# saveRDS(df_note, file = note_data$file)

### CHECK ----------------------------------------------------------------------

df_man_check <-
readRDS(note_data$file) |>
  pluck("init") |>
  filter(cas_eligible != "non") |>
  left_join(extract$highlight[c("id_doc", "doc_texte")]) |>
  rename(n_init = n) |>
  rownames_to_column(var = "n") |>
  mutate(citations = fmt$quote(citations))

# write_delim(df_man_check, delim = "|", file = note(name$check)$man)

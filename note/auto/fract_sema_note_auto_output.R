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

# saveRDS(df_note, file = data_note(root = TRUE)$file(name$data_rds, "rds"))

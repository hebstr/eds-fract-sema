library(DatabaseConnector)
library(connections)

# inclus <- lst(
#   pat = lst(cp = "59", age = 50),
#   sej = lst(date = c("01-01-2023", "01-10-2025")),
#   doc = lst(
#     date = c(sej$date[1], format(Sys.Date(), "%d-%m-%Y")),
#     uf = c("3260", "3960", "3990"),
#     titre = "CR examen RESURGENCE"
#   )
# )

exclus <- lst(
  doc = lst(
    type = c("RSS", "RUM", "LN:11502-2", "HISTORIQUE", "ORDSORT"),
    titre = c("Rapport d'intervention", "check list HAS de l'intervention")
  )
)

### DB CONNECT -----------------------------------------------------------------

config <- config::get(file = "/opt/oracle/instantclient_23_7/connect/dbconnect.yml")

user <- "sas_eds"

conn <-
  lst(
    db = lst(
      oracle = connect(
        dbms = config$db$driver,
        pathToDriver = config$db$path,
        connectionString = paste0(config$db$adress, config$tns$vlp),
        user = user,
        password = rstudioapi::askForPassword()
      ),
      # duckdb = connection_open(
      #   drv = duckdb::duckdb(),
      #   dbdir = glue("data/{set_date}/fracture.duckdb")
      # ),
    ),
    tbl = map(db, ~ \(x) tbl(., I(x)))
  )

db <- names(conn$db) |> set_names() |> map("")

copy_to_db <- \(df, dest, name, ...) {

  copy_to(
    df = df,
    dest = conn$db[[dest]],
    name = name,
    overwrite = TRUE,
    temporary = FALSE,
    analyze = FALSE,
    ...
  )

}

copy_to_duckdb <- \(.x, .y) {

  cli::cli_progress_step(.y)

  copy_to_db(df = .x, name = .y, dest = "duckdb")

  cli::cli_progress_done()

}

### EXTRACT DB ORACLE ----------------------------------------------------------

readxl::read_excel(glue("note/man/data/{proj}_man_truth.xlsx")) |>
  mutate(across(matches("ipp|iep"), as.character)) |>
  select(ipp) |>
  copy_to_db(
    dest = "oracle",
    name = glue("ETUDE_{toupper(proj)}_REF")
  )

db$oracle$pat <-
list(conn$tbl$oracle("EDBM_ZPAT.EHOP_PATIENT"),
     conn$tbl$oracle("NOYAU_EDS.PATIENTS_OPPOSITION")) |>
  reduce(left_join, .init = conn$tbl$oracle("EDBM_ZPAT.EHOP_PATIENT_MAPPING")) |>
  filter(RETRAIT == 0) |>
  select(ID_PAT, IPP, DATENAIS, SEXE, CP, DATE_OPPOSITION)

db$oracle$doc <-
conn$tbl$oracle("EDBM_EDS.EHOP_ENTREPOT") |>
  # filter(DATESIGNATURE |> between(!!!inclus$doc$date)) |>
  mutate(EXERCICE = year(DATESIGNATURE)) |>
  left_join(y = conn$tbl$oracle("SAS_EDS.STRUCTURE_CHU_HISTORIQUE_2025"),
            by = join_by(EXERCICE, UF == CODE_UF)) |>
  select(ID_ENTREPOT, ID_SEJ, ID_PAT, AGE_PAT, DATESIGNATURE,
         UF, LIBELLE_UF, TYPE_DOC, TITRE, TEXTE_AFFICHAGE)

db$oracle$sej <-
conn$tbl$oracle("EDBM_EDS.EHOP_SEJOUR") |>
  left_join(conn$tbl$oracle("EDBM_ZPAT.EHOP_SEJOUR_MAPPING")) |>
  # filter(DATE_ENTREE |> between(!!!inclus$sej$date)) |>
  select(ID_SEJ, IEP, DATE_ENTREE, DATE_SORTIE)

df <-
db$oracle |>
  reduce(
    .f = left_join,
    .init = conn$tbl$oracle(glue("ETUDE_{toupper(proj)}_REF"))
  ) |>
  filter(
    is.na(DATE_OPPOSITION),
    !(TYPE_DOC %in% exclus$doc$type | TITRE %in% exclus$doc$titre)
  ) |>
  rename_with(tolower) |>
  select(
    id_doc = id_entrepot,
    id_sej,
    id_pat,
    id_iep = iep,
    id_ipp = ipp,
    pat_sexe = sexe,
    pat_age = age_pat,
    pat_date_nais = datenais,
    sej_date_entree = date_entree,
    sej_date_sortie = date_sortie,
    doc_date_signature = datesignature,
    doc_uf_code = uf,
    doc_uf_libelle = libelle_uf,
    doc_type = type_doc,
    doc_titre = titre,
    doc_texte = texte_affichage
  ) |>
  mutate(
    across(starts_with("id_"), as.character),
    pat_age = coalesce((sej_date_entree - pat_date_nais) / 365.25, pat_age),
  )

# saveRDS(collect(df), file = glue("data/{proj}_import.rds"))

walk(conn$db, connection_close)

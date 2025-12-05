source("renv/activate.R")

dyn.load(system("find /usr/lib -name libjvm.so", intern = TRUE)[1])

library(tidyverse) |> suppressPackageStartupMessages()
library(tidymodels) |> suppressPackageStartupMessages()
library(glue)
library(jsonlite, warn.conflicts = FALSE)
library(openxlsx2)
library(edstr)

options(
  # duckdb.enable_rstudio_connection_pane = TRUE,
  java.parameters = "-Xmx8g",
  openxlsx2.maxWidth = 60,
  digits = 3
)

tidymodels_prefer()

conflicted::conflicts_prefer(dplyr::filter(), .quiet = TRUE)

update_geom_defaults("text", list(family = "luciole", size = 10))

proj <- "fract_sema"
data_dir <- "data"

### SETUP ----------------------------------------------------------------------

.dir <-
list(data = "data",
     extract = "extract",
     note = c("auto", "man"))

set_dir <- \(data = .dir$data,
             note = .dir$note) {

  note <- set_names(note)

  list(data = data,
       note = map(note, ~ file.path("note", .)))

}

data_note <- \(projname = proj,
               subdir = .dir$note,
               data = data_dir,
               prefix = "") {

  subdir <- set_names(subdir)

  .set_dir <- set_dir(note = subdir)

  sep <- if (nchar(prefix) > 0) "_" else ""

  lst(dir = map(subdir, ~ glue("{.set_dir$note[[.]]}/{data}")),
      file = \(mode, ext = "csv") {
        subdir |>
          map(~ glue("{dir[[.]]}/{prefix}{sep}{projname}_{.}_{mode}.{ext}") |>
                as.character())
      })

}

data_extract <- \(projname = proj,
                  parent_dir = .dir$data,
                  dir = .dir$extract) {

  .set_dir <- set_dir(data = parent_dir)

  .fun <- glue("{.set_dir$data}/{dir}/{projname}_{dir}")

  lst(base = readRDS(glue("{.fun}.rds"))$data$extract,
      highlight = readRDS(glue("{.fun}.rds"))$data$csv)

}

auto_suffix <- \(prompt_dir = "note/auto/prompts") {

  list.files(prompt_dir) |>
    str_extract_all("(?<=prompt_).+(?=\\.)") |>
    unlist()

}

get_names <- \(.prefix = "", .suffix = auto_suffix()) {

  sep <- if (.prefix == "") "" else "_"

  list(.prefix = .prefix,
       .suffix = .suffix,
       truth = glue("{.prefix}{sep}truth"),
       input = glue("{.prefix}{sep}input"),
       output = glue("{.prefix}{sep}output_{.suffix}"),
       descr = glue("{.prefix}{sep}descr_input"),
       check = glue("{.prefix}{sep}check_input"),
       data = glue("{.prefix}{sep}note_{.suffix}"))

}

### FORMAT ---------------------------------------------------------------------

fmt <-
list(doc =
       as_mapper(~ . |>
                   str_split("\n") |>
                   map_chr(~ . |>
                             str_extract("(?<=>).+(?=</\\w+>)") |>
                             str_replace_all("</?\\w+/?>|\\[[:upper:]+\\]", " ") |>
                             na.omit() |>
                             paste(collapse = " ") |>
                             str_replace_all("\\s+", " "))),
     json =
       as_mapper(~ . |>
                   str_remove_all('\\\\"') |>
                   str_replace_all("\\\\'", "'") |>
                   str_replace("^(.|\n)*\\{", "[{") |>
                   str_replace("\\}(.|\n)*$", "}]") |>
                   map(fromJSON)),
     quote =
       as_mapper(~ . |>
                   str_replace_all(c("<br>" = "\u201D<br>\u201C",
                                     "^" = "\u201C",
                                     "$" = "\u201D"))))

check_nchar <- \(data, vars, nchar_limit = 32000) {

  .outliers <-
  data |>
    select(n, id_doc, nchar, all_of(vars)) |>
    filter(nchar > nchar_limit)

  lst(summary = summary(data$nchar),
      limit = nchar_limit,
      outliers = if (nrow(.outliers) == 0) NULL else .outliers)

}

check_llm <- \(data,
               truth,
               estimate,
               check_estimate = NULL,
               params = NULL,
               metrics = "^(k|sp|pr|r|f|acc)") {

  truth <- enexpr(truth)
  estimate <- enexpr(estimate)
  check_estimate <- enexpr(check_estimate)

  set_perf <- \(.truth, .estimate) {

    .confmat <- data |> conf_mat(truth = all_of(.truth), estimate = all_of(.estimate))

    .metrics <- summary(.confmat) |> filter(str_detect(.metric, metrics))

    .mismatch <-
    list(FN = data |> filter(!!truth == 1 & !!estimate == 0),
         FP = data |> filter(!!truth == 0 & !!estimate == 1))

    lst(confmat = .confmat,
        metrics = .metrics,
        mismatch = .mismatch)

  }

  .check_estimate <- if (!is.null(check_estimate)) {

    set_perf(check_estimate, estimate)

  } else NULL

  list(params = params,
       perf = set_perf(truth, estimate),
       check_estimate = .check_estimate)

}

### COLTYPES CSV ---------------------------------------------------------------

set_coltypes <- \(...) {

  cols(
    id_doc = "c",
    id_sej = "c",
    id_pat = "c",
    id_iep = "c",
    id_ipp = "c",
    pat_sexe = "f",
    doc_uf_code = "c",
    ...
  )

}

easy_read_csv <- \(file, ...) read_delim(file, col_types = set_coltypes(...))

### MKDIR ----------------------------------------------------------------------

mkdir <- \(dir) if (!dir.exists(dir)) dir.create(dir, recursive = TRUE)

walk(data_note()$dir, mkdir)

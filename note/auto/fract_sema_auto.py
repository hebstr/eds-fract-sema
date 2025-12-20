from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from tqdm import tqdm
import polars as pl
import re
import os

### DEF ------------------------------------------------------------------------

proj = "fract_sema"

wkdir = "note/auto"
prompt_prefix = f"{proj}_prompt"

prompt_list = map(
    lambda x: re.sub(f"{prompt_prefix}_|\\..+", "", x),
    os.listdir(f"{wkdir}/prompts")
)

for prompt_id in sorted(list(prompt_list)) :

    prompt_file = f"{wkdir}/prompts/{prompt_prefix}_{prompt_id}.md"
    llm_model = "llama3.3:70B"
    data_input = "input"
    data_output = f"output_{prompt_id}"
    sep = "|"

    def data_auto(mode) :
        return f"{wkdir}/data/{proj}_auto_{mode}.csv"

### MODEL ----------------------------------------------------------------------

    prompt = PromptTemplate(
        input_variables = ["input"],
        template = open(prompt_file).read(),
    )

    llm = OllamaLLM(
        model = llm_model,
        temperature = 0,
        top_p = 0
    )

    runnable = prompt | llm

### DATA -----------------------------------------------------------------------

    df_in = pl.read_csv(data_auto(data_input), separator = sep)#.sample(5)

    pbar = tqdm(total = len(df_in), desc = data_output)

    def progress(text) :
        result = runnable.invoke({"input": text}).strip()
        pbar.update()
        return result

    df_out = df_in.with_columns(
        pl.col("doc_texte").map_elements(progress, return_dtype = str).alias("llm")
    )

    df_out.write_csv(
        file = data_auto(data_output),
        separator = sep
    )

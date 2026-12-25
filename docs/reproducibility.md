# Reprodutibilidade / Reproducibility

**PT**
Este documento descreve o ambiente, dependencias e passos minimos para reproduzir o estudo.

**EN**
This document describes the environment, dependencies, and minimum steps to reproduce the study.

## Escopo / Scope

**PT**
O comando principal para reproduzir o estudo e:

```bash
python -m scripts.cli quickstart --year 2024
```

Ele regenera dados limpos, ET₀, metricas, figuras, relatorios de qualidade, rankings, feasibility, site reports HTML, supplement e `outputs/index.html` para Manaus e Piracicaba. Se `data/raw/Evapo.xlsx` estiver ausente, o comando falha cedo com uma mensagem clara.

**EN**
The main command to reproduce the study is:

```bash
python -m scripts.cli quickstart --year 2024
```

It regenerates cleaned data, ET₀, metrics, figures, data-quality reports, rankings, feasibility, HTML site reports, the supplement package, and `outputs/index.html` for Manaus and Piracicaba. If `data/raw/Evapo.xlsx` is missing, it fails early with a clear message.

## Ambiente / Environment
Recomendado para novas instalacoes:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Fluxo compativel com a instalacao historica do repositorio:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Para reproduzir com as versoes travadas usadas na curadoria do repositorio:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
```

Se o Matplotlib nao conseguir escrever cache, defina:
```bash
export MPLCONFIGDIR=/tmp/mpl-cache
```

## Pipeline
```bash
python -m scripts.cli quickstart --year 2024
```

Para reproduzir apenas uma localidade configurada:
```bash
python -m scripts.cli quickstart --year 2024 --site manaus
python -m scripts.cli quickstart --year 2024 --site piracicaba
python -m scripts.cli quickstart --year 2024 --all-sites
```

As localidades ficam em `configs/sites.yml`; os metodos e nomes de colunas ficam em `configs/methods.yml`.

## Comandos cientificos
```bash
python -m scripts.cli compute-eto --year 2024
python -m scripts.cli validate-data --year 2024
python -m scripts.cli pca --site manaus
python -m scripts.cli summarize --ranking composite
python -m scripts.cli summarize --ranking rmse
python -m scripts.cli export-supplement
```

- `compute-eto` le `data/cleaned/{site}_daily.csv` e escreve `outputs/results/{site}_daily_eto.csv` com ET0 calculada a partir de variaveis meteorologicas padronizadas.
- `validate-data` escreve relatorios CSV em `outputs/reports/`.
- O relatorio de qualidade separa variaveis meteorologicas (`input`), series ET₀ da planilha (`precomputed_et0`) e series ET₀ calculadas (`computed_et0`). Metodos `precomputed_only` aparecem apenas na etapa da planilha. Para cada metodo calculavel configurado, informa valores finitos, dias validos distintos, cobertura do calendario e violacoes dos limites fisicos. Metodos ausentes no arquivo calculado recebem `not_available`; sem arquivo calculado, a etapa recebe `not_run`.
- `pca` escreve `outputs/tables/{site}_pca_loadings.csv`, `outputs/tables/{site}_pca_explained_variance.csv` e `outputs/figures/{site}/{site}_pca_biplot.png` quando ha variaveis e linhas suficientes.
- `summarize` escreve `outputs/reports/summary.csv`, `outputs/reports/summary.md` e `outputs/tables/summary_rankings.csv` com `rank` e `selection_rule`. A regra padrao `composite` ordena por maior `c`, menor `rmse`, menor `mae`, maior `willmott_d` e menor modulo de `mbe`; tambem e possivel escolher `rmse`, `mae`, `c`, `willmott_d` ou `kge`. Todo ranking mede concordancia com o Penman–Monteith calculado.
- `export-supplement` cria `outputs/supplement/` com CSVs atuais de `outputs/tables/`, `outputs/results/` e `outputs/reports/`, deixando outputs legados fora do pacote suplementar.
- `all` continua disponivel para compatibilidade historica.
- `metrics` prefere `outputs/results/{site}_daily_eto.csv` quando esse arquivo existe; se nao existir, usa as colunas `et_*` pre-calculadas em `data/cleaned/{site}_daily.csv`.

## Como verificar os resultados / How to check results

**PT**
Depois de executar o pipeline, comece por:

- `outputs/tables/summary_rankings.csv`, para ranking por localidade e escala;
- `outputs/reports/summary_rankings.md`, para uma versao legivel em Markdown;
- `outputs/tables/{site}_daily_metrics.csv`, para metricas diarias;
- `outputs/figures/{site}/{site}_daily_taylor.png`, para comparacao visual;
- `outputs/reports/{site}_data_quality.csv`, para auditoria de dados.

**EN**
After running the pipeline, start with:

- `outputs/tables/summary_rankings.csv`, for rankings by site and scale;
- `outputs/reports/summary_rankings.md`, for a readable Markdown version;
- `outputs/tables/{site}_daily_metrics.csv`, for daily metrics;
- `outputs/figures/{site}/{site}_daily_taylor.png`, for visual comparison;
- `outputs/reports/{site}_data_quality.csv`, for data-quality auditing.
- `python -m scripts.cli validate-data --site petrolina --year 2024` writes the Petrolina quality report, including the station-status flag. Petrolina is a temperature-humidity-wind case and is left out of the Penman-Monteith comparison. A fair semiarid comparison still needs a radiation-bearing series.
- The quality report separates weather inputs (`input`), spreadsheet ET₀ series (`precomputed_et0`), and calculated ET₀ series (`computed_et0`). Methods configured as `precomputed_only` appear only in the spreadsheet stage. For each configured calculable method, it reports finite values, distinct valid days, calendar coverage, and physical-limit violations. Methods absent from an existing calculated file are marked `not_available`; without a calculated file, the stage is marked `not_run`. A `radiation_envelope` row counts days whose global radiation falls outside the FAO-56/ASCE clear-sky envelope. `outputs/tables/{site}_daily_metrics_radiation_screen.csv` scores only the days inside that envelope; the full-year metric tables are kept.

## Checagens de desenvolvimento / Development checks
```bash
python -m pytest
python -m ruff check .
```

O CI executa lint, testes e o pipeline principal quando `data/raw/Evapo.xlsx` esta disponivel no checkout.

## Saidas esperadas
- `data/cleaned/*_daily.csv`
- `outputs/results/*_rolling_7d.csv`
- `outputs/results/*_monthly_totals.csv`
- `outputs/results/*_daily_eto.csv`
- `outputs/tables/*_daily_metrics.csv`
- `outputs/tables/*_daily_metrics_radiation_screen.csv`
- `outputs/tables/*_monthly_metrics.csv`
- `outputs/tables/*_pca_loadings.csv`
- `outputs/tables/*_pca_explained_variance.csv`
- `outputs/figures/<site>/*.png`
- `outputs/figures/<site>/*_pca_biplot.png`
- `outputs/reports/*_data_quality.csv`
- `outputs/reports/summary.csv`
- `outputs/reports/summary.md`
- `outputs/supplement/MANIFEST.md`

## Citacao / Citation

**PT**
Use `CITATION.cff` ou a secao "How to Cite" do `README.md` para citar o repositorio. O DOI de conceito no Zenodo e `10.5281/zenodo.18615049` (sempre aponta para a release mais recente; a `v2.3.0` corresponde a `10.5281/zenodo.25610770`).

Novas releases do GitHub sao arquivadas automaticamente no Zenodo pela integracao nativa GitHub-Zenodo usando os metadados de `.zenodo.json`. Para um envio manual pontual, `python -m scripts.publish_zenodo_release --tag vX.Y.Z` continua disponivel.

**EN**
Use `CITATION.cff` or the "How to Cite" section in `README.md` to cite the repository. The Zenodo concept DOI is `10.5281/zenodo.18615049` (always resolves to the latest release; `v2.3.0` is `10.5281/zenodo.25610770`).

New GitHub releases are archived automatically on Zenodo through the native GitHub-Zenodo integration using the metadata in `.zenodo.json`. For an ad-hoc manual upload, `python -m scripts.publish_zenodo_release --tag vX.Y.Z` remains available.

## Padrao de nomes / Naming standard
- Resultados diarios: `data/cleaned/{site}_daily.csv`
- Resultados de 7 dias: `outputs/results/{site}_rolling_7d.csv`
- Resultados mensais: `outputs/results/{site}_monthly_totals.csv`
- ET0 diaria calculada: `outputs/results/{site}_daily_eto.csv`
- Metricas: `outputs/tables/{site}_daily_metrics.csv` e `{site}_monthly_metrics.csv`
- Figuras: `outputs/figures/{site}/{site}_daily_scatter_{method}_vs_pm.png`, `{site}_daily_series_{method}_vs_pm.png`, `{site}_monthly_totals.png`, `{site}_daily_taylor.png`, `{site}_monthly_taylor.png`
- Relatorios: `outputs/reports/{site}_data_quality.csv`, `outputs/reports/data_quality_summary.csv`, `outputs/reports/summary.csv`, `outputs/reports/summary.md`

`rolling7d` e uma convencao antiga. Os resultados atuais gerados pela CLI usam
`rolling_7d`.

Arquivos sob `outputs/**/legacy/` sao mantidos apenas para auditoria historica e nao devem ser tratados como resultados principais do preprint. Veja `docs/legacy.md`.

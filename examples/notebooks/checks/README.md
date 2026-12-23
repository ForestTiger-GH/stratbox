# Local SDK checks

The [eight analytical notebooks](../) are the normal entry points for hosted Colab and shared Jupyter. These additional examples use an isolated local directory. Run each in its own Python 3.11+ kernel. The Colab examples fetch the pinned public code. In Jupyter set `PROJECT` to an approved local source tree if necessary. Use the standard clients on a managed host.

| Notebook | What to check |
| --- | --- |
| [00_Start_Here.ipynb](00_Start_Here.ipynb) | Check packages for each analytical task, inspect CSV, reopen a data space and optionally export the public source tree from Colab. |
| [01_Population.ipynb](01_Population.ipynb) | Generate stock and average population tables with four columns and reopen the saved data. |
| [02_Minfin.ipynb](02_Minfin.ipynb) | Distinguish cumulative indicators from monthly flows and reopen the calculated records. |
| [03_CBR_Lending.ipynb](03_CBR_Lending.ipynb) | Test variations in sheet names, share one workbook extraction, transfer two tables and calculate the overdue share offline. |
| [04_FNS.ipynb](04_FNS.ipynb) | Compare legal entities and SMEs using aligned dates and reproduce the panel from records. |
| [05_Regional_Mart.ipynb](05_Regional_Mart.ipynb) | Build three deliberately partial workbooks and verify the saved run against their checksums. |

The five data examples default to synthetic inputs. `MODE = "file"` accepts the local format documented in each notebook. Use only material approved for the selected environment. Source downloads, publisher access and package availability depend on that environment. Keep real data, credentials and executed cell outputs out of version control.

The start notebook uses the same task-specific checks as the trial clients. Optional input readers and required output writers are shown separately. Run the independent local catalog check even when a particular task is missing a library.

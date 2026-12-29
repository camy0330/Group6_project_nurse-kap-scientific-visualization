# Nurses' Knowledge, Attitude and Practice (KAP) on Pressure Injury Prevention

Group 6 project for JIE42403 Scientific Visualization. An interactive Streamlit dashboard about pressure injury prevention among nurses in Sabah, Malaysia.

## Group members and topics

| Member | Topic |
|---|---|
| Arissa | Knowledge by educational qualification and working experience |
| Komllesh | Practice by hospital ward and working experience |
| Sami | Relationship between knowledge, attitude and practice |
| Syasya | Knowledge, attitude and practice by guideline awareness, wound course and weekly cases |

## Folder structure

| Path | What it is |
|---|---|
| `Home.py` | Home page of the app |
| `pages/` | One file per dashboard page |
| `final_cleaned_merged_nurses_548.csv` | The dataset every page uses. Do not move or rename it |
| `data/` | Earlier versions of the dataset, kept for reference |
| `notebook/` | Colab notebook with the data preparation steps |
| `requirements.txt` | Python packages the app needs |

## Data files, in order

1. `data/KAP DATASET 07042023.xlsx`: original data (448 nurses)
2. `data/synthetic_nurses_100.csv`: 100 synthetic records generated with SDV
3. `data/combined_nurses_548.csv`: original and synthetic records combined
4. `data/cleaned_combined_nurses_548.csv`: after cleaning
5. `data/merged_main_and_support.csv`: with OpenDOSM population data added
6. `final_cleaned_merged_nurses_548.csv`: final version used by the app

## Add your page

Add your own file to `pages/`, for example `4_Name_Topic.py`. It appears in the sidebar automatically.

## Run on your computer

```
pip install -r requirements.txt
streamlit run Home.py
```

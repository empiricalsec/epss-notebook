<div align="center">
  <img src="https://github.com/user-attachments/assets/bcd75bd0-cdb2-4149-b2e4-ae8f6e9f12c6#gh-light-mode-only" alt="Empirical Logo" width="150">
  <img src="https://raw.githubusercontent.com/gist/schoblaska/1e23a852f9ef5121f05bbbc048dd5c27/raw/5f72adcff9e24dd3815aeafc370c79774ea9bb2e/empirical_light.svg#gh-dark-mode-only" alt="Empirical Logo" width="150">
</div>

# Empirical Security EPSS Model Notebook

A Databricks notebook that reads the **Empirical Security EPSS Model** listing from Databricks Marketplace (updated hourly) and shows the current EPSS score and percentile for every CVE.

**EPSS** (Exploit Prediction Scoring System) estimates the probability that a CVE will be exploited in the wild in the next 30 days. A score of `0.97` means a 97% estimated probability. The percentile tells you what share of all CVEs score at or below that one.

📄 See the notebook and an example of its output: [empiricalsecurity.com/notebooks/epss-notebook](https://www.empiricalsecurity.com/notebooks/epss-notebook)

## Import the notebook

In your Databricks workspace, open any folder's menu, choose **Import**, select **URL**, and paste:

```
https://raw.githubusercontent.com/empiricalsec/epss-notebook/refs/heads/main/epss-notebook.py
```

Or [download `epss-notebook.py`](https://raw.githubusercontent.com/empiricalsec/epss-notebook/refs/heads/main/epss-notebook.py) and import it as a file.

## Get the data from Marketplace

1. In your workspace sidebar, click **Marketplace** and search for **Empirical Security EPSS Model**.
2. Click **Get instant access**, accept the terms, and note the **catalog name** you choose (for example `empirical_security_epss`).
3. The data shows up in **Catalog Explorer** under that catalog. It's free and available right away.

## Run it

1. Attach the notebook to **Serverless** compute or a cluster running Databricks Runtime 13.3 LTS or later with Unity Catalog enabled.
2. Type your catalog name into the **catalog** box in the notebook's Parameters.
3. Click **Run all**.

The notebook reads the `empiricalsecurity.epss` table in that catalog.

## What's in the notebook

| Section | What it shows |
|---|---|
| Some CVEs from the current year | The 10 most recent CVEs with their scores |
| Summary of scores | How many CVEs are scored, the median score, and how many score at or above 10% and 50% |
| Top 25 | The 25 CVEs with the highest EPSS percentile |
| How scores are distributed | A 100-bar histogram of scores on a log scale |
| Look up a CVE | Scores for any CVEs you type into the **look up a CVE** box (separate several with commas) |

## Parameters

| Box | Default | What it's for |
|---|---|---|
| `catalog` | `empirical_security_epss` | The catalog name you chose when you got the Marketplace listing |
| `look up a CVE` | `CVE-2021-44228` | One or more CVE IDs to look up, separated by commas |

---

Made by [Empirical Security](https://www.empiricalsecurity.com).

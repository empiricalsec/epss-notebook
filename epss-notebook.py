# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Empirical Security EPSS Model Notebook
# MAGIC
# MAGIC This notebook reads the **Empirical Security EPSS Model** listing from Databricks Marketplace (updated hourly) and lists the current EPSS score and percentile for every CVE.
# MAGIC
# MAGIC **EPSS** (Exploit Prediction Scoring System) estimates the probability that a CVE will be exploited in the wild in the next 30 days. A score of `0.97` means a 97% estimated probability. The percentile tells you what share of all CVEs score at or below this one.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Get the data from Marketplace
# MAGIC 1. In your workspace sidebar, click **Marketplace** and search for **Empirical Security EPSS Model**.
# MAGIC 2. Click **Get instant access**, accept the terms, and note the **catalog name** you choose (for example `empirical_security_epss`).
# MAGIC 3. The data shows up in **Catalog Explorer** under that catalog. It's free and available right away.
# MAGIC
# MAGIC ## Step 2: Attach and run
# MAGIC 1. Attach this notebook to **Serverless** compute or a cluster running Databricks Runtime 13.3 LTS or later with Unity Catalog enabled.
# MAGIC 2. Type your catalog name into the **catalog** box at the top of the notebook.
# MAGIC 3. Click **Run all**.
# MAGIC
# MAGIC The notebook reads the `empiricalsecurity.epss` table in that catalog.

# COMMAND ----------

# Boxes at the side of the notebook (Parameters)
dbutils.widgets.text("catalog", "empirical_security_epss", "catalog")
dbutils.widgets.text("lookup_cve", "CVE-2021-44228", "look up a CVE")

epss_catalog = dbutils.widgets.get("catalog").strip()

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# Rename some columns for a little more clarity in our SQL queries.
spark.table(f"{epss_catalog}.empiricalsecurity.epss")\
  .withColumnRenamed('epss', 'epss_score')\
  .withColumnRenamed('percentile', 'epss_percentile')\
  .createOrReplaceTempView("epss")
epss = spark.table("epss")

# COMMAND ----------

# MAGIC %md
# MAGIC # Some CVEs from the current year

# COMMAND ----------

epss.orderBy(F.desc("cve")).limit(10).show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Summary of Scores

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   COUNT(*)                                   AS cves_scored,
# MAGIC   ROUND(MEDIAN(epss_score), 5)                  AS median_score,
# MAGIC   SUM(CASE WHEN epss_score >= 0.1 THEN 1 END) AS cves_at_or_above_10pct,
# MAGIC   SUM(CASE WHEN epss_score >= 0.5 THEN 1 END) AS cves_at_or_above_50pct
# MAGIC FROM epss

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT cve, ROUND(epss_score, 10) AS epss_score, ROUND(epss_percentile, 10) AS epss_percentile
# MAGIC FROM epss
# MAGIC ORDER BY epss_percentile DESC
# MAGIC LIMIT 25

# COMMAND ----------

# MAGIC %md
# MAGIC # How scores are distributed
# MAGIC Most CVEs have a very low chance of exploitation. That's what makes EPSS useful: a small share of CVEs carries most of the risk.
# MAGIC
# MAGIC The next cell splits scores into 100 equal ranges in log scale. The cell after it draws them as a 100-bar chart.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMP VIEW epss_histogram AS
# MAGIC SELECT 
# MAGIC     bin_idx,
# MAGIC     POWER(10, min_log + (bin_idx - 1) * (0.0 - min_log) / 100) AS bin_start,
# MAGIC     POWER(10, min_log + bin_idx * (0.0 - min_log) / 100) AS bin_end,
# MAGIC     COUNT(*) AS count
# MAGIC FROM (
# MAGIC     SELECT 
# MAGIC         WIDTH_BUCKET(LOG10(t.epss_score), b.min_log, 0.0, 100) AS bin_idx,
# MAGIC         b.min_log
# MAGIC     FROM epss t
# MAGIC     CROSS JOIN (
# MAGIC         SELECT LOG10(MIN(epss_score)) AS min_log
# MAGIC         FROM epss 
# MAGIC     ) b
# MAGIC )
# MAGIC GROUP BY bin_idx, min_log
# MAGIC ORDER BY bin_idx;

# COMMAND ----------

pdf = spark.table("epss_histogram").orderBy("bin_idx").toPandas()

# COMMAND ----------

import matplotlib.pyplot as plt

# 2. Plot using bar() with exact bin widths and left-edge alignment
fig, ax = plt.subplots(figsize=(14, 5))

fig.patch.set_facecolor("#E9F1E8")
ax.set_facecolor("#E9F1E8")
ax.bar(
    x=pdf["bin_start"],
    height=pdf["count"],
    width=pdf["bin_end"] - pdf["bin_start"],
    align="edge",
    color="#437A5D",
    alpha=0.8
)
ax.set_xscale("log")
ax.set_xlabel("EPSS score (estimated chance of exploitation in the next 30 days)")
ax.set_ylabel("Number of CVEs")
ax.set_title(f"{int(pdf['count'].sum()):,} CVEs by EPSS score")
ax.spines[["top", "right"]].set_visible(False)
ax.set_axisbelow(True)
ax.yaxis.grid(True, which="major", color="#D1DED0", linewidth=1)
plt.tight_layout()

# COMMAND ----------

# MAGIC %md
# MAGIC # Look up a single CVE
# MAGIC Change the **look up a CVE** box at the top and rerun this cell. Separate several CVEs with commas.

# COMMAND ----------

lookup_cve = [c.strip().upper() for c in dbutils.widgets.get("lookup_cve").split(",") if c.strip()]
display(epss.where(F.col("cve").isin(lookup_cve)).orderBy(F.col("epss_score").desc()))

# COMMAND ----------


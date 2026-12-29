<h1 align="center">Nathan Maulana Achmadi</h1>
<p align="center"><b>Informatics student · aspiring data engineer · Yogyakarta, Indonesia</b></p>

<p align="center">
  <a href="https://www.linkedin.com/in/nathanmaulanaachmadi/"><img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge" alt="LinkedIn"></a>
  <a href="https://nathan-createcode.github.io/nathan-createcode/play/"><img src="https://img.shields.io/badge/%E2%96%B6%20Play-Pipeline%20Snake-39d353?style=for-the-badge&labelColor=0d1117" alt="Play Pipeline Snake"></a>
</p>

```text
$ whoami
nathan — informatics student who builds batch data pipelines

$ cat focus.txt
I turn messy raw files into tested, modeled tables that answer a business question.
Every pipeline I ship has data tests, documented design decisions, and a clear scope.

$ ./pipeline --describe
  raw CSV ──▶ [ BRONZE ] ──▶ [ SILVER ] ──▶ [ GOLD ] ──▶ answers
               load as-is      clean & flag    star schema
               (Python)        (dbt)           + business rules (dbt)
```

## 🛠️ Toolbox

**Used in my projects**

![Python](https://img.shields.io/badge/Python-0d1117?style=flat-square&logo=python&logoColor=3776AB)
![SQL](https://img.shields.io/badge/SQL-0d1117?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-0d1117?style=flat-square&logo=postgresql&logoColor=4169E1)
![dbt](https://img.shields.io/badge/dbt-0d1117?style=flat-square&logo=dbt&logoColor=FF694B)
![pandas](https://img.shields.io/badge/pandas-0d1117?style=flat-square&logo=pandas&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0d1117?style=flat-square&logo=pytest&logoColor=0A9EDC)
![SQL Server](https://img.shields.io/badge/SQL%20Server%20(T--SQL)-0d1117?style=flat-square)
![Jupyter](https://img.shields.io/badge/Jupyter-0d1117?style=flat-square&logo=jupyter&logoColor=F37626)
![Streamlit](https://img.shields.io/badge/Streamlit-0d1117?style=flat-square&logo=streamlit&logoColor=FF4B4B)
![Git](https://img.shields.io/badge/Git-0d1117?style=flat-square&logo=git&logoColor=F05032)

**Learning next**

![PySpark](https://img.shields.io/badge/PySpark-161b22?style=flat-square&logo=apachespark&logoColor=E25A1C)
![Databricks](https://img.shields.io/badge/Databricks-161b22?style=flat-square&logo=databricks&logoColor=FF3621)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-161b22?style=flat-square&logo=apacheairflow&logoColor=017CEE)
![Kafka](https://img.shields.io/badge/Apache%20Kafka-161b22?style=flat-square&logo=apachekafka&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-161b22?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-161b22?style=flat-square&logo=docker&logoColor=2496ED)

**Concepts I practice:** ETL / ELT · medallion architecture (Bronze → Silver → Gold) · dimensional modeling & star schema · data quality testing · data profiling · Architecture Decision Records (ADRs)

## 📦 Featured data projects

### [Olist Delivery Delay Pipeline](https://github.com/nathan-createcode/olist-delivery-delay-pipeline)
`Python` `PostgreSQL` `dbt` `pandas` `pytest`

An end-to-end medallion pipeline on ~100k Brazilian e-commerce orders that answers one question: **which orders, sellers, and regions are late most often?**

- Python loads 9 raw CSVs into Bronze; dbt cleans them (Silver) and models a **star schema with two fact tables** (Gold)
- **105 dbt checks pass** plus 6 pytest tests; I broke the pipeline on purpose to show the tests catch real errors
- Finding: 72% of late orders were handed to the carrier on time, so most delay builds up after the seller
- Design decisions documented as ADRs, one per layer

### [SQL Data Warehouse](https://github.com/nathan-createcode/sql-data-warehouse-project)
`SQL Server` `T-SQL` `Python` `dbt` `PostgreSQL`

The same CRM/ERP warehouse built twice: first with SQL Server stored procedures, then rebuilt with Python ingestion, dbt, and PostgreSQL, to compare how the same Bronze → Silver → Gold design works across stacks.

## 🧭 Other things I've built

Before data engineering, I explored other areas through coursework and side projects:

| Project | What it is | Stack |
|---|---|---|
| [Electronic-Election-Apps](https://github.com/nathan-createcode/Electronic-Election-Apps) | Desktop e-voting app | Java, JavaFX |
| [streamlit-Prediksi-Harga-Mobil](https://github.com/nathan-createcode/streamlit-Prediksi-Harga-Mobil) | Car price prediction app | Python, Streamlit |
| [Streamlit-ExpanseTracker](https://github.com/nathan-createcode/Streamlit-ExpanseTracker) | Personal expense tracker | Python, Streamlit |
| [iot-dashboard](https://github.com/nathan-createcode/iot-dashboard) | IoT dashboard web app | JavaScript |
| [betah-jogja](https://github.com/nathan-createcode/betah-jogja) | Web app | JavaScript |

---

<p align="center">
  <a href="https://nathan-createcode.github.io/nathan-createcode/play/">
    <img src="https://raw.githubusercontent.com/nathan-createcode/nathan-createcode/output/pipeline-snake.svg" alt="A snake eating my GitHub contribution graph inside a retro terminal window" width="100%">
  </a>
</p>
<p align="center"><sub>🐍 regenerated daily by GitHub Actions · click it to play the game version</sub></p>

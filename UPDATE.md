# Cara memperbarui daftar tools

Semua tools di README berasal dari satu file: [`scripts/house.json`](scripts/house.json).

- `tools`: tergantung di dinding bengkel (sudah kamu pakai di proyek).
- `next`: masih di dalam kardus (untuk proyek berikutnya).

## Setelah sebuah proyek selesai

1. Buka `scripts/house.json` di GitHub, lalu klik ikon pensil.
2. Pindahkan baris tool dari `next` ke `tools`. Contoh: `{"logo": "docker", "name": "Docker"}`.
3. Pastikan setiap baris diakhiri koma, kecuali baris terakhir di dalam daftarnya.
4. Klik **Commit changes**. Gambar digambar ulang otomatis dalam 1-2 menit (lihat tab **Actions**).

Batasnya 15 tools di dinding dan 8 di kardus.

## Logo yang sudah tersedia

`amazonwebservices`, `apacheairflow`, `apachekafka`, `apachespark`, `azure`, `bigquery`, `cassandra`, `databricks`, `dbt`, `delta`, `docker`, `duckdb`, `elasticsearch`, `fastapi`, `flink`, `git`, `githubactions`, `googlecloud`, `grafana`, `hive`, `jupyter`, `kubernetes`, `linux`, `looker`, `metabase`, `microsoftsqlserver`, `minio`, `mlflow`, `mongodb`, `mysql`, `numpy`, `pandas`, `postgresql`, `powerbi`, `prefect`, `pytest`, `python`, `redis`, `snowflake`, `streamlit`, `tableau`, `terraform`

Untuk tool lain, simpan logo PNG berlatar transparan di `scripts/logos/`, lalu pakai nama filenya sebagai `logo`.

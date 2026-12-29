name: Generate pipeline snake

on:
  schedule:
    - cron: "0 0 * * *" # every day at 00:00 UTC (07:00 WIB)
  workflow_dispatch: # lets you run it by hand from the Actions tab
  push:
    branches:
      - main
    paths:
      - ".github/workflows/snake.yml"
      - ".github/scripts/frame_snake.py"

permissions:
  contents: write

concurrency:
  group: snake
  cancel-in-progress: true

jobs:
  generate:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Check out the repo (for the frame script)
        uses: actions/checkout@v4

      - name: Generate the raw snake from the contribution graph
        uses: Platane/snk/svg-only@v3
        with:
          github_user_name: ${{ github.repository_owner }}
          # empty cell, then 4 contribution levels (GitHub greens); cyan snake
          outputs: |
            dist/snake-raw.svg?color_snake=#00e5ff&color_dots=#161b22,#0e4429,#006d32,#26a641,#39d353

      - name: Wrap it in the retro terminal frame
        run: python3 .github/scripts/frame_snake.py dist/snake-raw.svg dist/pipeline-snake.svg "${{ github.repository_owner }}"

      - name: Publish the SVGs to the output branch
        uses: crazy-max/ghaction-github-pages@v4
        with:
          target_branch: output
          build_dir: dist
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

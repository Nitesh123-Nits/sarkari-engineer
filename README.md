# Sarkari Engineer

A fast static website listing government jobs for engineers (PSU, defence, space, state). Each notice is summarised in your own words and links to the official site.

## Daily routine (10 minutes)
1. Find new notices on official sites: careers pages of BHEL, BEL, ECIL, NTPC, PGCIL, HAL, ISRO, DRDO, NIC, and the National Career Service portal.
2. `python3 scripts/add_job.py` and answer the prompts (or edit `data/jobs.json`).
3. `python3 scripts/build.py` rebuilds `docs/`.
4. Commit and push. Turn on GitHub Pages: Settings, Pages, branch `main`, folder `/docs`.

## Before you ask for ads
- Set `base_url` in `config.json` to your real address and rebuild.
- Write every summary yourself from the official notice. Do not copy other job sites.
- Aim for 40+ original listings plus a few evergreen guides (exam pattern, how GATE-based PSU hiring works) before applying to AdSense.
- Then put your publisher id in `adsense_client`, set `ads_enabled` to true, and rebuild.

## Growth
- Create a Telegram channel and put its link in `telegram_url`.
- Submit `sitemap.xml` in Google Search Console.

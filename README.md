# Radiology for Newbs

A free, non-commercial website that teaches radiology residents how to read scans. You open a real scan in a viewer in the browser, scroll through it with labelled anatomy, read key slices with short notes, and test yourself.

**Live site:** https://radiologyfornewbs.readroominc.workers.dev

By Dr Harsh Kalode.

## What's in it

- **Four modalities:** CT, MRI, ultrasound and X-ray, about 120 cases in all.
- **Regions:** brain, head and neck, spine, thorax, abdomen and pelvis, upper limb and lower limb. Each region starts with a normal case, followed by pathology.
- **A real scan viewer** built on Cornerstone3D. It has window presets, three planes with a crosshair, MIP and MinIP slabs, side-by-side compare, flip and rotate, and measuring tools (length, angle, ellipse, HU, triangulation). Each tool has a short lesson.
- **Named anatomy:** structures listed down both sides and coloured by type. Pointing at one highlights it on the scan. You can search for a structure and turn groups (organs, vessels, bones and so on) on and off.
- **Key slices** with teaching notes. For pathology cases they include the findings, the signs and a model report.
- **Real anatomy:** many CT key slices sit beside a matching photograph of a real body slice from the NLM Visible Human Project.
- **Practice mode and quizzes:** labels are replaced by numbers, and you click a number to check your answer.

## Run it locally

You need Node.js 20.19 or later.

```
npm install
npm run dev
```

Then open http://127.0.0.1:5178.

**This repo has no scans.** The scan and image files are about 1.6 GB, so they are kept out of git and served from Cloudflare. Without them the site runs, but the cases won't open. The scripts in `data/` download and build them from the original open datasets. The datasets themselves are listed in `public/cases/credits.json`.

## Build and deploy

The site is a static React app hosted on Cloudflare Workers (static assets, free plan).

```
python -I data/write_credits.py
npm run build
npx wrangler deploy --assets dist
```

`npm run build` type-checks, builds with Vite, then runs `scripts/split-large.mjs`. That script splits any case file over Cloudflare's 25 MiB limit into parts, and the viewer joins them back together.

## How it is built

- React, TypeScript, Vite and Cornerstone3D (`src/`). The viewer itself is in `src/viewer/`.
- Cases are static files in `public/cases/`, with one `case.json` per case and `index.json` listing them all. There is no server and no login.
- The Python scripts in `data/` download, trim and pack each case. The teaching text for each modality is in files such as `data/mri_cases.py`, `data/usg_cases.py` and `data/xray_cases.py`, and in `data/cases/`.

## Fonts

- The site name is set in **Reospec** by Garismantra. Its licence is for personal use only, so the font is **not included in this repo**. Without it the site falls back to Russo One.
- **Russo One** is included under the SIL Open Font License (`public/fonts/RussoOne-OFL.txt`).

## Credits and licences for the cases

Every case comes from an openly licensed source and is credited on the site's "Credits and licences" page. The full list is in `public/cases/credits.json`. Sources include TotalSegmentator, TCIA, CQ500, OpenNeuro, the NLM Visible Human Project, the Clinical Ultrasound Image Repository and Wikimedia Commons.

The licences include CC BY, CC BY-SA, CC0 and **CC BY-NC**. Because some sources are non-commercial only, the site and anything built from these cases must stay **free and non-commercial**.

## Disclaimer

This site is for teaching only and is not for diagnosis. A radiologist has not yet reviewed the labels, notes and readings, so treat them as drafts.

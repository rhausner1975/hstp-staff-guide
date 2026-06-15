# High Spring Trading Post — Staff Guide

A single-page, browser-viewable how-to manual covering the two newest admin features:

- **Products with options** (size / colour variants, base values, the variant matrix)
- **The Dev function** (Active / In Dev / Hidden visibility + staff preview)

It's written for non-technical staff, with styled illustrations of each real screen.

## The file

- `index.html` — the entire manual. Self-contained (no images, no external files, no internet needed once loaded). Open it in any browser to read it.

## Hosting it on GitHub Pages (free)

1. Create a new GitHub repository (e.g. `hstp-staff-guide`).
2. Upload `index.html` (and optionally this README) to the repository.
3. In the repo, go to **Settings → Pages**.
4. Under **Build and deployment → Source**, choose **Deploy from a branch**.
5. Pick branch **main** and folder **/ (root)**, then **Save**.
6. After a minute, GitHub gives you a public link like
   `https://YOUR-USERNAME.github.io/hstp-staff-guide/`
7. Share that link with staff — it opens in any browser, no login.

> Tip: to update the guide later, just replace `index.html` in the repo. The link stays the same.

## Editing the content

Everything is in `index.html`. The text sits in plain HTML between the tags — you can edit wording directly. The look (colours, layout) is in the `<style>` block at the top; the brand orange is `#E59138`.

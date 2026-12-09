<p align="center">
  <img src="pull-list-logo.png" alt="Pull List" width="420">
</p>

# Pull List

A mobile-first tool for planning salvage-yard parts runs. Pull List combines a regularly refreshed snapshot of vehicles in four Chicago-area yards with a research database of resellable parts, so you can see which cars on the lot are worth walking to, which parts to pull from them, and what each part is likely to net after costs.

**Live site:** https://lukaszjdm.github.io/pull-list/

## What it does

- **Yard inventory for four yards.** LKQ Chicago North, LKQ Chicago South, LKQ Blue Island, and Pick-n-Pull Summit, shown together or one at a time. The current snapshot holds about 5,500 vehicles with year, make, model, row, space, stock number, VIN, arrival date, and a photo where the listing has one.
- **Automatic refresh.** A GitHub Actions workflow runs every two hours, reads the yards' public inventory pages, and commits the updated snapshot. The site shows when each yard was last checked and how many vehicles were found.
- **Search, filter, and sort.** Filter by yard, search by make, model, or year, and sort by date added (newest or oldest first), estimated profit, row (walk order), year, or make/model. Results are paged at 50, 100, or 200 vehicles.
- **Parts worth checking.** Each vehicle is matched by make, model, and year, using a generation table of about 700 entries, to a parts database of roughly 17,000 research records. Parts are grouped into general opportunities (at least five reported sold comparisons), thin-evidence parts, and parts that need a fitment check before you pull them.
- **Profit estimates.** Estimated net per part is sale price minus yard cost, shipping, an adjustable eBay fee percentage, and an adjustable per-part cost. A button opens eBay sold listings for the part with an editable search query.
- **My Pull List.** Save parts to a route, mark them as pulled, and export the list as CSV or a JSON backup.
- **VIN tools.** Scan a VIN barcode with the phone camera or type it in, decode it through the U.S. NHTSA vPIC API, and see matching inventory and parts. Recently used VINs are remembered.
- **Your own data.** Add vehicles manually, import yard CSVs, import recommendation JSON, edit parts (price, cost, shipping, year range, trim, pull time, notes), and back up or restore everything.
- **Dark mode** and a layout built for use on a phone in the yard.

## How it works

Pull List is a static site: plain HTML, CSS, and JavaScript with no build step and no server.

| Piece | Role |
| --- | --- |
| `index.html`, `styles.css`, `app.js` | The app: browsing, detail views, parts database, profit math, imports and exports |
| `pull-route.js`, `pull-route.css` | The saved pull route |
| `scan-vin.js` | Camera barcode scanning (ZXing, loaded from a CDN when needed) and manual VIN entry |
| `seed.json`, `seed.js` | Research parts database |
| `generations.json` | Vehicle generation table used for matching |
| `sync_yards.py`, `summit_official.py` | Python scripts that read public inventory pages and write the snapshot |
| `yard-inventory.json`, `yard-inventory.js` | The latest inventory snapshot (the `.js` copy lets the page work when opened from a file) |
| `.github/workflows/refresh-yards.yml` | Scheduled refresh (every two hours) that commits the new snapshot |

The three LKQ yards are read by following the sites' normal paginated inventory pages. Pick-n-Pull Summit comes from the official Pick-n-Pull vehicle search (ZIP 60501, 10-mile radius). If a yard fails to refresh, its previous vehicles are kept and marked stale, and the other yards still update.

## Run it locally

```
python -m pip install -r requirements.txt
python sync_yards.py          # optional: refresh the inventory snapshot
python -m http.server 8000
```

Then open http://localhost:8000/. Parser tests: `python test_parser.py`.

To deploy, publish the repository root with GitHub Pages (Deploy from a branch, `main`, `/ (root)`) and set Actions workflow permissions to read and write so the refresh job can commit.

## Yard CSV import

Headers: `yard,year,make,model,row,vin,trim,engine,body`. The `yard` column can be `north`, `south`, `island`, or `summit`, or the full yard name. If it is omitted, choose a yard before importing.

Example: `north,2016,Mazda,Mazda6,12,JM1GJ1U51G1409961,Sport,2.5L,Sedan`

## Limits and data notes

- **Coverage is partial.** Snapshots come from public inventory pages and are labeled partial. Counts are not verified yard totals, and vehicles can leave a yard at any time. Confirm availability with the yard before you go.
- **Research prices are estimates.** The seeded sale prices, sold counts, yard costs, and pull times come from research samples and are unverified. Check current eBay sold listings and edit the numbers before relying on them. Fitment is approximate and does not confirm trim or the actual condition of a part.
- **Photos are linked, not copied.** Vehicle photos load from the yards' public URLs and may not appear if those sites block embedding. Vehicles without a usable photo show none.
- **Your edits stay in your browser.** Edits, imports, and your saved route are kept in local storage on that device only and are not synced. Export a backup regularly. Clearing site data or switching devices loses unsaved changes.
- **Outside services.** VIN decoding sends the VIN to the NHTSA vPIC API, and the camera scanner loads its library from a CDN. Everything else runs locally in the browser.
- **Independent project.** Pull List is not affiliated with or endorsed by LKQ, Pick-n-Pull, or eBay. It reads publicly available pages and does not bypass access restrictions or use private endpoints. Check each site's terms before reusing its data.

## Status

Working and deployed, with ongoing changes to inventory coverage, part matching, and estimate quality. It is a personal project, not a finished commercial product.

## History

Earlier versions of this project were documented in separate notes. They are kept for reference but describe older behavior, so this README takes precedence: `START-HERE.md`, `README-LIVE-INVENTORY.md`, `README-SUMMIT.md`, `README-PHOTOS-AND-DATES.md`, and `README-V13.md`.

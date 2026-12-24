# Scheduling stories in Meta Business Suite (worked Dec 24, 2026)
Account: bodyboxmusic only (Facebook page unchecked every time). Limit: 29 days ahead, to the minute.
1. Open business.facebook.com/latest/story_composer/?asset_id=422730294481280&business_id=117152956034107 in Claude in Chrome.
2. Files over 3.8 MB: open a helper tab with window.open (needs a real click) to reefwtraining.github.io/bodybox/music/covers/kdgt.jpg, fetch raw.githubusercontent.com/reefwtraining/bodybox/media-queue/stories/hol/<file> there, postMessage {n,b} to window.opener (business.facebook.com).
3. In the composer patch HTMLInputElement.prototype.click for type=file: after 150 ms set files with a DataTransfer and dispatch input + change. Then click Add photo/video and wait about 12 s.
4. Focus the mm/dd/yyyy field, real keys: cmd+a, type 01/22/2027, then "Tab 1 2 Tab 1 2 Tab p" (12:12), "Tab 0 5 Tab 0 4 Tab p" (5:04) or "Tab 0 8 Tab 1 2 Tab p" (8:12).
5. Check file, date, time, "bodyboxmusic" and one video preview, then a real click on Schedule. Wait for "has been successfully scheduled".
6. Two stories per batch; the page can reload and wipe the helpers, so check the calendar before going on.

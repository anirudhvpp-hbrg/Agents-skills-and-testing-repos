---
name: social-post-extraction
description: "Use when a social post or carousel's slides and text must be extracted."
version: 1.1.0
author: Mitra Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Social, Instagram, Carousel, Extraction, OCR, Vision, Article]
    category: media
    related_skills: [grounded-citations, youtube-content, blocked-page-recovery]
---

# Social Post Extraction

## When to Use

- The user sends a link to an Instagram / LinkedIn / X post with no instruction, or
  with only "this", "look at this", "write about this".
- The post is a carousel or image set whose content lives in the pictures, not the
  caption.
- You need the actual slide wording for a summary, article, deck or critique — the
  caption alone will not carry it.
- Not for video posts (use `youtube-content`), and not for pages that genuinely
  refuse to serve content (use `blocked-page-recovery`).

Driving users drop bare links — often with `?img_index=N` and a tracking token, no
instruction. The default reading is "read this and tell me / write me something
from it". A logged-out social page still ships the full caption and every slide
image; the login modal is theatre, not a wall. Extract from the live DOM, don't
route through archives (`blocked-page-recovery`) — the content is right there.

**A second bare link after an article request gets the same treatment, unasked.**
When the previous link in the thread produced an article, another URL with no text
means "do that again to this one" — same extraction, same article shape, same
file-plus-summary delivery. Asking "what would you like me to do with this?" reads
as forgetting the established pattern, and so does downgrading the reply to a chat
summary because this post looks smaller.

## Procedure

### 1. Open the post in the browser, dismiss the modal

`web_extract` on Instagram/LinkedIn usually returns the caption only, so go to the
browser for anything with images.

```python
new_tab(url); wait_for_load(); time.sleep(3)
```

The modal overlay intercepts every click. Dismiss it by **viewport coordinates** on
the X (read them off a `capture_screenshot()`) or press Escape — do **not** try
`el.click()` on the modal's close icon: the node is usually an `<svg>`, so you get
`TypeError: el.click is not a function` and the whole exec call dies with it.

### 2. Take the caption while you're here

```python
js("document.body.innerText.slice(0, 2000)")
```

The caption carries the hook, the promise ("26 rules", "7 steps"), hashtags and
often the exact framing the article must preserve. Grab it before paging.

### 3. Harvest every carousel slide

Read the biggest in-post image, click Next, dedupe by filename, stop when the Next
button disappears:

```python
def cur_slide():
    return js("""(() => {
      const a=[...document.querySelectorAll('article')]; const sc=a.length?a[0]:document;
      const im=[...sc.querySelectorAll('img')].filter(i=>i.naturalWidth>=1000);
      if(!im.length) return '';
      const i=im.sort((x,y)=>y.naturalWidth*y.naturalHeight-x.naturalWidth*x.naturalHeight)[0];
      return i.currentSrc||i.src;
    })()""")

def next_xy():
    return js("""(() => {
      const b=[...document.querySelectorAll('button,div[role=\"button\"]')]
        .find(b=>(b.getAttribute('aria-label')||'').toLowerCase()==='next');
      if(!b) return null; const r=b.getBoundingClientRect();
      return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()""")

slides, seen = [], set()
for _ in range(40):
    s = cur_slide()
    if s:
        key = s.split('/')[-1][:25]        # CDN filename is stable per slide
        if key not in seen: seen.add(key); slides.append(s)
    n = next_xy()
    if not n: break
    click_at_xy(n['x'], n['y']); time.sleep(1.3)
```

Write `slides` to a JSON file in the workspace as you go — a timeout should not
cost you the harvest.

### 4. Download the images immediately

The CDN URLs are signed (`oe=` expiry, minutes to hours) and 403 once stale — do
not plan to re-fetch them later. Fetch with a browser UA into the workspace:

```python
req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
open(f'slides/s{i:02d}.jpg','wb').write(urllib.request.urlopen(req, timeout=60).read())
```

### 5. Transcribe with vision, one slide per call

`vision_analyze` with "Transcribe ALL text on this slide exactly, preserving
numbering and headline/subtext structure." The image comes back inline and you
read it natively — no separate OCR tool needed. **One call per slide**: batching
several images into one turn loses track of which text belongs to which slide.
Downscaled images are fine; text on these carousels survives the downscale.

### 6. Verify the count before you write anything

A total gets promised in the caption, on the hook slide, or both — and the
carousel may not deliver it. Count the distinct slides you harvested and compare
against every promise you found, not just the hook. If the source stops early, the
deliverable must say so explicitly ("the post claims 26 rules; the carousel
carries 24 — 25 and 26 are not published") and must never synthesize the missing
entries to satisfy the number. This is a grounding rule, not a nicety — see
`grounded-citations`.

## Turning the extraction into the deliverable

When the ask is "write a detailed article on this":

1. **Pick the per-item shape from the source type, not from habit.** Two proven
   shapes:
   - *Rules / tactics* — numbered claims telling the reader to do something:
     what the source claims → what it actually means once the sloganeering is
     stripped → how to use it.
   - *Qualities / forms / traits* — no numbers, no procedure ("6 forms of
     intelligence"): the slide text verbatim → what it actually describes →
     **where the untrained version goes wrong** → how you train and test it.
     "How to use it" does not fit a disposition; "where it goes wrong" is the
     layer that keeps the piece from reading as a horoscope.
   A bare list of headlines is not an article in either shape.
2. **Group items into 4–6 sections** with their own headings; keep the source's own
   numbering so the reader can check against the original.
3. **Add a caveats section** separating what is well-supported from what is a
   useful model rather than a measured law, and name the manipulation line
   explicitly. Do not launder a marketing list into fact.
4. **Close with a concrete sequence** — an ordered checklist a reader can run
   against a real artefact.
5. **End with a source note**: account, date, slide count, what was transcribed
   vs. what is your analysis.
6. **Save to a file** (`.md` under `~/Downloads`) and deliver with `MEDIA:<path>`
   plus a short chat summary: word count, what it is, structure, and the one thing
   that would otherwise mislead them (e.g. the missing items). Do not paste the
   article body into chat as well.
7. **State the completeness verdict in the chat summary either way.** "6 promised,
   6 present — nothing missing" earns as much trust as flagging a shortfall, and
   costs one line. Repeat the same verdict in the file's source note so the
   document stands on its own.

## Pitfalls

- **`img_index=N` in the URL is not slide N.** The param often renders slide 1
  anyway, and a click during the modal dance is silently swallowed, so the first
  two positions can be the same image. Dedupe on the CDN filename and page to the
  end; never infer slide order from the URL.
- **Don't gate the harvest on a progress counter.** IG rarely renders a "3/14"
  indicator to the DOM; page until Next is gone and count what you got.
- **JS element clicks on SVG/icon nodes throw.** `el.click is not a function`
  takes down the whole exec call, so use `click_at_xy` from a screenshot for modal
  and chevron controls, and reserve `js()` for reading.
- **Screenshot crops are not a substitute for the slide image.** Download the CDN
  asset; screenshots lose the bottom half of tall portrait slides.
- **Expired CDN URLs look like a network failure.** A 403 on `fbcdn` almost always
  means the `oe=` signature aged out — re-harvest the page rather than retrying.
- **A comments section is not evidence.** On these posts the comments are
  engagement bait; cite the slides, not "people agree in the replies".
- **`js()` can throw `SyntaxError` on an expression you know is valid.** Long
  one-line arrow bodies with a ternary (`const sc=a.length?a[0]:document;`) or an
  inline object literal inside a multi-line template get mangled on the way in.
  The page is fine — rewrite the expression with `if/else` on separate lines and
  retry once. Do not start debugging the selector or the DOM because of it.
- **The `code` argument is raw Python — strip any markdown habit before it.** A
  leading `>` or a fence copied from a quoted snippet kills the whole call with
  `SyntaxError: invalid syntax` on line 1 before a single helper runs. Write the
  first line as a plain `# comment`.
- **Read both click targets off a fresh screenshot per post.** The modal X and the
  Next chevron sit at different coordinates on different posts and layouts;
  reusing yesterday's numbers silently clicks through to the wrong element and
  makes the harvest look broken.

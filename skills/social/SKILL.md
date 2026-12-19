---
name: social
description: Make a post for X or LinkedIn, with an image or a short video of code, a diagram, a chart or a product launch, and short post text that Codex writes and fact-checks. Use for /dot:social, "social media post", "twitter post", "tweet about", "linkedin post", "post image", "launch post", "announcement image", "promo video", "code image", "benchmark chart for twitter", "product demo video" or "feature video". Not for a diagram in docs. Use diagram.
---

# Social

Make one post: an image or a short video, and its text. Show the user 3 concepts of different kinds, and let them pick one. Each image shows one idea. The text gives the context and the hook.

## Non-negotiables

- Use only the facts the user gives. Write them in the brief first. Invent no number, date, price, customer, region or feature.
- Codex writes and checks all post text: `dotkit social write` (Luna, high effort) and `dotkit social check` (Sol, medium effort). When Codex cannot run, tell the user and stop. Do not write the text yourself.
- Use light mode unless the user asks for dark.
- Render only with `dotkit social render`, or with HyperFrames for a browser video by [browser.md](references/browser.md). Fix each "Text smaller than" finding before you show the image.
- Look at each PNG, and at stills of each video, before you show them. Check the layout rules in [image.md](references/image.md).
- Use no AI-made images, stock photos or logos that the user did not give.
- Show a logo at most once in an image or a video, such as on the last frame, unless the user asks for more.
- Do not post. The user posts.

## Steps

1. Get the facts, the link, the handles and the theme. Read the voice samples in `~/.config/dot/social/voice.md`. When the file does not exist, ask for 2 or 3 past posts that did well, and save them there. This file stays outside the repo.
2. Choose 3 kinds that fit the post, each from a different row or with a different idea. A new kind in the same style is welcome.
   | The post is about | Kinds (starter page) | Motion |
   |---|---|---|
   | A launch or a feature | Boarding pass (`pass.html`), pass print and stamp (`print.html`), departure board (`board.html`), seat map with one class for each option (`seats.html`) | 8 s, or a still pass |
   | A result, before and after | Chart with ranges (`chart.html`), side-by-side compare of the two cases (`compare.html`) | 4 to 6 s |
   | How parts connect | Diagram (`diagram.html`) | still |
   | Code or a config | Code card with the key line marked (`code.html`) | still |
   | A CLI or a tool | Terminal session with real output (`terminal.html`) | the length of the session, often 8 to 12 s |
   | A feature of a web app | Real browser capture with a camera, a pointer and captions (`browser/`, by [browser.md](references/browser.md)) | 10 to 18 s |
3. Write `.tmp/social/<name>/brief.md` by [post.md](references/post.md). Start `dotkit social write .tmp/social/<name>/brief.md` in the background while you make the images. Save the drafts in `.tmp/social/<name>/posts.md`, each with its heading, such as `X 1`, and a line `---` between posts.
4. Copy each starter page from `templates/` in this skill folder into `.tmp/social/<name>/`. For `pass.html`, `print.html`, `board.html` and `seats.html`, also copy `pass.css`. Change the content. Read [image.md](references/image.md) before you change a page. For a video, also read [video.md](references/video.md) before you add motion.
5. Render each one: `dotkit social render <page> <name>.png --size x`. For a video, give `<name>.mp4` and `--seconds`. Use the page name for its files, so the gallery shows one entry for each concept. Look at each result and fix it. Repeat. Add music to a video by **Music** in [video.md](references/video.md).
6. Run `dotkit social check .tmp/social/<name>/brief.md .tmp/social/<name>/posts.md <each page.html>`. Fix each valid finding in the text and in the pages, or say why it is not valid. When the posts change, ask `dotkit social write` for the revision with the findings in the brief. Run the check again until it has no valid findings.
7. Run `dotkit social count .tmp/social/<name>/posts.md`. Ask for a shorter revision of any post that is over its limit.
8. Run `dotkit social gallery .tmp/social/<name> --open`. Ask the user to pick one concept and one post. Change only the one they pick.

## Reply

```
Gallery .tmp/social/cloud-v2-beta/index.html
Concepts 1 departure board (8 s)  2 pass print (8 s)  3 seat map (8 s)
Check   Sol: no valid findings (round 2)

#  Angle             X count  Post
1  The choice        170      Raw Ubuntu VM or a managed VM? ...
2  Plain launch      172      Acme Cloud v2 public beta starts today ...
```

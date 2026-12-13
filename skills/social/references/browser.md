# Browser video

Show a feature of a web app with real frames from the app. A HyperFrames project adds the browser window, the camera, the pointer and the captions.

## Capture

- Sign in once, and save the session to `state.json` with Playwright's `context.storage_state(path="state.json")`. Never write a password to a file. A session from a sign-in link can end in minutes, so capture right after you sign in.
- Copy `templates/browser/capture.py` into `.tmp/social/<name>/`. Set `URL`. Write `flow()`, with one step for each action.
- Keep the viewport near 960x510 at scale 3. Collapse side panels that the feature does not need.
- Do not click a button that changes data, such as Install, Delete or Save. Move the pointer to it with `recorder.point`. Opening a dialog can also call the app's API, so check what each click sends.
- Show no secrets, internal names or personal data. Print only the fields that the post needs. Drop frames that show more with `SKIP` in `build.py`.
- Look at the first frame, the last frame and the frame of each step.

## Build

- Make the project once: `npx hyperframes@0.10.41 init video --example blank --resolution landscape --non-interactive --skip-skills`. It needs Node 22.19 or later and ffmpeg.
- HyperFrames sends usage data by default. Tell the user, and turn it off when they agree: `npx hyperframes@0.10.41 telemetry disable`.
- Copy `build.py` and `template.html.in` next to `capture.py`. Set `URL_LABEL`, `SHOTS`, `CAPTIONS` and `KEYS`. Run `python3 build.py`.
- Keep the zoom at 1.28x or less: then the whole window width stays in view. Zoom more only to frame a whole element. `build.py` warns about each such shot.
- Write each caption in sentence case, with 3 to 6 words and one fact. Show each caption for 0.5 s plus 0.3 s for each word. Show the last caption for 2 s or more.
- Show the app in the first frame. It is the thumbnail on X.

## Check and render

- Run `npx hyperframes@0.10.41 check` in `video/`. Fix each error. The camera zoom causes `container_overflow` and `panel_out_of_canvas`. Those are expected.
- Run `npx hyperframes@0.10.41 snapshot --at <seconds>` at each shot, and read the contact sheet.
- Render: `npx hyperframes@0.10.41 render -o renders/<name>.mp4 --fps 30 --video-frame-format png`. Copy the MP4 to `.tmp/social/<name>/` for the gallery.

# Video

`dotkit social render page.html out.mp4 --size x --seconds 8` opens the page, sets the time of each frame, takes a screenshot and encodes an H.264 MP4 at 30 frames each second. Each frame is exact, because nothing runs on the real clock.

## Motion

- CSS animations work with no change. The renderer pauses each one and sets its time.
- For motion that CSS cannot do, such as a departure board, define `window.seek(ms)`. Make it draw the page at time `ms` from nothing else: no `setTimeout`, no `Date.now()`, no random numbers.
- With `window.seek`, also set `window.duration` to the length in ms.
- `window.seek` can return a promise, such as `image.decode()`. The render waits for it before it takes the frame.
- A PNG with no `--at` shows the last moment: the end of the CSS animations, or `window.duration`. Render a still at a given second with `--at` to check a frame: `dotkit social render page.html frame.png --at 3.4`.

## Timing

- Make it 6 to 10 seconds. Show the main idea by second 4. A feed autoplays it muted, so make it work with no sound. Music is extra.
- Use one scene change at most. Fade and move each part 40 px or less.
- Hold the last frame for 1 second or more. It loops on X.
- Ease out (`1 - (1 - x)^3`). Do not bounce.

## Check

- Look at stills at the start, at each scene change and at the end.
- Keep each text in the video at the same size rules as an image. The renderer checks the text at the moment it shows: second 0 for a video, the last moment or `--at` for a still.

## Music

- Read `~/.config/dot/social/music.md`. It lists the user's tracks, each with its file, start, mood and license. Pick the track that fits the post, and tell the user which one.
- When the file does not exist, ask the user for tracks or a mood. Use only tracks with a license for commercial use, such as CC0. Save the list in that file. It stays outside the repo.
- Add the track: `dotkit social music <video.mp4> <track> <out.mp4> --start <seconds>`. It cuts the track to the length of the video, fades it in and out, and sets it to -18 LUFS.

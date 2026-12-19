# Post text

## Brief

Write the brief before Codex drafts. `dotkit social write` adds the voice samples from `~/.config/dot/social/voice.md`, the taste notes from `~/.config/dot/social/taste.md` and the writing rules.

```
FACTS (the only facts a post may state)
- Acme Cloud v2 public beta starts today.
- You can create a raw Ubuntu VM, or a managed VM.
- Region: Mumbai, India.

LINK      <LINK> or the real URL
HANDLES   @acme
IMAGE     A boarding pass: FROM Today, TO BOM, seats "Ubuntu VM" and "Managed VM".
STORY     The problem, the attempts, the change and the cause, when the user tells one.
KIND      technical result, launch, project demo or thread, as the user chose
PLATFORM  X. Add LinkedIn only when the user asks.
```

## What makes a post work

- Line 1 is the hook. Give the problem, the number or the change. Line 1 must make sense alone.
- A story beats an announcement. Use this order: stuck at a number, the attempts, a small change, the new number, the surprising cause. Use it when the user gives the story.
- Give one concrete detail that a reader can repeat, such as "a third diskless node votes in quorum".
- Put a blank line between ideas. Keep each line short.
- Put the link and the handles at the end.
- Do not repeat the words on the image. The image shows the idea, and the text tells why it matters.
- Use first person when the author did the work, such as "we" or "I".
- Use no hashtags, emoji, hype words, exclamation marks or em dashes.

## Limits

| Network | Limit | Note |
|---|---|---|
| X | 280 | Each link counts as 23. Emoji and CJK characters count as 2. |
| LinkedIn | 3000 | The text folds at about 140 characters on a phone and about 210 on a desktop. Line 1 must fit before the fold. |

`dotkit social count` counts each post the way X counts it, and checks the LinkedIn fold.

## Angles

Ask for 3 different angles, such as the plain news, the choice the reader gets and the story. Let the user pick. Do not merge the angles into one post.

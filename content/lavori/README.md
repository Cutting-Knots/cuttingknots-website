# Lavori: one file per product or project

Every `.json` file in this folder becomes a card on `/lavori` (English `/work`) and its own page at
`/lavori/<id>` and `/work/<id>`. Products also appear on the home and Enterprise pages, in the contact topics and in
`llms.txt`. After a change, run `python3 src/build.py`: the build stops with the file name if a field is wrong.

Text fields hold both languages: `{"it": "…", "en": "…"}`. A plain string is used for both (good for names).

## Fields

| Field | Required | What it is |
|---|---|---|
| `id` | yes | Same as the file name, lowercase with dashes: `forma` → `/lavori/forma` |
| `order` | no | Position on the page, low first (we use steps of 10 so you can slot one in between) |
| `type` | yes | `prodotto` (our software), `cliente` (work for a Cutting Knots client), `team` (done by team members in previous roles) |
| `draft` | no | `true` hides it from the site |
| `visibility` | no | How much can be said: `pubblico` (client named, with written permission), `anonimo` (described without naming the client: say so in the text, e.g. "a manufacturing company"), `riservato` (card only, no detail page, no link). Default `pubblico` |
| `services` | no | Which services it shows: any of `software`, `ai`, `integrazione`, `consulenza`. They drive the Lavori filters, the examples on each service page and the "Related services" links |
| `technologies` | no | List of technologies actually used, shown as chips on the detail page, e.g. `["SAP", "Teamcenter"]`. Only real ones |
| `title` | yes | Name of the product or project |
| `summary` | yes | One sentence for the card and the page header |
| `description` | no | Text for Google (meta description) if different from `summary` |
| `category` | no | Short line above the name on the detail page |
| `tags` | no | Topics, e.g. `{"it": ["Manifattura", "AI"], "en": ["Manufacturing", "AI"]}`. Shown on the card; filters are by type and service |
| `status` | products | 1 in development, 2 prototype, 3 pilot, 4 in use |
| `request` | no | `true` on a product customers can ask for: it appears on `/richiedi-software` and its page gets a "Richiedi il software" button |
| `logo` | no | `{"light": "/img/x-colore.svg", "dark": "/img/x-negativo.svg"}` shown on the detail page |
| `media` | yes | See below |
| `sections` | no | List of `{"title": …, "text": …}`: the body of the detail page (e.g. A chi serve, Il problema, Cosa fa oggi) |
| `steps` | no | List of `{"title": …, "text": …}`: a three-step flow next to the picture |
| `metrics` | no | List of `{"value": …, "label": …}`, with `metrics_note` explaining where the figures come from |
| `gallery` | no | Extra pictures: `{"src": "/img/…", "width": 1200, "height": 800, "caption": …}` |
| `today` | no | "Cosa puoi fare oggi" box |
| `note` | no | Small print under the picture |
| `cta` | no | `{"label": …, "subject": …}` for an email button, or `{"label": …, "url": "/download"}` for a link |

### `media`

- `poster`: picture shown on the card before the video starts (16:9 is best), with `width`, `height` and `alt`.
- `video`: the 10-second preview, e.g. `/video/forma.mp4`. Plays muted on hover (mouse), when the card is centred on
  a phone, and with controls on the detail page. Leave it out and the card shows the poster only.
- `fit`: `"contain"` if the picture must not be cropped (e.g. a 3D model on a plain background).
- `caption`: line under the picture on the detail page.
- `metric`: for works without pictures, a big figure on the card: `{"value": …, "label": …}`.
- `art`: `"orion"` draws the ORION network (special case).

## Videos

Put them in `/video/`, same name as the `id`. Aim for: 10 s, loops without a jump, no audio, 16:9, 1280×720,
H.264 MP4 under 2 MB, and a poster JPG taken from the first frame. To convert a screen recording:

```
ffmpeg -i recording.mov -t 10 -an -vf "scale=1280:-2,fps=25" -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart video/forma.mp4
ffmpeg -i video/forma.mp4 -frames:v 1 -q:v 3 video/forma.jpg
```

The three clips there now (`vigil`, `forma`, `aida`) are placeholders made from the site's screenshots.

## Confidentiality

Never name a client, show its logo or its screens without written permission. Never invent results or quotes. When
in doubt, use `anonimo`, or `riservato` for work that can only be mentioned in general terms.

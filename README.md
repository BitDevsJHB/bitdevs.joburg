# BitDevs JHB

Simple Jekyll site for hosting all of the links from meetups past and future.
Ported from [BitDevs NYC](https://github.com/BitDevsNYC/BitDevsNYC.github.io) with thanks!

## Development

You'll need [Ruby](https://www.ruby-lang.org) (3.x) and Bundler. Then:

* Clone the repository and go into the directory
* Run `bundle install`
* Run `make preview` (or `bundle exec jekyll serve --future`)
* Go to http://localhost:4000

## Announcing a meetup

1. Create the event on [Luma](https://lu.ma/BitDevsJoburg).
2. Scaffold the agenda post from `_posts/_template.md`:

   ```sh
   make event date=2027-01-21 n=2                                   # Socratic Seminar 2
   make event date=2027-02-18 type=whitepaper slug=taproot-bip341   # Whitepaper Club
   ```

3. Fill in the front matter and remove `published: false`:

   ```md
   ---
   layout: post
   type: socratic            # or whitepaper, or blog
   title: "Socratic Seminar 2"
   time: "18:00 – 21:00"     # optional
   city: "Pretoria"          # optional: Johannesburg or Pretoria
   venue: "Venue name"       # optional
   venue_url: "https://..."  # optional
   luma: "https://lu.ma/..." # RSVP link
   ---
   ```

4. Fill in the agenda in markdown and push. The homepage shows the soonest
   event dated today or later as **Next meetup**, with an RSVP button. Once
   the date passes, the event moves to **Past** on the next build (and the
   browser hides the RSVP button straight away).

Older posts use a `meetup:` link instead of `luma:`. Both still work.

## Changing site data

Site-wide settings live in `_config.yml`, and links (Luma, GitHub, Nostr) and
the menu live in `_data/settings.yml`.

## Design notes

* Colours and type are defined at the top of `assets/css/style.scss`.
* Fonts (IBM Plex Mono, Doto) are self-hosted in `assets/fonts` under the SIL
  Open Font License, because the CSP in `_headers` only allows same-origin
  fonts, styles and scripts.
* `assets/js/script.js` is optional progressive enhancement: the homepage
  miner (real double SHA-256 via WebCrypto) and the past-event correction.
  It must not use `innerHTML`, because the CSP enforces Trusted Types.
* `_includes/curve.svg` is a plot of y² = x³ + 7 over F₄₁, generated once.

## Attributions

Thanks to [LeNPaul](https://github.com/LeNPaul/jekyll-starter-kit) for the
Jekyll starter kit this was forked from.

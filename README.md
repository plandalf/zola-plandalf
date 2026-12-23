# Plandalf for Zola

Add a Buy button, an inline Checkout or a Deadline timer to Zola content. Sellers need a [Plandalf account](https://plandalf.com). Free for your first $2k in sales.

Setup guide with screenshots: https://plandalf.com/docs/frameworks/zola

## Install

Tested with Zola 0.23.6 and Anemone. Zola [replaced shortcodes with Tera components](https://github.com/getzola/zola/blob/v0.23.6/CHANGELOG.md). Use the component syntax below.

1. Extract [zola-plandalf-1.0.0.zip](https://github.com/plandalf/zola-plandalf/releases/download/v1.0.0/zola-plandalf-1.0.0.zip) outside the site. Copy templates/plandalf.html to the site's templates directory. Keep removal/plandalf.html outside the site.
2. In your shared layout insert `{{ <plandalf.sdk /> }}` once before `</body>`. For Anemone, copy themes/anemone/templates/base.html to templates/base.html first if you have no override. Remove any other Plandalf script. This checks the current page or section body. For a custom layout combining several bodies, pass their combined rendered HTML as `{{ <plandalf.sdk content={combined} /> }}` instead.
3. In config.toml adjust these optional defaults. Deadline timers need your shop's own host ending in .plandalf.dev. Enter the hostname alone.

```toml
[extra.plandalf]
host = "admin.plandalf.dev"
mode = "live"
load_on_every_page = false
```

## Use

Put each call in its own paragraph in Markdown. Run `zola build` and check the page before publishing.

```jinja
{{ <plandalf.buy link="course" label="Buy now" frame="modal" size="standard" align="center" css="btn primary" timer="spring" /> }}

{{ <plandalf.checkout link="https://shop.plandalf.dev/c/course" mode="test" /> }}

{{ <plandalf.timer slug="spring" frame="inline" /> }}
```

- Buy button opens a Checkout. Inline Checkout displays it in the page. Checkout link (link) accepts a slug or the final path segment of a pasted HTTP or HTTPS link.
- Deadline timer shows the time remaining. Use the Timer slug in slug or in the button's optional timer setting. Use letters A-Z or a-z, digits, underscores or hyphens in slugs. Invalid links stop the build.
- Button text (label) defaults to Buy now. CSS class (css) defaults to plandalf-button. Alignment (align) accepts left, center or right.
- Opens as (frame on a button) accepts modal (Centred box), slideout (Panel from the side), bottom (Sheet from the bottom) or fullscreen (Full screen).
- Checkout size (size) accepts standard, compact, wide or fullscreen.
- Shows as (frame on a timer) accepts inline (In the page), bar (Floating bar) or banner (Strip at the top of the page).
- Mode (mode) accepts live or test. Leave out for the site default. For Test, add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account; without both the checkout is live even when you choose Test.

The browser loads Plandalf's script at `https://<host>/js/plandalf-sdk.js` asynchronously once per page with an element or everywhere using the layout if enabled. It can request Checkout and timer data from Plandalf. No API key or build-time Plandalf requests. See [content security policy](https://plandalf.com/docs/help/troubleshooting#csp).

## Remove

Replace templates/plandalf.html with the supplied removal/plandalf.html. Existing calls now output nothing. Remove the calls from Markdown and layouts, remove the settings, then delete templates/plandalf.html. Deleting definitions before removing the calls breaks the build. Run `zola build` again.

Run `ZOLA=/absolute/path/to/zola python3 test.py` in the source repository. MIT licence.

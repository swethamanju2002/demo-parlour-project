# Site photography

The public site uses licensed stock photography stored in `static/images/public/`. Sources, photographer credits, licence notes, the placeholder audit, and the remaining asset acquisition list are in [credits.md](./credits.md).

## Current files and uses

| File | Dimensions | Use |
|---|---:|---|
| `public/hero-portrait.webp` | 800 x 1040 | Home/About portrait and auth background |
| `public/salon-interior.webp` | 1200 x 900 | Clearly labelled stock interior on Contact and footer |
| `public/skin-treatment.webp` | 640 x 780 | Skin category/services and editorial/gallery photo |
| `public/hair-service.webp` | 640 x 780 | Hair category/services and editorial/gallery photo |
| `public/bridal-beauty.webp` | 640 x 780 | Bridal category/services and gallery photo |
| `public/pmu-detail.webp` | 640 x 780 | PMU category/services and gallery photo |
| `public/academy-training.webp` | 900 x 675 | Academy image and category fallback |

The image resolver in `core/templatetags/art.py` chooses an admin-uploaded category, service, or gallery photo first, then an exact static photo, then the category's curated photo, and finally the portrait fallback. SVG files are deliberately excluded from public image resolution. Staff portraits are shown only from an explicitly curated `static/images/staff/<staff-name>.webp` slot: existing staff uploads are not displayed publicly until publication permission is confirmed. Gallery photos can be uploaded via the Gallery admin. Seeded demo gallery photos are stock inspiration, explicitly labelled as such, and are not client results.

Keep responsive crops focused on the subject and optimise images for the web (prefer WebP; aim for under 200 KB where visual quality allows). Templates set dimensions, lazy-load below-the-fold images, and use `object-fit: cover`.

## Placeholder generator

`python manage.py build_placeholder_art` still generates SVG demo artwork for the legacy slots listed in `credits.md`. Those assets are not public-facing photography and must not be presented as a completed photo integration. Do not overwrite or remove real photographs when running it.
